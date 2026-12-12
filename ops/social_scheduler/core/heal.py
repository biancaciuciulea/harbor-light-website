"""Monitor → diagnose → repair failed queue rows. Never leave hangs.

Classifies publish failures, applies remediations (Meta token remint, IG HTTPS
host, requeue), retries LIVE. Called from CLI `heal` and the scheduler runner.
"""

from __future__ import annotations

import json
import logging
import re
import shutil
import sys
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

from .database import Database
from .paths import OPS, SITE
from .utm import prepare_item_tracking

LOG = logging.getLogger("social_scheduler.heal")
BUCHAREST = ZoneInfo("Europe/Bucharest")
SOCIAL_HOST_DIR = SITE / "docs" / "assets" / "social_queue"
SITE_PUBLIC = "https://picubiancamaria.com/assets/social_queue"


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def classify_failure(item: dict[str, Any], detail: str = "") -> dict[str, Any]:
    """Return cause + remediation plan for a failed queue row."""
    blob = detail or item.get("last_error") or ""
    if not blob:
        # Fall back to latest publish_log
        pass
    low = blob.lower()
    platform = str(item.get("platform") or "")

    # YouTube OAuth dead — MUST be before quota (logs contain paused_until_pacific_midnight)
    if (
        "invalid_grant" in low
        or "token has been expired or revoked" in low
        or (
            platform == "youtube"
            and ("re-authorize" in low or "invalid youtube credentials" in low)
        )
    ):
        return {
            "cause": "youtube_oauth_revoked",
            "remediation": "youtube_reauth_human",
            "retryable": False,
            "note": "YouTube OAuth invalid_grant — browser re-auth required",
        }
    if (
        ('"code":190' in blob or "code\":190" in blob)
        or ("oauthexception" in low and "expired" in low)
        or "session has expired" in low
    ):
        return {
            "cause": "meta_token_expired",
            "remediation": "meta_token_refresh",
            "retryable": True,
            "note": "Page/User OAuth 190 — remint Page tokens from USER long-lived",
        }
    if "requires a public https url" in low or "need --video-url" in low or "image-url" in low:
        return {
            "cause": "ig_needs_https_url",
            "remediation": "host_social_queue_https",
            "retryable": True,
            "note": "Instagram Reels need a public HTTPS mp4",
        }
    if platform == "tiktok" and ("export_queue" in low or "tiktok_access_token" in low):
        return {
            "cause": "tiktok_export_only",
            "remediation": "manual_tiktok_or_token",
            "retryable": False,
            "note": "No TIKTOK_ACCESS_TOKEN — export bundle only",
        }
    # Precise quota pause — never match the key name paused_until_pacific_midnight:false
    if "quota soft cap" in low or "paused_until_pacific_midnight': true" in low or (
        "paused_until_pacific_midnight\": true" in low
    ):
        return {
            "cause": "youtube_quota",
            "remediation": "wait_pacific_midnight",
            "retryable": True,
            "note": "YouTube soft cap — reschedule after PT midnight",
        }
    if "missing video" in low or "not found" in low:
        return {
            "cause": "missing_media",
            "remediation": "rescan_sources",
            "retryable": False,
            "note": "Media path missing on disk",
        }
    if platform in {"facebook", "instagram"} and item.get("status") == "failed":
        # Unknown Meta fail — still retry once after token refresh
        return {
            "cause": "meta_unknown",
            "remediation": "meta_token_refresh_then_retry",
            "retryable": True,
            "note": "Meta fail without clear class — refresh tokens + retry",
        }
    return {
        "cause": "unknown",
        "remediation": "inspect_logs",
        "retryable": False,
        "note": "No automatic remediation matched",
    }


def _latest_log_detail(db: Database, queue_id: int) -> str:
    for log in db.list_publish_logs(limit=300):
        if int(log.get("queue_id") or 0) == int(queue_id):
            return str(log.get("detail") or "")
    return ""


