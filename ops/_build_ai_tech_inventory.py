#!/usr/bin/env python3
"""One-shot builder for ops/ai_tech_promo_inventory.json (AI/tech promo lane)."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(r"D:\Romane romance\coperti serii AI books")
SITE = Path(r"D:\Romane romance\harbor-light-website")
OUT = SITE / "ops" / "ai_tech_promo_inventory.json"


def _ms(name: str) -> dict:
    p = ROOT / "manuscripts" / name
    return {
        "file": name,
        "path": str(p),
        "exists": p.is_file(),
        "bytes": p.stat().st_size if p.is_file() else 0,
    }


def _fa(name: str) -> dict:
    p = ROOT / name
    return {
        "file": name,
        "path": str(p),
        "exists": p.is_file(),
        "bytes": p.stat().st_size if p.is_file() else 0,
    }


def main() -> None:
    books: list[dict] = [
        {
            "id": "b01_ai_for_teachers",
            "series": "The AI Engineer's Series",
            "code": "B01",
            "title": "AI for Teachers: Save 6 Weeks a Year, Plan Faster, Grade Smarter",
            "asin": "B0HCV6D5ZN",
            "amazon_link": "https://www.amazon.com/dp/B0HCV6D5ZN",
            "site_cover": "assets/tech/covers/ai-for-teachers.jpg",
            "folder_cover": "COVER_B01_Front.jpg",
            "formats_local": ["pdf", "epub"],
            "manuscript_files": [
                _ms("B01_AI_for_Teachers.pdf"),
                _ms("B01_AI_for_Teachers.epub"),
            ],
            "site_linked": True,
        },
        {
            "id": "b02_make_money_chatgpt",
            "series": "The AI Engineer's Series",
            "code": "B02",
            "title": "Make Money with ChatGPT: The Freelancer's Complete Playbook for AI-Powered Income",
            "asin": "B0HCZ8TMHH",
            "amazon_link": "https://www.amazon.com/dp/B0HCZ8TMHH",
            "paperback_asin": "B0HD14HJWF",
            "paperback_link": "https://www.amazon.com/dp/B0HD14HJWF",
            "site_cover": "assets/tech/covers/make-money-chatgpt.jpg",
            "folder_cover": "COVER_B02_Front.jpg",
            "formats_local": ["pdf", "epub"],
            "manuscript_files": [
                _ms("B02_Make_Money_ChatGPT.pdf"),
                _ms("B02_Make_Money_ChatGPT.epub"),
            ],
            "site_linked": True,
        },
        {
            "id": "b03_ai_side_hustles",
            "series": "The AI Engineer's Series",
            "code": "B03",
            "title": "AI Side Hustles for Beginners: 8 Complete Starter Kits, Start in 48 Hours",
            "asin": "B0HCYYLRRJ",
            "amazon_link": "https://www.amazon.com/dp/B0HCYYLRRJ",
            "site_cover": "assets/tech/covers/ai-side-hustles.jpg",
            "folder_cover": "COVER_B03_Front.jpg",
            "formats_local": ["pdf", "epub"],
            "manuscript_files": [
                _ms("B03_AI_Side_Hustles_FINAL.pdf"),
                _ms("B03_AI_Side_Hustles_FINAL.epub"),
            ],
            "site_linked": True,
        },
        {
            "id": "b04_chatgpt_for_lawyers",
            "series": "The AI Engineer's Series",
            "code": "B04",
            "title": "ChatGPT for Lawyers: Save 12 Hours Per Week, Bill More, Burn Out Less",
            "asin": "B0GXQHDHKZ",
            "amazon_link": "https://www.amazon.com/dp/B0GXQHDHKZ",
            "site_cover": "assets/tech/covers/chatgpt-for-lawyers.jpg",
            "folder_cover": "COVER_B04_Front.jpg",
            "formats_local": ["pdf", "epub"],
            "manuscript_files": [
                _ms("B04_ChatGPT_for_Lawyers.pdf"),
                _ms("B04_ChatGPT_for_Lawyers.epub"),
            ],
            "site_linked": True,
        },
        {
            "id": "b05_10x_productivity",
            "series": "The AI Engineer's Series",
            "code": "B05",
            "title": "10x Productivity with AI: Work Smarter, Leave On Time, Reclaim Your Focus",
            "asin": "B0HCZLC2DS",
            "amazon_link": "https://www.amazon.com/dp/B0HCZLC2DS",
            "site_cover": "assets/tech/covers/10x-productivity-ai.jpg",
            "folder_cover": "COVER_B05_Front.jpg",
            "formats_local": ["pdf", "epub"],
            "manuscript_files": [
                _ms("B05_10x_Productivity.pdf"),
                _ms("B05_10x_Productivity.epub"),
            ],
            "site_linked": True,
            "notes": "Folder cover art may read as marketing-themed variant of the 10x Productivity title.",
        },
        {
            "id": "b06_ai_real_estate",
            "series": "The AI Engineer's Series",
            "code": "B06",
            "title": "AI for Real Estate Agents: Close More Deals, Respond Faster, Spend Less Time on Admin",
            "asin": "B0HCZNBCT2",
            "amazon_link": "https://www.amazon.com/dp/B0HCZNBCT2",
            "site_cover": "assets/tech/covers/ai-for-real-estate.jpg",
            "folder_cover": "COVER_B06_Front.jpg",
            "formats_local": ["pdf", "epub"],
            "manuscript_files": [
                _ms("B06_AI_Real_Estate.pdf"),
                _ms("B06_AI_Real_Estate.epub"),
            ],
            "site_linked": True,
        },
        {
            "id": "b07_automate_your_work",
            "series": "The AI Engineer's Series",
            "code": "B07",
            "title": "Automate Your Work with AI: 10 Automations That Give You 10 Hours Back Every Week",
            "asin": "B0HCZLBJXS",
            "amazon_link": "https://www.amazon.com/dp/B0HCZLBJXS",
            "site_cover": "assets/tech/covers/automate-your-work-ai.jpg",
            "folder_cover": "COVER_B07_Front.jpg",
            "formats_local": ["pdf", "epub"],
            "manuscript_files": [
                _ms("B07_Automate_Your_Work.pdf"),
                _ms("B07_Automate_Your_Work.epub"),
            ],
            "site_linked": True,
        },
        {
            "id": "prompt_engineering_mastery",
            "series": "The 1'st AI Engineering Series",
            "code": None,
            "title": "Prompt Engineering Mastery: The Definitive Guide to LLMs, Advanced RAG, and Agentic Workflows (2026 Edition)",
            "asin": "B0GS77LKB2",
            "amazon_link": "https://www.amazon.com/dp/B0GS77LKB2",
            "site_cover": "assets/tech/covers/prompt-engineering-mastery.jpg",
            "folder_cover": (
                "Prompt Engineering Mastery The Definitive Guide to LLMs, "
                "Advanced RAG, and Agentic Workflows (2026 Edition) .jpg"
            ),
            "formats_local": ["pdf"],
            "manuscript_files": [_ms("Prompt_Engineering_Mastery_KDP.pdf")],
            "site_linked": True,
            "gaps": ["local_epub_missing"],
        },
        {
            "id": "llm_engineering_building_production",
            "series": "The 1'st AI Engineering Series",
            "code": None,
            "title": (
                "LLM Engineering: Building Production-Ready Language Models: "
                "Guide for ML Engineers, Software Engineers, and DevOps"
            ),
            "asin": "B0GRMHPWD8",
            "amazon_link": "https://www.amazon.com/dp/B0GRMHPWD8",
            "site_cover": "assets/tech/covers/llm-engineering-building-production.jpg",
            "folder_cover": (
                "LLM Engineering Building Production-Ready Language Models "
                "Guide for ML Engineers, Software Engineers, and DevOps.jpg"
            ),
            "formats_local": ["epub"],
            "manuscript_files": [
                _ms("LLM_Engineering_Building_Production_Ready_Language_Models_KDP.epub")
            ],
            "site_linked": True,
            "gaps": ["local_pdf_missing"],
        },
        {
            "id": "mastering_llms",
            "series": "The 1'st AI Engineering Series",
            "code": None,
            "title": (
                "Mastering Large Language Models: From Theory to Production: "
                "Complete Guide for Developers, Data Scientists, and AI Engineers"
            ),
            "asin": "B0GRGR4DHP",
            "amazon_link": "https://www.amazon.com/dp/B0GRGR4DHP",
            "site_cover": "assets/tech/covers/mastering-llms.jpg",
            "folder_cover": (
                "Mastering Large Language Models From Theory to Production "
                "Complete Guide for Developers, Data Scientists, and AI Engineers.jpg"
            ),
            "formats_local": ["epub"],
            "manuscript_files": [
                _ms(
                    "Mastering Large Language Models From Theory to Production "
                    "Complete Guide for Developers, Data Scientists, and AI Engineers.epub"
                )
            ],
            "site_linked": True,
            "gaps": ["local_pdf_missing", "epub_suspiciously_small_14kb"],
            "notes": (
                "Local EPUB is only ~14.7 KB — likely corrupt/placeholder. "
                "Re-export before any re-upload."
            ),
        },
        {
            "id": "art_of_prompt_engineering",
            "series": "The 1'st AI Engineering Series",
            "code": None,
            "title": "The Art of Prompt Engineering: Maximizing LLM Performance",
            "asin": "B0GSC87H47",
            "amazon_link": "https://www.amazon.com/dp/B0GSC87H47",
            "site_cover": "assets/tech/covers/art-of-prompt-engineering.jpg",
            "folder_cover": "The Art of Prompt Engineering Maximizing LLM Performance.jpg",
            "formats_local": ["pdf"],
            "manuscript_files": [_ms("The_Art_of_Prompt_Engineering_KDP.pdf")],
            "site_linked": True,
            "gaps": ["local_epub_missing"],
        },
        {
            "id": "prompt_engineering_basics",
            "series": "The 1'st AI Engineering Series",
            "code": None,
            "title": (
                "Prompt Engineering: From Basics to Advanced Patterns: "
                "A Practical Guide from First Prompts to Reliable AI Workflows"
            ),
            "asin": "B0GSH9XQF2",
            "amazon_link": "https://www.amazon.com/dp/B0GSH9XQF2",
            "site_cover": "assets/tech/covers/prompt-engineering-basics.jpg",
            "folder_cover": (
                "Prompt Engineering From Basics to Advanced Patterns "
                "A Practical Guide from First Prompts to Reliable AI Workflows.jpg"
            ),
            "formats_local": ["pdf"],
            "manuscript_files": [
                _ms("Prompt_Engineering_From_Basics_to_Advanced_Patterns_KDP.pdf")
            ],
            "site_linked": True,
            "gaps": ["local_epub_missing"],
        },
        {
            "id": "ai_agents_in_production",
            "series": "The 1'st AI Engineering Series",
            "code": None,
            "title": "AI Agents in Production: Building Reliable, Scalable, and Secure LLM Agents",
            "asin": "B0GV9C3ZXP",
            "amazon_link": "https://www.amazon.com/dp/B0GV9C3ZXP",
            "kindle_asin": "B0GHPVL52F",
            "kindle_blocked": True,
            "kdp_archived": True,
            "promo_frozen": True,
            "site_cover": "assets/tech/covers/ai-agents-in-production.jpg",
            "folder_cover": "AI Agents in production.jpg",
            "formats_local": ["pdf"],
            "manuscript_files": [_ms("AI_Agents_in_Production_KDP.pdf")],
            "site_linked": True,
            "gaps": ["local_epub_missing"],
        },
        {
            "id": "llm_engineering_definitive",
            "series": "The 1'st AI Engineering Series",
            "code": None,
            "title": (
                "LLM Engineering: The Definitive Guide to Building, Scaling, "
                "and Monitoring Production-Ready AI Systems"
            ),
            "asin": "B0GSL5DCHN",
            "amazon_link": "https://www.amazon.com/dp/B0GSL5DCHN",
            "site_cover": "assets/tech/covers/llm-engineering-definitive.jpg",
            "folder_cover": (
                "LLM Engineering The Definitive Guide to Building, Scaling, "
                "and Monitoring Production-Ready AI Systems .jpg"
            ),
            "formats_local": ["epub"],
            "manuscript_files": [
                _ms(
                    "LLM Engineering The Definitive Guide to Building, Scaling, "
                    "and Monitoring Production-Ready AI Systems.epub"
                )
            ],
            "site_linked": True,
            "gaps": ["local_pdf_missing"],
        },
    ]

    for b in books:
        fc = b.get("folder_cover")
        sc = b.get("site_cover")
        b["folder_cover_path"] = str(ROOT / fc) if fc else None
        b["folder_cover_exists"] = bool(fc) and (ROOT / fc).is_file()
        b["site_cover_path"] = str(SITE / sc) if sc else None
        b["site_cover_exists"] = bool(sc) and (SITE / sc).is_file()

    companions: list[dict] = [
        {
            "id": "prompt_companion",
            "title": "The AI Engineer's Series — Complete Prompt Companion",
            "type": "gumroad_pdf",
            "gumroad_link": "https://picubiancamaria.gumroad.com/l/rgnko",
            "slug": "rgnko",
            "site_cover": "assets/tech/covers/prompt-companion-gumroad.jpg",
            "site_cover_exists": (
                SITE / "assets/tech/covers/prompt-companion-gumroad.jpg"
            ).is_file(),
            "folder_assets": {
                "cover": _fa("cover gumroad.jpeg"),
                "thumbnail": _fa("tumbnail gumroad.jpeg"),
            },
            "local_manuscript_file": _ms("AI_Engineers_Series_Companion.pdf"),
            "site_linked": True,
            "paywall_unlock": True,
            "upload_status": "live_on_site_config",
            "price_notes": None,
        },
        {
            "id": "offline_book_copilot",
            "title": "Offline Book Copilot — Study Any PDF or EPUB on Your Own Machine",
            "type": "gumroad_app_zip",
            "gumroad_link": "https://picubiancamaria.gumroad.com/l/pktikn",
            "slug": "pktikn",
            "site_cover": "assets/tech/covers/offline-book-copilot-gumroad.jpg",
            "site_cover_exists": (
                SITE / "assets/tech/covers/offline-book-copilot-gumroad.jpg"
            ).is_file(),
            "youtube_id": "HAWool_dJRg",
            "youtube_url": "https://youtu.be/HAWool_dJRg",
            "folder_assets": {
                "cover": _fa("cover copilot gumroad.jpeg"),
                "thumbnail": _fa("tumbnail copilot gumroad.jpeg"),
            },
            "product_files": [
                {
                    "file": "AI_Engineers_Series_Companion_Repo_20261110-offline-v2.zip",
                    "path": str(
                        ROOT
                        / "copilot gumroad"
                        / "AI_Engineers_Series_Companion_Repo_20261110-offline-v2.zip"
                    ),
                    "bytes": 101128565,
                    "sha256": (
                        "fcf60d66aa3b2304a04ba668241e95ebc52c50693a52b86574c20f2bea2b9b92"
                    ),
                    "built_at": "2026-11-10T17:16:05.099245+00:00",
                    "file_count": 305,
                },
                {
                    "file": "AI_Engineers_Series_Companion_Repo_FIXED.zip",
                    "path": str(
                        ROOT
                        / "copilot gumroad"
                        / "AI_Engineers_Series_Companion_Repo_FIXED.zip"
                    ),
                    "bytes": 101128565,
                    "notes": "Same byte size as offline-v2 — likely duplicate/alias.",
                },
                {
                    "file": (
                        "AI_Engineers_Series_Companion_Repo_20261110-offline-v2.manifest.json"
                    ),
                    "path": str(
                        ROOT
                        / "copilot gumroad"
                        / "AI_Engineers_Series_Companion_Repo_20261110-offline-v2.manifest.json"
                    ),
                    "bytes": 833,
                },
            ],
            "site_linked": True,
            "upload_status": "url_live_in_config_product_files_ready_locally",
            "price_notes": None,
            "notes": (
                "Gumroad URL already in GUMROAD_COMPANIONS. Local ZIP (~96 MB) ready "
                "for replace-upload if storefront file needs refresh. No price notes "
                "in folder."
            ),
        },
    ]

    inventory = {
        "schema_version": 1,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "brand_lane": "nine_d",
        "brand_label": "9D Music & Prose / tech catalog",
        "brand_law": {
            "promo_channels": ["facebook_9d", "instagram_9d", "tiktok_9d"],
            "site_cta": "https://picubiancamaria.com/tech-books.html",
            "never": [
                "harbor_soft_hour",
                "harbor-light.html",
                "pinterest_arc",
                "romance_assets",
            ],
            "source_of_truth": "ops/BRAND_CHANNEL_SPLIT.md",
        },
        "source_folder": str(ROOT),
        "site_root": str(SITE),
        "site_page": "https://picubiancamaria.com/tech-books.html",
        "config_keys": [
            "TECH_BOOKS",
            "GUMROAD_COMPANIONS",
            "READER_BONUS",
            "TECH_SERIES_AMAZON",
        ],
        "series_amazon": {
            "The AI Engineer's Series": "https://www.amazon.com/dp/B0HCZGYN3N",
            "The 1'st AI Engineering Series": "https://www.amazon.com/dp/B0HDL2VS4F",
        },
        "counts": {
            "kindle_books": len(books),
            "gumroad_companions": len(companions),
            "manuscript_files_on_disk": len(list((ROOT / "manuscripts").glob("*"))),
            "cover_files_in_folder": len([p for p in ROOT.iterdir() if p.is_file()]),
            "site_linked_books": sum(1 for b in books if b.get("site_linked")),
            "books_with_asin": sum(1 for b in books if b.get("asin")),
            "books_missing_asin": sum(1 for b in books if not b.get("asin")),
        },
        "books": books,
        "gumroad_companions": companions,
        "folder_marketing_assets": [
            {"file": "cover gumroad.jpeg", "role": "prompt_companion_cover"},
            {
                "file": "tumbnail gumroad.jpeg",
                "role": "prompt_companion_thumbnail",
                "typo": "tumbnail",
            },
            {"file": "cover copilot gumroad.jpeg", "role": "copilot_cover"},
            {
                "file": "tumbnail copilot gumroad.jpeg",
                "role": "copilot_thumbnail",
                "typo": "tumbnail",
            },
        ],
        "gaps": [
            "No price notes / price sheet found in source folder.",
            "Engineering series local formats incomplete (PDF-only or EPUB-only per title).",
            "Mastering LLMs local EPUB ~14.7 KB — verify/re-export before any re-upload.",
            (
                "Copilot ZIP ready locally; confirm Gumroad product file is latest "
                "offline-v2 (or replace via Gumroad dashboard/API)."
            ),
            "Promo creative for 9D FB/IG/TikTok not generated in this pass — inventory only.",
        ],
        "wiring_status": {
            "config_py_complete": True,
            "tech_books_html_all_asins_present": True,
            "new_live_urls_found_this_pass": False,
            "generator_run_needed": False,
            "commit_needed": False,
            "notes": (
                "All 14 Kindle ASINs + both Gumroad companions (rgnko, pktikn) already "
                "wired in config.py and present on docs/tech-books.html. No invent-links; "
                "no generator run."
            ),
        },
        "promo_next_steps": [
            "Use 9D Facebook/IG/TikTok only — CTA https://picubiancamaria.com/tech-books.html",
            "Rotate cover posts: AI Engineer Series (B01–B07) then Engineering Series",
            "Highlight Offline Book Copilot (pktikn) + demo YouTube HAWool_dJRg on tech page",
            "Prompt Companion (rgnko) as reader bonus / free unlock CTA",
            "Never mix Harbor Soft Hour romance assets or ARC CTAs into AI promo",
            (
                "Optional: refresh Copilot Gumroad file with FIXED/offline-v2 ZIP if "
                "storefront file is older"
            ),
        ],
    }

    OUT.write_text(json.dumps(inventory, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {OUT}")
    print(
        "books={kindle} companions={g} covers_ok={ok} missing_asin={m}".format(
            kindle=inventory["counts"]["kindle_books"],
            g=inventory["counts"]["gumroad_companions"],
            ok=all(b["folder_cover_exists"] and b["site_cover_exists"] for b in books),
            m=inventory["counts"]["books_missing_asin"],
        )
    )


if __name__ == "__main__":
    main()
