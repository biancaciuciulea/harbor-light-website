#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Patch Harbor ARC EPUBs: copyright/front + end-of-book Amazon review + ARC hub.

Only two places. Never mid-book. Skips RO. Patches KDP package EPUBs in place;
`python generator.py` then copies them into docs/arc-files/.
"""

from __future__ import annotations

import io
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import config  # noqa: E402

KDP_ROOT = Path(r"D:\Romane romance\output\kdp_packages")

REVIEW_HOST = {
    "en": "www.amazon.com",
    "de": "www.amazon.de",
    "fr": "www.amazon.fr",
    "es": "www.amazon.es",
    "it": "www.amazon.it",
}

ABOUT_TITLES = {
    "en": "About the author",
    "de": "Über die Autorin",
    "fr": "À propos de l'auteure",
    "es": "Sobre la autora",
    "it": "Sull'autrice",
}

COPY_HEADING = {
    "en": "Copyright",
    "de": "Impressum",
    "fr": "Copyright",
    "es": "Copyright",
    "it": "Copyright",
}

COPY_BODY = {
    "en": (
        "© Picu Bianca-Maria. All rights reserved. Harbor Light — adult dark mafia romance. 18+."
    ),
    "de": (
        "© Picu Bianca-Maria. Alle Rechte vorbehalten. Harbor Light — Dark-Mafia-Romance für Erwachsene. 18+."
    ),
    "fr": (
        "© Picu Bianca-Maria. Tous droits réservés. Harbor Light — dark mafia romance adulte. 18+."
    ),
    "es": (
        "© Picu Bianca-Maria. Todos los derechos reservados. Harbor Light — dark mafia romance para adultos. 18+."
    ),
    "it": (
        "© Picu Bianca-Maria. Tutti i diritti riservati. Harbor Light — dark mafia romance per adulti. 18+."
    ),
}

REVIEW_LABEL = {
    "en": "Leave an honest Amazon review (after you finish)",
    "de": "Ehrliche Amazon-Rezension hinterlassen (nach dem Lesen)",
    "fr": "Laisser un avis Amazon honnête (après lecture)",
    "es": "Dejar una reseña honesta en Amazon (al terminar)",
    "it": "Lascia una recensione onesta su Amazon (quando finisci)",
}

HUB_LABEL = {
    "en": "Join the Harbor Light ARC Team",
    "de": "Harbor-Light-ARC-Team beitreten",
    "fr": "Rejoindre l’équipe ARC Harbor Light",
    "es": "Únete al equipo ARC de Harbor Light",
    "it": "Unisciti al team ARC Harbor Light",
}

MARKER = "<!-- harbor-arc-cta -->"


def hub_url(lang: str) -> str:
    path = config.arc_hub_path(lang)
    return f"https://picubiancamaria.com/{path}"


def review_url(asin: str, lang: str) -> str:
    host = REVIEW_HOST.get(lang, "www.amazon.com")
    return f"https://{host}/review/create-review/?asin={asin}"


def xhtml_escape(s: str) -> str:
    return (
        s.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def front_xhtml(lang: str, title: str, asin: str) -> str:
    review = review_url(asin, lang) if asin else ""
    hub = hub_url(lang)
    bits = [
        f"<h1>{xhtml_escape(COPY_HEADING[lang])}</h1>",
        f'<p class="first">{xhtml_escape(COPY_BODY[lang])}</p>',
        f"<p>{xhtml_escape(title)}</p>",
    ]
    if review:
        bits.append(
            f"<p>{xhtml_escape(REVIEW_LABEL[lang])}: "
            f'<a href="{xhtml_escape(review)}">{xhtml_escape(review)}</a></p>'
        )
    bits.append(
        f"<p>{xhtml_escape(HUB_LABEL[lang])}: "
        f'<a href="{xhtml_escape(hub)}">{xhtml_escape(hub)}</a></p>'
    )
    bits.append(f"<p>{MARKER}</p>")
    body = "\n    ".join(bits)
    return f"""<?xml version='1.0' encoding='utf-8'?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" lang="{lang}" xml:lang="{lang}">
  <head>
    <title>{xhtml_escape(COPY_HEADING[lang])}</title>
    <link href="style/nav.css" rel="stylesheet" type="text/css"/>
  </head>
  <body>
    {body}
  </body>
