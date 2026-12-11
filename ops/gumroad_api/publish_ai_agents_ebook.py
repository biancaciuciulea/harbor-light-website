#!/usr/bin/env python3
"""Create/publish AI Agents in Production as a Gumroad digital PDF (Amazon KDP archived).

Usage (from harbor-light-website/):
  python ops/gumroad_api/publish_ai_agents_ebook.py
  python ops/gumroad_api/publish_ai_agents_ebook.py --execute
"""

from __future__ import annotations

import argparse
import json
import sys
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from client import (  # noqa: E402
    api_ok,
    err_message,
    gumroad_get,
    gumroad_post,
    gumroad_put,
    gumroad_put_json,
    load_file_state,
    mask,
    permalink_from_url,
    require_token,
    save_file_state,
)
from upload_product_files import (  # noqa: E402
    attach_files_to_product,
    create_draft_product,
    find_product_by_permalink,
    upload_one_file,
)

ROOT = Path(__file__).resolve().parents[2]
PDF = ROOT.parent / "coperti serii AI books" / "manuscripts" / "AI_Agents_in_Production_KDP.pdf"
ALT_PDF = ROOT / "ops" / "ai_book_promo" / "sample_books" / "AI_Agents_in_Production_KDP.pdf"
PERMALINK = "ai-agents-in-production"
PRICE_CENTS = 999  # $9.99 — former Kindle price
COVER_URL = "https://picubiancamaria.com/assets/tech/covers/ai-agents-in-production.jpg"
NAME = "AI Agents in Production: Building Reliable, Scalable, and Secure LLM Agents"
DESCRIPTION = """<h2>AI Agents in Production</h2>
<p>Friday. 4:52 PM. Your agent — the one that looked brilliant in staging — sends the wrong answer to a real customer, calls the wrong tool on live data, and leaves your team reconstructing what happened from incomplete logs. This is how production agent failures actually happen: not spectacular model breakdowns, but quiet engineering failures the system was never designed to survive.</p>
<h3>THIS BOOK IS FOR YOU IF:</h3>
<ul>
<li>You have a working agent and need to make it production-ready</li>
<li>You work with LangChain, LlamaIndex, AutoGen, CrewAI, or custom stacks</li>
<li>You need tool safety, monitoring, and security — not another getting-started tutorial</li>
<li>You are responsible for agent systems where failures have real business consequences</li>
</ul>
<h3>WHAT YOU GET</h3>
<ul>
<li>Production Readiness Ladder (Demo-Capable → Assisted → Guarded → Trusted → Scaled)</li>
<li>Tool safety contracts, bounded planning, state discipline</li>
<li>Observability, security hardening, evaluation / release checklists</li>
<li>17 chapters + 2 appendices · digital PDF download</li>
</ul>
<p>Official site: <a href="https://picubiancamaria.com/tech-books.html">picubiancamaria.com/tech-books</a></p>
"""


