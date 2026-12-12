"""Human-action notifications with a COMPLETE do-this checklist.

When automation cannot finish alone, we never leave a silent hang:
  1. Write ops alert JSON + HTML (always)
  2. Windows toast (always on Win)
  3. Email via Resend if RESEND_API_KEY + notify-to are set

Each alert includes: what broke, why, exact clicks/commands for the user,
and what the agent already tried.
"""

from __future__ import annotations

import json
import logging
import os
import subprocess
import sys
import webbrowser
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .paths import DATA, OPS, PKG

LOG = logging.getLogger("social_scheduler.human_notify")
ALERTS_DIR = DATA / "human_alerts"
LATEST_JSON = ALERTS_DIR / "LATEST.json"
LATEST_HTML = ALERTS_DIR / "LATEST.html"
HISTORY = ALERTS_DIR / "history.jsonl"


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _load_notify_to() -> str | None:
    """Prefer RESEND_NOTIFY_TO / OPS_NOTIFY_EMAIL from Resend notepad or env."""
    for key in ("RESEND_NOTIFY_TO", "OPS_NOTIFY_EMAIL", "NOTIFY_EMAIL"):
        env = (os.environ.get(key) or "").strip()
        if env:
            return env
    notepad = OPS / "RESEND_API_NOTEPAD.txt"
    if notepad.is_file():
        for raw in notepad.read_text(encoding="utf-8-sig", errors="replace").splitlines():
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, _, v = line.partition("=")
            if k.strip() in {"RESEND_NOTIFY_TO", "OPS_NOTIFY_EMAIL", "NOTIFY_EMAIL"} and v.strip():
                return v.strip().strip('"').strip("'")
    return None


def _windows_toast(title: str, body: str) -> bool:
    """Best-effort Win10/11 toast via PowerShell BurntToast or balloon fallback."""
    if os.name != "nt":
        return False
    # Escape for PowerShell single-quoted strings
    t = title.replace("'", "''")[:60]
    b = body.replace("'", "''")[:180]
    ps = (
        f"[Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, "
        f"ContentType = WindowsRuntime] > $null; "
        f"$template = [Windows.UI.Notifications.ToastNotificationManager]::GetTemplateContent("
        f"[Windows.UI.Notifications.ToastTemplateType]::ToastText02); "
        f"$text = $template.GetElementsByTagName('text'); "
        f"$text.Item(0).AppendChild($template.CreateTextNode('{t}')) | Out-Null; "
        f"$text.Item(1).AppendChild($template.CreateTextNode('{b}')) | Out-Null; "
        f"$toast = [Windows.UI.Notifications.ToastNotification]::new($template); "
        f"[Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier('Harbor Ops').Show($toast);"
    )
    try:
        subprocess.run(
            ["powershell", "-NoProfile", "-Command", ps],
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
        return True
    except Exception as exc:  # noqa: BLE001
        LOG.warning("toast failed: %s", exc)
        return False


def _send_resend_email(*, subject: str, html: str, text: str) -> dict[str, Any]:
    to_addr = _load_notify_to()
    if not to_addr:
        return {"ok": False, "skipped": True, "reason": "no RESEND_NOTIFY_TO in notepad/env"}
    resend_dir = OPS / "resend_api"
    if str(resend_dir) not in sys.path:
        sys.path.insert(0, str(OPS))
    try:
        from resend_api.client import load_notepad, require_key, resend_request
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "error": f"resend import: {exc}"}
    try:
        key = require_key()
    except SystemExit as exc:
        return {"ok": False, "error": str(exc)}
    secrets = load_notepad()
    from_addr = (secrets.get("RESEND_FROM") or "").strip() or "Harbor Ops <onboarding@resend.dev>"
    status, payload = resend_request(
        "POST",
        "/emails",
        key,
        body={
            "from": from_addr,
            "to": [to_addr],
            "subject": subject[:200],
            "html": html,
            "text": text,
        },
    )
    ok = 200 <= status < 300
    return {"ok": ok, "status": status, "to": to_addr, "id": (payload or {}).get("id") if isinstance(payload, dict) else None}