def _url_is_live(url: str, *, timeout: float = 20.0) -> bool:
    try:
        req = urllib.request.Request(url, method="HEAD")
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return 200 <= int(resp.status) < 400
    except Exception:  # noqa: BLE001
        return False


def wait_until_url_live(
    url: str,
    *,
    timeout_s: float = 180.0,
    poll_s: float = 8.0,
) -> dict[str, Any]:
    """Poll public HTTPS until Pages serves the asset (or timeout)."""
    import time

    started = time.monotonic()
    attempts = 0
    while True:
        attempts += 1
        if _url_is_live(url):
            return {
                "ok": True,
                "live": True,
                "attempts": attempts,
                "elapsed_s": round(time.monotonic() - started, 1),
            }
        if time.monotonic() - started >= timeout_s:
            return {
                "ok": False,
                "live": False,
                "attempts": attempts,
                "elapsed_s": round(time.monotonic() - started, 1),
                "error": "pages_url_not_live_yet",
            }
        time.sleep(max(1.0, poll_s))


def host_for_instagram(video: Path, *, queue_id: int) -> dict[str, Any]:
    """Copy mp4 into docs/assets/social_queue and return public URL if live."""
    if not video.is_file():
        return {"ok": False, "error": f"missing {video}"}
    SOCIAL_HOST_DIR.mkdir(parents=True, exist_ok=True)
    dest_name = f"q{queue_id}_{video.name}"
    dest = SOCIAL_HOST_DIR / dest_name
    if not dest.is_file() or dest.stat().st_size != video.stat().st_size:
        shutil.copy2(video, dest)
    # Mirror into assets/ for generator parity if present
    assets_mirror = SITE / "assets" / "social_queue"
    assets_mirror.mkdir(parents=True, exist_ok=True)
    shutil.copy2(dest, assets_mirror / dest_name)

    url = f"{SITE_PUBLIC}/{dest_name}"
    live = _url_is_live(url)
    return {
        "ok": True,
        "path": str(dest),
        "url": url,
        "live_on_site": live,
        "needs_pages_deploy": not live,
    }


def ensure_instagram_https(video: Path, *, queue_id: int) -> dict[str, Any]:
    """Host → Pages deploy → wait until picubiancamaria.com serves the MP4.

    Law: never leave IG LIVE blocked on human „push social_queue”. Agents and
    the scheduler call this before every Instagram LIVE publish.
    """
    hosted = host_for_instagram(video, queue_id=queue_id)
    if not hosted.get("ok"):
        return hosted
    out: dict[str, Any] = {**hosted, "deploy": None, "wait": None}
    if hosted.get("live_on_site"):
        out["needs_pages_deploy"] = False
        try:
            from .human_notify import resolve_alert_by_dedupe

            resolve_alert_by_dedupe("ig_needs_pages_deploy")
        except Exception:  # noqa: BLE001
            pass
        return out

    deploy = _try_deploy_social_queue()
    out["deploy"] = deploy
    if not deploy.get("ok"):
        out["error"] = f"pages_deploy_failed: {deploy.get('error') or deploy}"
        return out

    wait = wait_until_url_live(str(hosted["url"]), timeout_s=180.0, poll_s=8.0)
    out["wait"] = wait
    if wait.get("live"):
        out["live_on_site"] = True
        out["needs_pages_deploy"] = False
        try:
            from .human_notify import resolve_alert_by_dedupe

            resolve_alert_by_dedupe("ig_needs_pages_deploy")
        except Exception:  # noqa: BLE001
            pass
        return out

    out["needs_pages_deploy"] = True
    out["error"] = wait.get("error") or "pages_not_live_after_push"
    return out


def _refresh_meta_tokens() -> dict[str, Any]:
    meta_dir = OPS / "meta_auto_reply"
    if str(meta_dir) not in sys.path:
        sys.path.insert(0, str(meta_dir))
    from meta_token_refresh import ensure_fresh_page_tokens

    return ensure_fresh_page_tokens(force=True)


