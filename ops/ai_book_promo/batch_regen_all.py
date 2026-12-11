#!/usr/bin/env python3
"""Stage manuscripts + render all AI book promos on the current baseline (no LIVE).

Source: D:\\Romane romance\\coperti serii AI books\\manuscripts
Covers: assets/tech/covers + coperti serii AI books JPGs
Skip: tiny stubs (<50KB), already-PASS baseline Basics (optional --force-all)
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import config
from main import run_pipeline, _slug

MS_DIR = Path(r"D:\Romane romance\coperti serii AI books\manuscripts")
COVERS_SITE = ROOT.parent.parent / "assets" / "tech" / "covers"
COVERS_ALT = Path(r"D:\Romane romance\coperti serii AI books")

# book_key → (title, cover stem hints, skip default)
CATALOG: list[dict] = [
    {
        "key": "prompt_engineering_basics",
        "title": "Prompt Engineering From Basics to Advanced Patterns",
        "globs": ["Prompt_Engineering_From_Basics_to_Advanced_Patterns_KDP.pdf"],
        "covers": ["prompt-engineering-basics.jpg"],
        "baseline_done": True,  # already LIVE-approved
    },
    {
        "key": "prompt_engineering_mastery",
        "title": "Prompt Engineering Mastery",
        "globs": ["Prompt_Engineering_Mastery_KDP.pdf"],
        "covers": ["prompt-engineering-mastery.jpg"],
    },
    {
        "key": "art_of_prompt_engineering",
        "title": "The Art of Prompt Engineering",
        "globs": ["The_Art_of_Prompt_Engineering_KDP.pdf"],
        "covers": ["art-of-prompt-engineering.jpg"],
    },
    # KDP archived 2026-12-11 (Kindle blocked) — do not regen / promo.
    # {
    #     "key": "ai_agents_in_production",
    #     "title": "AI Agents in Production",
    #     "globs": ["AI_Agents_in_Production_KDP.pdf"],
    #     "covers": ["ai-agents-in-production.jpg"],
    # },
    {
        "key": "llm_engineering_building",
        "title": "LLM Engineering: Building Production-Ready Language Models",
        "globs": ["LLM_Engineering_Building_Production_Ready_Language_Models_KDP.epub"],
        "covers": [
            "LLM Engineering Building Production-Ready Language Models Guide for ML Engineers, Software Engineers, and DevOps.jpg",
            "llm-engineering-building-production.jpg",
        ],
        "family": "llm_engineering",
    },
    {
        "key": "llm_engineering_definitive",
        "title": "LLM Engineering: The Definitive Guide",
        "globs": [
            "LLM Engineering The Definitive Guide to Building, Scaling, and Monitoring Production-Ready AI Systems.epub"
        ],
        "covers": [
            "LLM Engineering The Definitive Guide to Building, Scaling, and Monitoring Production-Ready AI Systems .jpg",
            "llm-engineering-definitive.jpg",
        ],
        "family": "llm_engineering",
        # Allow both LLM Engineering titles when --only targets them explicitly
        "dedupe_skip": False,
    },
    {
        "key": "mastering_llms",
        "title": "Mastering Large Language Models",
        "globs": [
            "Mastering Large Language Models From Theory to Production Complete Guide for Developers, Data Scientists, and AI Engineers.epub"
        ],
        "covers": ["mastering-llms.jpg"],
        "min_bytes": 50_000,  # stub is ~15KB — skip
    },
    {
        "key": "b01_ai_for_teachers",
        "title": "AI for Teachers",
        "globs": ["B01_AI_for_Teachers.pdf", "B01_AI_for_Teachers.epub"],
        "covers": ["COVER_B01_Front.jpg", "ai-for-teachers.jpg"],
    },
    {
        "key": "b02_make_money_chatgpt",
        "title": "Make Money with ChatGPT",
        "globs": ["B02_Make_Money_ChatGPT.pdf", "B02_Make_Money_ChatGPT.epub"],
        "covers": ["COVER_B02_Front.jpg", "make-money-chatgpt.jpg"],
    },
    {
        "key": "b03_ai_side_hustles",
        "title": "AI Side Hustles for Beginners",
        "globs": ["B03_AI_Side_Hustles_FINAL.pdf", "B03_AI_Side_Hustles_FINAL.epub"],
        "covers": ["COVER_B03_Front.jpg", "ai-side-hustles.jpg"],
    },
    {
        "key": "b04_chatgpt_for_lawyers",
        "title": "ChatGPT for Lawyers",
        "globs": ["B04_ChatGPT_for_Lawyers.pdf", "B04_ChatGPT_for_Lawyers.epub"],
        "covers": ["COVER_B04_Front.jpg", "chatgpt-for-lawyers.jpg"],
    },
    {
        "key": "b05_10x_productivity",
        "title": "10x Productivity with AI",
        "globs": ["B05_10x_Productivity.pdf", "B05_10x_Productivity.epub"],
        "covers": ["COVER_B05_Front.jpg", "10x-productivity-ai.jpg"],
    },
    {
        "key": "b06_ai_real_estate",
        "title": "AI for Real Estate Agents",
        "globs": ["B06_AI_Real_Estate.pdf", "B06_AI_Real_Estate.epub"],
        "covers": ["COVER_B06_Front.jpg", "ai-for-real-estate.jpg"],
    },
    {
        "key": "b07_automate_your_work",
        "title": "Automate Your Work with AI",
        "globs": ["B07_Automate_Your_Work.pdf", "B07_Automate_Your_Work.epub"],
        "covers": ["COVER_B07_Front.jpg", "automate-your-work-ai.jpg"],
    },
]


def _resolve_book(entry: dict) -> Path | None:
    for name in entry["globs"]:
        p = MS_DIR / name
        if p.is_file():
            return p
    return None


def _resolve_cover(entry: dict) -> Path | None:
    for name in entry.get("covers") or []:
        for root in (COVERS_SITE, COVERS_ALT):
            p = root / name
            if p.is_file():
                return p
    return None


def stage_books() -> list[dict]:
    """Copy manuscripts into sample_books; return ready jobs."""
    dest = config.SAMPLE_BOOKS_DIR
    dest.mkdir(parents=True, exist_ok=True)
    ready: list[dict] = []
    for entry in CATALOG:
        src = _resolve_book(entry)
        if not src:
            print(f"[skip] missing file for {entry['key']}")
            continue
        min_b = int(entry.get("min_bytes") or 50_000)
        if src.stat().st_size < min_b:
            print(f"[skip] stub too small {src.name} ({src.stat().st_size} bytes)")
            continue
        target = dest / src.name
        if (not target.is_file()) or target.stat().st_size != src.stat().st_size:
            shutil.copy2(src, target)
            print(f"[stage] {src.name} → sample_books/")
        else:
            print(f"[stage] ok {src.name}")
        cover = _resolve_cover(entry)
        ready.append({**entry, "book": target, "cover": cover})
    return ready


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--force-all", action="store_true", help="Also re-render Basics baseline")
    p.add_argument("--only", type=str, default="", help="Comma keys to render")
    p.add_argument("--dry-run", action="store_true")
    args = p.parse_args(argv)

    only = {x.strip() for x in args.only.split(",") if x.strip()}
    jobs = stage_books()
    report_path = config.OUTPUT_DIR / "batch_regen_report.json"
    results: list[dict] = []
    seen_families: set[str] = set()

    for job in jobs:
        if only and job["key"] not in only:
            continue
        if job.get("baseline_done") and not args.force_all:
            print(f"[skip] baseline already done: {job['key']}")
            results.append({"key": job["key"], "status": "skipped_baseline", "book": str(job["book"])})
            continue
        family = str(job.get("family") or job["key"])
        if job.get("dedupe_skip") and family in seen_families:
            print(f"[skip] dedupe family={family}: {job['key']}")
            results.append({"key": job["key"], "status": "skipped_dedupe", "family": family})
            continue
        if job.get("dedupe_skip") and family not in seen_families and any(
            j.get("family") == family and not j.get("dedupe_skip") for j in jobs
        ):
            # Prefer the non-dedupe twin in the same batch
            print(f"[skip] dedupe twin deferred: {job['key']} (family={family})")
            results.append({"key": job["key"], "status": "skipped_dedupe", "family": family})
            continue
        if args.dry_run:
            print(f"[dry] would render {job['key']} cover={job.get('cover')}")
            results.append({"key": job["key"], "status": "dry", "cover": str(job.get("cover"))})
            continue
        print(f"\n======== RENDER {job['key']} ========")
        try:
            out = run_pipeline(
                book=job["book"],
                title=job["title"],
                cover=job.get("cover"),
                angle=config.ANGLES[0],
                manual_mode=False,
                resume_plan=None,
                heuristic_if_no_gemini=True,
            )
            seen_families.add(family)
            qa_path = Path(out).with_name(Path(out).stem + "_qa.json")
            status = "unknown"
            if qa_path.is_file():
                status = json.loads(qa_path.read_text(encoding="utf-8")).get("status", "unknown")
            elif "failed_qa" in str(out):
                status = "FAIL"
            row = {
                "key": job["key"],
                "title": job["title"],
                "status": status,
                "mp4": str(out),
                "cover": str(job.get("cover") or ""),
            }
            print(f"[done] {job['key']} → {status} {out}")
        except Exception as exc:
            row = {
                "key": job["key"],
                "title": job["title"],
                "status": "ERROR",
                "error": str(exc)[:500],
                "trace": traceback.format_exc()[-800:],
            }
            print(f"[ERROR] {job['key']}: {exc}")
        results.append(row)
        report_path.write_text(json.dumps(results, indent=2), encoding="utf-8")

    report_path.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"\nWrote {report_path}")
    fails = [r for r in results if r.get("status") in {"FAIL", "ERROR"}]
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