def _render_html(alert: dict[str, Any]) -> str:
    steps = "".join(f"<li><code>{s}</code></li>" if s.startswith("python ") or s.startswith("http") else f"<li>{s}</li>" for s in (alert.get("steps") or []))
    tried = "".join(f"<li>{t}</li>" for t in (alert.get("already_tried") or []))
    return f"""<!DOCTYPE html>
<html lang="ro"><head><meta charset="utf-8"/>
<title>ACȚIUNE NECESARĂ — {alert.get('title')}</title>
<style>
body{{font-family:Segoe UI,Georgia,serif;background:#0d1117;color:#e6edf3;margin:0;padding:28px;max-width:820px}}
h1{{color:#ff7b72;font-size:1.4rem}}
.box{{background:#161b22;border:1px solid #30363d;padding:16px;margin:16px 0;border-radius:8px}}
.muted{{color:#8b949e}}
code{{background:#21262d;padding:2px 6px;border-radius:4px}}
ol,ul{{line-height:1.55}}
.ok{{color:#3fb950}}
</style></head><body>
<h1>⚠️ Acțiune necesară de la tine</h1>
<p class="muted">{alert.get('created_at')} · id={alert.get('id')} · severity={alert.get('severity')}</p>
<div class="box"><b>{alert.get('title')}</b><p>{alert.get('summary')}</p></div>
<div class="box"><b>De ce s-a oprit automatizarea</b><p>{alert.get('why')}</p></div>
<div class="box"><b>Ce am încercat deja</b><ul>{tried or '<li>—</li>'}</ul></div>
<div class="box"><b>Ce trebuie să faci TU (pași compleți)</b><ol>{steps or '<li>—</li>'}</ol></div>
<div class="box"><b>După ce termini</b><p>{alert.get('after') or 'Spune agentului „gata” sau rulează: <code>python ops/social_scheduler/cli.py heal --live</code>'}</p></div>
<p class="muted">Harbor Ops · picubiancamaria.com · alert file: {LATEST_HTML}</p>
</body></html>"""


def notify_human_action(
    *,
    title: str,
    summary: str,
    why: str,
    steps: list[str],
    already_tried: list[str] | None = None,
    after: str | None = None,
    severity: str = "high",
    open_html: bool = True,
    email: bool = True,
    toast: bool = True,
    dedupe_key: str | None = None,
) -> dict[str, Any]:
    """Emit a complete human-action alert (file + toast + email)."""
    ALERTS_DIR.mkdir(parents=True, exist_ok=True)
    key = dedupe_key or title
    # Dedupe: skip email/toast spam if same key within open LATEST
    if LATEST_JSON.is_file():
        try:
            prev = json.loads(LATEST_JSON.read_text(encoding="utf-8"))
            if prev.get("dedupe_key") == key and prev.get("status") == "open":
                return {"ok": True, "deduped": True, "id": prev.get("id"), "html": str(LATEST_HTML)}
        except Exception:  # noqa: BLE001
            pass

    alert_id = f"ha_{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}"
    alert = {
        "id": alert_id,
        "dedupe_key": key,
        "status": "open",
        "severity": severity,
        "title": title,
        "summary": summary,
        "why": why,
        "steps": steps,
        "already_tried": already_tried or [],
        "after": after,
        "created_at": _utc_now(),
    }
    LATEST_JSON.write_text(json.dumps(alert, indent=2, ensure_ascii=False), encoding="utf-8")
    html = _render_html(alert)
    LATEST_HTML.write_text(html, encoding="utf-8")
    with HISTORY.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(alert, ensure_ascii=False) + "\n")

    channels: dict[str, Any] = {"file": str(LATEST_HTML)}
    if toast:
        channels["toast"] = _windows_toast("Harbor Ops — acțiune necesară", f"{title}: {summary}"[:180])
    if email:
        text = (
            f"{title}\n\n{summary}\n\nDe ce: {why}\n\nPași:\n"
            + "\n".join(f"{i+1}. {s}" for i, s in enumerate(steps))
            + f"\n\nDupă: {after or 'heal --live'}\n"
        )
        channels["email"] = _send_resend_email(
            subject=f"[Harbor Ops] {title}",
            html=html,
            text=text,
        )
    if open_html:
        try:
            webbrowser.open(LATEST_HTML.resolve().as_uri())
            channels["browser"] = True
        except Exception:  # noqa: BLE001
            channels["browser"] = False

    LOG.warning("HUMAN ACTION required: %s → %s", title, LATEST_HTML)
    return {"ok": True, "id": alert_id, "html": str(LATEST_HTML), "channels": channels, "alert": alert}


def resolve_alert(alert_id: str | None = None) -> None:
    if LATEST_JSON.is_file():
        data = json.loads(LATEST_JSON.read_text(encoding="utf-8"))
        if alert_id and data.get("id") != alert_id:
            return
        data["status"] = "resolved"
        data["resolved_at"] = _utc_now()
        LATEST_JSON.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def resolve_alert_by_dedupe(dedupe_key: str) -> bool:
    """Mark LATEST alert resolved when automation finished the playbook."""
    if not LATEST_JSON.is_file():
        return False
    data = json.loads(LATEST_JSON.read_text(encoding="utf-8"))
    if data.get("dedupe_key") != dedupe_key or data.get("status") == "resolved":
        return False
    data["status"] = "resolved"
    data["resolved_at"] = _utc_now()
    data["resolved_by"] = "automation"
    LATEST_JSON.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    return True


# --- Catalog of complete playbooks (copy-paste ready) ---