def _try_deploy_social_queue() -> dict[str, Any]:
    """Surgical git add/commit/push of social_queue assets for IG HTTPS."""
    import subprocess

    paths = [
        "docs/assets/social_queue",
        "assets/social_queue",
    ]
    try:
        subprocess.run(
            ["git", "add", "--", *paths],
            cwd=str(SITE),
            check=False,
            capture_output=True,
            text=True,
        )
        st = subprocess.run(
            ["git", "status", "--porcelain", "--", *paths],
            cwd=str(SITE),
            capture_output=True,
            text=True,
            check=False,
        )
        if not (st.stdout or "").strip():
            return {"ok": True, "skipped": True, "reason": "nothing_to_commit"}
        msg = "ops: host social_queue assets for Instagram HTTPS"
        # One-off identity from repo history — do NOT rewrite git config
        c = subprocess.run(
            [
                "git",
                "-c",
                "user.name=Bianca-Maria Picu",
                "-c",
                "user.email=ing.biancaciuciulea@yahoo.com",
                "commit",
                "-m",
                msg,
            ],
            cwd=str(SITE),
            capture_output=True,
            text=True,
            check=False,
        )
        if c.returncode != 0 and "nothing to commit" not in (c.stdout or "") + (c.stderr or ""):
            return {"ok": False, "error": (c.stderr or c.stdout or "commit failed")[:400]}
        p = subprocess.run(
            ["git", "push", "origin", "HEAD"],
            cwd=str(SITE),
            capture_output=True,
            text=True,
            check=False,
        )
        if p.returncode != 0:
            return {"ok": False, "error": (p.stderr or p.stdout or "push failed")[:400]}
        return {"ok": True, "pushed": True}
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "error": str(exc)}


def _notify_if_human_needed(plan: dict[str, Any], actions: list[Any]) -> dict[str, Any] | None:
    from .human_notify import notify_playbook

    cause = plan.get("cause")
    if cause == "youtube_oauth_revoked":
        return notify_playbook(
            "youtube_oauth_revoked",
            extra_tried=[str(a) for a in actions[-5:]] or ["runner/heal saw invalid_grant"],
        )
    if cause == "meta_token_expired" and any(
        isinstance(a, dict) and a.get("meta_token_refresh", {}).get("ok") is False for a in actions
    ):
        return notify_playbook("meta_user_token_dead", extra_tried=[str(a) for a in actions[-3:]])
    if cause == "tiktok_export_only":
        return notify_playbook("tiktok_needs_token", extra_tried=[str(a) for a in actions[-3:]])
    return None


def requeue_soon(db: Database, queue_id: int, *, minutes: int = 3) -> None:
    when = _utc_now() + timedelta(minutes=minutes)
    local = when.astimezone(BUCHAREST)
    db.reschedule(queue_id, scheduled_local=local.isoformat(), scheduled_utc=when.isoformat())


def _default_publish(item: dict[str, Any], *, live: bool) -> dict[str, Any]:
    from publishers import publish_meta, publish_pinterest, publish_tiktok, publish_youtube
    from .greenlight import refuse_if_frozen
    from .utm import prepare_item_tracking as _prep

    tracked = _prep(item)
    platform = tracked.get("platform")
    going_live = bool(live and not tracked.get("dry_run", True))
    frozen = refuse_if_frozen(
        str(tracked.get("brand") or ""),
        live=going_live,
        platform=str(platform or ""),
    )
    if frozen:
        return frozen
    if platform == "youtube":
        result = publish_youtube(tracked, live=live)
    elif platform in {"facebook", "instagram"}:
        result = publish_meta(tracked, live=live)
    elif platform == "pinterest":
        result = publish_pinterest(tracked, live=live)
    elif platform == "tiktok":
        result = publish_tiktok(tracked, live=live)
    else:
        return {"ok": False, "error": f"unknown platform {platform}"}
    result["utm_content"] = tracked.get("utm_content")
    return result


