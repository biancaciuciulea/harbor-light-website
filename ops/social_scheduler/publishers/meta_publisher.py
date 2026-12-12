"""Meta FB/IG via existing meta_page_publisher.py — dry-run default.

LAW: before every LIVE call, Page tokens are auto-refreshed inside
meta_page_publisher (meta_token_refresh.ensure_fresh_page_tokens).
"""

from __future__ import annotations

import json
import logging
import subprocess
import sys
from pathlib import Path
from typing import Any

from core.paths import OPS, SITE

LOG = logging.getLogger("social_scheduler.meta")


def _meta_brand(brand: str) -> str:
    # Existing ops brands: harbor | nine_d
    if brand == "harbor_light":
        return "harbor"
    return "nine_d"  # music_9d + ai_books share 9D page mix


def _ensure_meta_tokens(*, live: bool) -> dict[str, Any]:
    """Preflight refresh so scheduler fails loud before spawning publisher."""
    if not live:
        return {"ok": True, "skipped": True}
    meta_dir = OPS / "meta_auto_reply"
    if str(meta_dir) not in sys.path:
        sys.path.insert(0, str(meta_dir))
    from meta_token_refresh import ensure_fresh_page_tokens  # noqa: WPS433

    result = ensure_fresh_page_tokens(force=True)
    if not result.get("ok"):
        LOG.error("Meta token auto-refresh failed: %s", result.get("error"))
    else:
        LOG.info("Meta token auto-refresh ok notes=%s", (result.get("notes") or [])[:3])
    return result


def publish_meta(item: dict[str, Any], *, live: bool = False) -> dict[str, Any]:
    from core.greenlight import refuse_if_frozen

    video = Path(item.get("ready_path") or item["source_path"])
    if not video.is_file():
        return {"ok": False, "error": f"missing video {video}"}

    platform = str(item.get("platform") or "facebook")
    if platform not in {"facebook", "instagram"}:
        return {"ok": False, "error": f"meta publisher does not handle {platform}"}

    brand_key = str(item.get("brand") or "")
    going_live = bool(live and not item.get("dry_run", True))
    frozen = refuse_if_frozen(
        brand_key,
        live=going_live,
        platform=platform,
        force_publish=bool(item.get("force_publish")),
    )
    if frozen:
        return frozen
    token_gate = _ensure_meta_tokens(live=going_live)
    if going_live and not token_gate.get("ok"):
        return {
            "ok": False,
            "dry_run": False,
            "error": f"meta token auto-refresh failed: {token_gate.get('error')}",
            "token_refresh": token_gate,
        }

    script = OPS / "meta_auto_reply" / "meta_page_publisher.py"
    brand = _meta_brand(item["brand"])
    cmd = [
        sys.executable,
        str(script),
        "--brand",
        brand,
        "--video",
        str(video),
        "--platform",
        platform,
    ]
    if item.get("caption"):
        # caption file
        cap = video.with_suffix(".sched_caption.txt")
        cap.write_text(str(item["caption"]), encoding="utf-8")
        cmd.extend(["--caption-file", str(cap)])
    if item.get("first_comment"):
        fc = video.with_suffix(".sched_first_comment.txt")
        fc.write_text(str(item["first_comment"]), encoding="utf-8")
        cmd.extend(["--first-comment-file", str(fc)])
    # Instagram LIVE needs public HTTPS — auto host + Pages deploy (never wait for human)
    video_url = None
    meta = item.get("meta") or {}
    if isinstance(item.get("meta_json"), str) and not meta:
        try:
            meta = json.loads(item["meta_json"]) or {}
        except Exception:  # noqa: BLE001
            meta = {}
    video_url = item.get("video_url") or meta.get("video_url")
    if going_live and platform == "instagram":
        from core.heal import ensure_instagram_https

        qid = int(item.get("id") or 0)
        ensured = ensure_instagram_https(video, queue_id=qid or abs(hash(video.name)) % 10_000_000)
        if not ensured.get("live_on_site"):
            return {
                "ok": False,
                "dry_run": False,
                "error": (
                    "instagram HTTPS not live after auto Pages deploy: "
                    f"{ensured.get('error') or ensured.get('wait') or ensured}"
                )[:500],
                "https_ensure": ensured,
            }
        video_url = ensured.get("url") or video_url
        LOG.info("IG HTTPS ready url=%s", video_url)
    if video_url:
        cmd.extend(["--video-url", str(video_url)])
    if going_live:
        cmd.append("--live")
        # Heal/retries must bypass dedupe fingerprint from the prior fail
        cmd.append("--force")
    else:
        cmd.append("--dry-run")

    LOG.info("meta %s brand=%s platform=%s", video.name, brand, platform)
    proc = subprocess.run(
        cmd,
        cwd=str(SITE),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    out = (proc.stdout or "") + (proc.stderr or "")
    return {
        "ok": proc.returncode == 0,
        "dry_run": not going_live,
        "detail": out[-2000:],
        "brand": brand,
        "token_refresh": {"ok": token_gate.get("ok"), "skipped": token_gate.get("skipped")},
    }