PLAYBOOKS: dict[str, dict[str, Any]] = {
    "ig_needs_pages_deploy": {
        "title": "Instagram: trebuie HTTPS public pe site",
        "summary": "Reel-ul e copiat local, dar picubiancamaria.com încă nu servește fișierul.",
        "why": "Meta IG Reels cere un MP4 pe HTTPS public. Automatizarea a hostat fișierul în docs/assets/social_queue/, dar Pages deploy/push a eșuat sau încă nu e live.",
        "steps": [
            "Nu e nevoie de pași manuali dacă heal/runner rulează — `ensure_instagram_https` face host + git push social_queue + wait HEAD 200.",
            "Dacă alerta rămâne open: verifică `git push` auth (origin) și rulează `python ops/social_scheduler/_host_ig_social_queue.py`",
            "Apoi: `python ops/social_scheduler/cli.py heal --live`",
        ],
        "after": "Când URL-ul e 200, alerta se închide singură și IG retry LIVE continuă.",
    },
    "meta_user_token_dead": {
        "title": "Meta: USER token expirat — un login necesar",
        "summary": "Page tokens se reînnoiesc automat, dar USER_ACCESS_TOKEN_LONG_LIVED e mort.",
        "why": "Meta nu permite refresh API pe un user token deja expirat. Trebuie un login scurt în Graph Explorer, o singură dată.",
        "steps": [
            "Deschide https://developers.facebook.com/tools/explorer/ → App: PicuAuthorStudio",
            "Permissions: pages_manage_posts, pages_read_engagement, pages_manage_engagement, pages_show_list, instagram_basic, instagram_content_publish, instagram_manage_comments",
            "Generate Access Token → bifează Pagina Harbor + Pagina 9D",
            "Iconița i lângă token → Access Token Tool → Extend Access Token",
            "Copiază tokenul lung în ops/META_TOKENS_NOTEPAD.txt la linia USER_ACCESS_TOKEN_LONG_LIVED=...",
            "Rulează: python ops/meta_auto_reply/meta_token_refresh.py --execute",
            "Apoi: python ops/social_scheduler/cli.py heal --live",
        ],
        "after": "Din acest moment Page tokens revin automat. Nu mai lipi Page tokens zilnic.",
    },
    "tiktok_needs_token": {
        "title": "TikTok: lipsește access token (acum e doar export)",
        "summary": "Clipul e pregătit în ready_for_tiktok/, dar API-ul nu poate posta fără token.",
        "why": "TIKTOK_ACCESS_TOKEN_* e gol în META_TOKENS_NOTEPAD / .env. Fără el, automatizarea exportă bundle-ul — nu postează live pe TikTok.",
        "steps": [
            "Deschide TikTok for Developers → app-ul studio",
            "Login Kit / Content Posting → autorizează contul Harbor SAU 9D (brand corect)",
            "Copiază access + refresh token în ops/META_TOKENS_NOTEPAD.txt (TIKTOK_ACCESS_TOKEN_HARBOR sau _9D)",
            "Rulează: python ops/social_scheduler/cli.py heal --live",
            "Până atunci poți urca manual din ops/social_scheduler/ready_for_tiktok/",
        ],
        "after": "Cu token, TikTok intră pe același schedule LIVE ca Meta/YouTube.",
    },
    "youtube_oauth_revoked": {
        "title": "YouTube: OAuth expirat pe TOATE canalele — un login necesar",
        "summary": "Tokenurile YouTube (music_9d / ai_books / harbor) sunt invalid_grant. Meta FB/IG continuă; Shorts stau.",
        "why": "Google a revocat refresh tokenul. Automatizarea nu poate reînnoi fără un login browser o singură dată per canal.",
        "steps": [
            "În Cursor/terminal, din harbor-light-website:",
            "python ops/social_scheduler/cli.py youtube-auth --channel music_9d",
            "python ops/social_scheduler/cli.py youtube-auth --channel ai_books",
            "python ops/social_scheduler/cli.py youtube-auth --channel harbor_light",
            "La fiecare comandă: acceptă Google în browser, închide tab-ul Success",
            "Verifică: python ops/social_scheduler/cli.py youtube-auth --status  (connected=true)",
            "Apoi: python ops/social_scheduler/cli.py heal --live",
        ],
        "after": "După re-auth, runner-ul LIVE postează Shorts singur. FB/IG nu depind de asta.",
    },
}


def notify_playbook(playbook_key: str, *, extra_tried: list[str] | None = None, **fmt: Any) -> dict[str, Any]:
    pb = PLAYBOOKS.get(playbook_key)
    if not pb:
        return notify_human_action(
            title=f"Acțiune necesară: {playbook_key}",
            summary=str(fmt),
            why="Cauză necunoscută în catalog — vezi pașii din heal/impact.",
            steps=["python ops/social_scheduler/cli.py heal --live", "python ops/social_scheduler/cli.py impact --open"],
            already_tried=extra_tried or [],
            dedupe_key=playbook_key,
        )
    steps = [s.format(**fmt) if fmt else s for s in pb["steps"]]
    return notify_human_action(
        title=pb["title"],
        summary=pb["summary"].format(**fmt) if fmt else pb["summary"],
        why=pb["why"].format(**fmt) if fmt else pb["why"],
        steps=steps,
        already_tried=extra_tried or [],
        after=pb.get("after"),
        dedupe_key=playbook_key,
    )