</html>
"""


def end_block(lang: str, asin: str) -> str:
    review = review_url(asin, lang) if asin else ""
    hub = hub_url(lang)
    parts = [f"<p>{MARKER}</p>"]
    if review:
        parts.append(
            f"<p>{xhtml_escape(REVIEW_LABEL[lang])}: "
            f'<a href="{xhtml_escape(review)}">{xhtml_escape(review)}</a></p>'
        )
    parts.append(
        f"<p>{xhtml_escape(HUB_LABEL[lang])}: "
        f'<a href="{xhtml_escape(hub)}">{xhtml_escape(hub)}</a></p>'
    )
    return "\n    ".join(parts)


def patch_about(html: str, lang: str, asin: str) -> str:
    if MARKER in html and "create-review" in html:
        # Refresh links in place
        html = re.sub(
            rf"{re.escape(MARKER)}.*?</body>",
            end_block(lang, asin) + "\n  </body>",
            html,
            count=1,
            flags=re.S,
        )
        return html
    if "</body>" not in html:
        return html
    return html.replace("</body>", "    " + end_block(lang, asin) + "\n  </body>", 1)


def find_about_member(names: list[str], zf: zipfile.ZipFile, lang: str) -> str | None:
    want = ABOUT_TITLES.get(lang, ABOUT_TITLES["en"]).lower()
    for name in names:
        if not name.endswith(".xhtml"):
            continue
        if "toc" in name.lower() or "nav" in name.lower():
            continue
        raw = zf.read(name).decode("utf-8", errors="ignore")
        if f"<title>{ABOUT_TITLES.get(lang, '')}</title>" in raw:
            return name
        if want in raw.lower() and "<h1" in raw.lower():
            return name
    # Fallback: last chap_*.xhtml
    chaps = sorted(n for n in names if re.search(r"chap_\d+\.xhtml$", n))
    return chaps[-1] if chaps else None


def patch_opf(opf: str) -> str:
    if "harbor_arc_front.xhtml" in opf:
        return opf
    # Add manifest item
    opf = opf.replace(
        "</manifest>",
        '    <item href="harbor_arc_front.xhtml" id="harbor_arc_front" media-type="application/xhtml+xml"/>\n  </manifest>',
        1,
    )
    # Insert in spine after first itemref (usually TOC) or at start
    m = re.search(r"(<spine[^>]*>\s*)(<itemref[^/]*/>)", opf)
    if m:
        opf = (
            opf[: m.end(1)]
            + m.group(2)
            + '\n    <itemref idref="harbor_arc_front"/>'
            + opf[m.end(2) :]
        )
    return opf


def patch_epub(path: Path, *, lang: str, title: str, asin: str) -> bool:
    buf = io.BytesIO(path.read_bytes())
    with zipfile.ZipFile(buf, "r") as zin:
        names = zin.namelist()
        about = find_about_member(names, zin, lang)
        if not about:
            print(f"  SKIP no about chapter: {path}")
            return False
        about_html = zin.read(about).decode("utf-8")
        about_html = patch_about(about_html, lang, asin)
        opf_name = next((n for n in names if n.endswith("content.opf")), None)
        if not opf_name:
            print(f"  SKIP no opf: {path}")
            return False
        opf = zin.read(opf_name).decode("utf-8")
        opf = patch_opf(opf)
        front = front_xhtml(lang, title, asin)
        front_name = str(Path(opf_name).parent / "harbor_arc_front.xhtml").replace("\\", "/")

        out = io.BytesIO()
        with zipfile.ZipFile(out, "w") as zout:
            # mimetype first, stored
            for info in zin.infolist():
                data = zin.read(info.filename)
                if info.filename == about:
                    data = about_html.encode("utf-8")
                elif info.filename == opf_name:
                    data = opf.encode("utf-8")
                elif info.filename == front_name:
                    continue
                if info.filename == "mimetype":
                    zi = zipfile.ZipInfo("mimetype")
                    zi.compress_type = zipfile.ZIP_STORED
                    zout.writestr(zi, data)
                else:
                    zout.writestr(info, data)
            zout.writestr(front_name, front.encode("utf-8"))

    path.write_bytes(out.getvalue())
    print(f"  OK {path.name} (+front, +end CTAs)")
    return True


def main() -> int:
    if not KDP_ROOT.is_dir():
        print(f"KDP root missing: {KDP_ROOT}")
        return 1
    n = 0
    for ed in config.HARBOR_ARC:
        lang = str(ed.get("lang") or "").lower()[:2]
        if lang == "ro":
            continue
        src = Path(str(ed.get("epub_src") or ""))
        if not src.is_file():
            print(f"SKIP missing {src}")
            continue
        ok = patch_epub(
            src,
            lang=lang,
            title=str(ed.get("title") or ""),
            asin=str(ed.get("asin") or ""),
        )
        if ok:
            n += 1
    print(f"Patched {n} EPUB(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