def _record_success(db: Database, item: dict[str, Any], result: dict[str, Any]) -> None:
    qid = item.get("id")
    if not qid:
        return
    external = result.get("video_id") or result.get("external_id") or result.get("id")
    permalink = result.get("url") or result.get("permalink")
    if external and not permalink and item.get("platform") == "youtube":
        permalink = f"https://youtu.be/{external}"
    db.record_publish_result(
        int(qid),
        external_id=str(external) if external else None,
        permalink=str(permalink) if permalink else None,
        utm_content=result.get("utm_content") or item.get("utm_content"),
        status="published",
    )


def heal_one(
    db: Database,
    item: dict[str, Any],
    *,
    live: bool = True,
    publish_fn: Any = None,
) -> dict[str, Any]:
    """Diagnose + remediate + optional LIVE retry for one failed row."""
    publish = publish_fn or _default_publish
    qid = int(item["id"])
    detail = _latest_log_detail(db, qid)
    plan = classify_failure(item, detail)
    out: dict[str, Any] = {
        "id": qid,
        "platform": item.get("platform"),
        "slug": item.get("slug"),
        "plan": plan,
        "actions": [],
        "ok": False,
    }

    if not plan.get("retryable"):
        out["actions"].append(f"non-retryable: {plan.get('note')}")
        db.set_status(qid, "failed", error=str(plan.get("note") or "non-retryable")[:500])
        note = _notify_if_human_needed(plan, out["actions"])
        if note:
            out["human_notify"] = note
        return out

    rem = plan.get("remediation")
    meta_extra: dict[str, Any] = {}
    try:
        meta_extra = json.loads(item.get("meta_json") or "{}")
    except json.JSONDecodeError:
        meta_extra = {}

    if rem in {"meta_token_refresh", "meta_token_refresh_then_retry"}:
        ref = _refresh_meta_tokens()
        out["actions"].append({"meta_token_refresh": {"ok": ref.get("ok"), "error": ref.get("error")}})
        if not ref.get("ok"):
            db.set_status(qid, "failed", error=f"heal token refresh failed: {ref.get('error')}"[:500])
            note = _notify_if_human_needed(plan, out["actions"])
            if note:
                out["human_notify"] = note
            return out

    if rem == "host_social_queue_https" or (
        item.get("platform") == "instagram" and plan["cause"] in {"ig_needs_https_url", "meta_unknown"}
    ):
        video = Path(item.get("ready_path") or item.get("source_path") or "")
        hosted = host_for_instagram(video, queue_id=qid)
        out["actions"].append({"host": hosted})
        if not hosted.get("ok"):
            db.set_status(qid, "failed", error=str(hosted.get("error"))[:500])
            return out
        meta_extra["video_url"] = hosted["url"]
        meta_extra["hosted_path"] = hosted.get("path")
        if hosted.get("needs_pages_deploy"):
            raw = (
                "https://raw.githubusercontent.com/biancaciuciulea/harbor-light-website/main/"
                f"docs/assets/social_queue/{Path(hosted['path']).name}"
            )
            meta_extra["video_url_candidates"] = [hosted["url"], raw]
            out["actions"].append({"needs_pages_deploy": True, "candidates": meta_extra["video_url_candidates"]})
            # Auto deploy + wait for Pages HTTPS (do not mark live until HEAD 200)
            ensured = ensure_instagram_https(video, queue_id=qid)
            out["actions"].append(
                {
                    "pages_deploy": ensured.get("deploy"),
                    "wait": ensured.get("wait"),
                    "live_on_site": ensured.get("live_on_site"),
                }
            )
            if ensured.get("live_on_site"):
                hosted["live_on_site"] = True
                hosted["needs_pages_deploy"] = False
                meta_extra["video_url"] = ensured.get("url") or hosted["url"]
            else:
                from .human_notify import notify_playbook

                out["human_notify"] = notify_playbook(
                    "ig_needs_pages_deploy",
                    extra_tried=[
                        f"hosted → {hosted.get('path')}",
                        f"url → {hosted.get('url')}",
                        f"deploy → {ensured.get('deploy')}",
                        f"wait → {ensured.get('wait') or ensured.get('error')}",
                    ],
                    url=hosted.get("url") or "",
                )

    if rem == "wait_pacific_midnight":
        requeue_soon(db, qid, minutes=60)
        out["actions"].append("rescheduled +60m for quota")
        out["ok"] = True
        return out

    # Persist meta + requeue as scheduled for immediate retry
    item = {**item, "meta": meta_extra, "meta_json": json.dumps(meta_extra), "dry_run": 0 if live else 1}
    # Update meta_json on row
    with db.connect() as conn:
        conn.execute(
            "UPDATE media_queue SET meta_json=?, status='scheduled', last_error=NULL, updated_at=? WHERE id=?",
            (json.dumps(meta_extra, ensure_ascii=False), _utc_now().isoformat(), qid),
        )
    requeue_soon(db, qid, minutes=1)
    item["scheduled_utc"] = (_utc_now() + timedelta(minutes=1)).isoformat()

    if not live:
        out["ok"] = True
        out["actions"].append("requeued dry (no LIVE retry)")
        return out

    tracked = prepare_item_tracking({**item, "id": qid, "dry_run": 0})
    # Prefer hosted HTTPS for IG
    if tracked.get("platform") == "instagram":
        url = meta_extra.get("video_url")
        if url:
            tracked["video_url"] = url
            tracked["meta"] = {**(tracked.get("meta") or {}), "video_url": url}

    result = publish(tracked, live=True)
    db.log_publish(qid, str(item.get("platform")), "heal", bool(result.get("ok")), json.dumps(result, default=str)[:1500])
    out["publish"] = {
        "ok": result.get("ok"),
        "error": result.get("error"),
        "url": result.get("url") or result.get("permalink"),
    }
    if result.get("ok") and not result.get("dry_run", True):
        _record_success(db, tracked, result)
        out["ok"] = True
        out["actions"].append("LIVE retry succeeded")
    elif result.get("ok") and result.get("dry_run"):
        db.set_status(qid, "failed", error="heal got dry_run ok — not a real publish")
        out["actions"].append("dry_run ok — left failed")
    else:
        err = str(result.get("error") or result.get("detail") or "heal retry failed")[:500]
        db.set_status(qid, "failed", error=err)
        out["actions"].append(f"LIVE retry failed: {err[:200]}")
        note = _notify_if_human_needed(plan, out["actions"])
        if note:
            out["human_notify"] = note
        elif "https" in err.lower() or plan.get("cause") == "ig_needs_https_url":
            from .human_notify import notify_playbook

            out["human_notify"] = notify_playbook(
                "ig_needs_pages_deploy",
                extra_tried=out["actions"][-5:],
            )
    return out


def heal_failed(
    db: Database | None = None,
    *,
    live: bool = True,
    limit: int = 10,
) -> dict[str, Any]:
    """Scan failed rows, remediate, retry. Returns summary."""
    db = db or Database()
    failed = db.list_queue(status="failed", limit=limit)
    results = []
    for item in failed:
        try:
            results.append(heal_one(db, item, live=live))
        except Exception as exc:  # noqa: BLE001
            LOG.exception("heal failed id=%s", item.get("id"))
            results.append({"id": item.get("id"), "ok": False, "error": str(exc)})
    return {
        "scanned": len(failed),
        "healed": sum(1 for r in results if r.get("ok")),
        "results": results,
        "at": _utc_now().isoformat(),
    }