def _attach_rich_embed(token: str, product_id: str, file_id: str, filename: str) -> None:
    pages = [
        {
            "title": None,
            "description": {
                "type": "doc",
                "content": [
                    {
                        "type": "paragraph",
                        "content": [{"type": "text", "text": "Digital PDF download:"}],
                    },
                    {
                        "type": "fileEmbedGroup",
                        "attrs": {
                            "uid": str(uuid.uuid4()),
                            "name": "Book PDF",
                            "expandedByDefault": True,
                        },
                        "content": [
                            {
                                "type": "fileEmbed",
                                "attrs": {
                                    "id": file_id,
                                    "uid": str(uuid.uuid4()),
                                    "collapsed": False,
                                },
                            }
                        ],
                    },
                ],
            },
        }
    ]
    status, payload = gumroad_put_json(
        f"/products/{product_id}",
        token,
        {"rich_content": pages},
    )
    if not api_ok(status, payload):
        raise SystemExit(
            f"FAIL  rich_content embed HTTP {status}: {err_message(payload)} file={filename}"
        )
    print("OK    rich_content file embed")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--execute", action="store_true")
    ap.add_argument("--price-cents", type=int, default=PRICE_CENTS)
    args = ap.parse_args()

    pdf = PDF if PDF.is_file() else ALT_PDF
    if not pdf.is_file():
        raise SystemExit(f"FAIL  PDF missing: {PDF}")

    token = require_token()
    print("token", mask(token))
    print("pdf", pdf, f"({pdf.stat().st_size} bytes)")
    print("permalink", PERMALINK, "price_cents", args.price_cents)

    existing = find_product_by_permalink(token, PERMALINK)
    if existing:
        print("FOUND existing", existing.get("id"), existing.get("short_url"))
    else:
        print("NO existing product — will create draft")

    if not args.execute:
        print("DRY-RUN  re-run with --execute to create/upload/publish")
        return 0

    if existing:
        product = existing
    else:
        product = create_draft_product(
            token,
            name=NAME,
            price_cents=args.price_cents,
            permalink=PERMALINK,
            description=DESCRIPTION,
        )
        print("OK    created", product.get("id"), product.get("short_url"))

    product_id = str(product.get("id") or "")
    if not product_id:
        raise SystemExit("FAIL  no product id")

    # Metadata + publish
    form = [
        ("name", NAME),
        ("description", DESCRIPTION),
        ("price", str(args.price_cents)),
        ("draft", "false"),
        ("published", "true"),
        ("custom_permalink", PERMALINK),
    ]
    st, payload = gumroad_put(f"/products/{product_id}", token, form)
    if not api_ok(st, payload):
        raise SystemExit(f"FAIL  publish metadata HTTP {st}: {err_message(payload)}")
    print("OK    published metadata")

    # Cover (public HTTPS already on site)
    stc, cover_payload = gumroad_post(
        f"/products/{product_id}/covers",
        token,
        [("url", COVER_URL)],
    )
    if api_ok(stc, cover_payload):
        print("OK    cover attached")
    else:
        print("WARN  cover", stc, err_message(cover_payload))

    stt, thumb_payload = gumroad_post(
        f"/products/{product_id}/thumbnail",
        token,
        [("url", COVER_URL)],
    )
    if api_ok(stt, thumb_payload):
        print("OK    thumbnail attached")
    else:
        print("WARN  thumbnail", stt, err_message(thumb_payload))

    print("UPLOAD pdf…")
    uploaded = upload_one_file(token, pdf)
    print("OK    uploaded", uploaded["filename"], uploaded["file_url"][:60] + "…")

    # Clear any prior embeds then attach
    fresh_pages = [
        {
            "title": None,
            "description": {
                "type": "doc",
                "content": [
                    {
                        "type": "paragraph",
                        "content": [{"type": "text", "text": "Digital PDF download."}],
                    }
                ],
            },
        }
    ]
    gumroad_put_json(f"/products/{product_id}", token, {"rich_content": fresh_pages})

    stf, attach_payload = attach_files_to_product(token, product_id, [uploaded])
    if not api_ok(stf, attach_payload):
        raise SystemExit(f"FAIL  attach files HTTP {stf}: {err_message(attach_payload)}")
    print("OK    files attached")

    mappings = attach_payload.get("file_id_mappings") or {}
    if not isinstance(mappings, dict):
        mappings = {}
    # Refresh product for file ids
    st2, prod_payload = gumroad_get(f"/products/{product_id}", token)
    prod = prod_payload.get("product") if api_ok(st2, prod_payload) else {}
    files = prod.get("preview_files") or prod.get("files") or []
    file_id = ""
    if isinstance(files, list):
        for f in files:
            if isinstance(f, dict) and (
                str(f.get("name") or "").endswith(".pdf")
                or "Agents" in str(f.get("name") or "")
                or str(f.get("filetype") or "") == "pdf"
            ):
                file_id = str(f.get("id") or "")
                break
        if not file_id and files and isinstance(files[0], dict):
            file_id = str(files[0].get("id") or "")
    if not file_id:
        # mappings keyed by external_id / filename
        file_id = str(
            mappings.get(uploaded["filename"])
            or mappings.get("AI_Agents_in_Production_KDP.pdf")
            or next(iter(mappings.values()), "")
        )
    if file_id:
        _attach_rich_embed(token, product_id, file_id, uploaded["filename"])
    else:
        print("WARN  no file id for rich_content — buyer may still get file via product files[]")

    state = load_file_state(PERMALINK)
    state["files"] = {
        uploaded["filename"]: {
            "file_url": uploaded["file_url"],
            "size": uploaded["size"],
            "sha256": uploaded["sha256"],
            "id": file_id,
        }
    }
    state["product_id"] = product_id
    state["short_url"] = str(prod.get("short_url") or f"https://picubiancamaria.gumroad.com/l/{PERMALINK}")
    save_file_state(PERMALINK, state)

    st3, final = gumroad_get(f"/products/{product_id}", token)
    final_prod = final.get("product") if api_ok(st3, final) else {}
    url = str(final_prod.get("short_url") or state["short_url"])
    published = final_prod.get("published")
    print("DONE ", json.dumps({"url": url, "published": published, "id": product_id}, ensure_ascii=False))
    print("permalink_check", permalink_from_url(url))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
