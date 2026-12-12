#!/usr/bin/env python3
"""Background worker — poll due queue rows and dispatch publishers.

Default forever-loop is dry-run safe (items keep dry_run=1).
Use Windows Task Scheduler / NSSM to run::

    python ops/social_scheduler/scheduler_runner.py --once
    python ops/social_scheduler/scheduler_runner.py --interval 60
"""

from __future__ import annotations

import argparse
import logging
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from cli import _publish_one, _record_live_success  # noqa: E402
from core.database import Database  # noqa: E402
from core.greenlight import brand_is_frozen, load_rules  # noqa: E402
from core.heal import heal_failed  # noqa: E402
from core.paths import LOGS  # noqa: E402

LOGS.mkdir(parents=True, exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    handlers=[
        logging.FileHandler(LOGS / "publisher.log", encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
)
LOG = logging.getLogger("social_scheduler.runner")


def tick(*, live: bool, force_item_live: bool, max_per_tick: int = 1, heal: bool = True) -> int:
    db = Database()
    rules = load_rules()
    if live and rules.get("stop_live_until_greenlight", True) and not force_item_live:
        LOG.error("BLOCKED: stop_live_until_greenlight — run cli.py greenlight first")
        return 0
    # LAW: never leave failed rows hanging — diagnose + remediate each tick
    if heal and live and force_item_live:
        try:
            summary = heal_failed(db, live=True, limit=2)
            if summary.get("scanned"):
                LOG.info(
                    "heal scanned=%s healed=%s",
                    summary.get("scanned"),
                    summary.get("healed"),
                )
        except Exception:  # noqa: BLE001
            LOG.exception("heal tick failed")
        # Proactive: host next IG wave + push social_queue before due publish
        try:
            from core.heal import ensure_instagram_https, _try_deploy_social_queue
            from pathlib import Path

            ig_due = [
                r
                for r in db.list_queue(status="scheduled", limit=80)
                if r.get("platform") == "instagram"
            ][:5]
            for r in ig_due:
                src = Path(r.get("ready_path") or r.get("source_path") or "")
                if not src.is_file():
                    continue
                ensured = ensure_instagram_https(src, queue_id=int(r["id"]))
                LOG.info(
                    "prehost IG id=%s live=%s err=%s",
                    r.get("id"),
                    ensured.get("live_on_site"),
                    ensured.get("error"),
                )
            # Catch any leftover untracked social_queue copies
            _try_deploy_social_queue()
        except Exception:  # noqa: BLE001
            LOG.exception("proactive IG social_queue host failed")
    now = datetime.now(timezone.utc).isoformat()
    due = db.due_items(now)
    if max_per_tick > 0:
        due = due[:max_per_tick]
    n = 0
    for item in due:
        brand = str(item.get("brand") or "")
        if brand_is_frozen(brand, rules):
            qid = item.get("id")
            err = f"brand {brand!r} frozen — skip/cancel due publish"
            if qid:
                db.set_status(int(qid), "cancelled", error=err[:500])
                db.log_publish(qid, str(item.get("platform")), "runner_frozen", False, err[:1500])
            LOG.warning("skipped frozen brand id=%s brand=%s", qid, brand)
            continue
        if force_item_live:
            item = {**item, "dry_run": 0}
        result = _publish_one(item, live=live)
        db.log_publish(
            item.get("id"),
            str(item.get("platform")),
            "runner",
            bool(result.get("ok")),
            str(result)[:1500],
        )
        if result.get("ok") and live and not item.get("dry_run", True):
            _record_live_success(db, item, result)
        elif not result.get("ok"):
            err = str(result.get("error") or "")[:500]
            db.set_status(int(item["id"]), "failed", error=err)
            # Never silently spin — classify + human notify on auth death
            try:
                from core.heal import classify_failure, heal_one

                plan = classify_failure(item, str(result)[:2000])
                if plan.get("cause") == "youtube_oauth_revoked":
                    heal_one(db, {**item, "status": "failed", "last_error": err}, live=False)
                elif plan.get("retryable") and live and force_item_live:
                    # Immediate diagnose for Meta/IG/etc. (heal tick also covers)
                    pass
            except Exception:  # noqa: BLE001
                LOG.exception("post-fail classify/notify failed id=%s", item.get("id"))
        n += 1
        LOG.info("processed id=%s ok=%s utm=%s", item.get("id"), result.get("ok"), result.get("utm_content"))
    return n


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--once", action="store_true")
    p.add_argument("--interval", type=int, default=60, help="Seconds between polls")
    p.add_argument("--live", action="store_true")
    p.add_argument("--force-item-live", action="store_true")
    p.add_argument("--max-per-tick", type=int, default=1, help="Max LIVE publishes per poll (safe default 1)")
    args = p.parse_args(argv)

    if args.live:
        LOG.warning("LIVE mode — due-only, max_per_tick=%s", args.max_per_tick)

    while True:
        n = tick(
            live=bool(args.live),
            force_item_live=bool(args.force_item_live),
            max_per_tick=int(args.max_per_tick),
        )
        LOG.info("tick due=%s", n)
        if args.once:
            break
        time.sleep(max(5, args.interval))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
