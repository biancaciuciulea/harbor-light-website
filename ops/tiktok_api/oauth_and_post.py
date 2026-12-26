#!/usr/bin/env python3
"""PicuContentStudio TikTok Login Kit + Content Posting (operator machine).

Live site starts OAuth:
  https://picubiancamaria.com/tiktok.html
TikTok returns to:
  https://picubiancamaria.com/tiktok-callback.html

This script exchanges the code (client secret stays local), stores tokens in
ops/META_TOKENS_NOTEPAD.txt, then uploads one brand teaser.

Never print client secret or tokens. Never commit the notepad.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
NOTEPAD = ROOT / "ops" / "META_TOKENS_NOTEPAD.txt"
REDIRECT_URI = "https://picubiancamaria.com/tiktok-callback.html"
TOKEN_URL = "https://open.tiktokapis.com/v2/oauth/token/"
USERINFO_URL = "https://open.tiktokapis.com/v2/user/info/?fields=open_id,display_name,username"
INBOX_INIT = "https://open.tiktokapis.com/v2/post/publish/inbox/video/init/"
DIRECT_INIT = "https://open.tiktokapis.com/v2/post/publish/video/init/"
CREATOR_INFO = "https://open.tiktokapis.com/v2/post/publish/creator_info/query/"
STATUS_URL = "https://open.tiktokapis.com/v2/post/publish/status/fetch/"
DEFAULT_VIDEO = (
    ROOT
    / "ops"
    / "social_scheduler"
    / "ready_for_tiktok"
    / "2026-12-13_20-16_harbor_light_en_hl_en_vol1_bound-by-blood_01"
    / "hl_en_vol1_bound-by-blood_01.mp4"
)
BRAND_KEYS = {
    "harbor": {
        "open_id": "TIKTOK_OPEN_ID_HARBOR",
        "username": "TIKTOK_USERNAME_HARBOR",
        "access": "TIKTOK_ACCESS_TOKEN_HARBOR",
        "refresh": "TIKTOK_REFRESH_TOKEN_HARBOR",
    },
    "nine_d": {
        "open_id": "TIKTOK_OPEN_ID_9D",
        "username": "TIKTOK_USERNAME_9D",
        "access": "TIKTOK_ACCESS_TOKEN_9D",
        "refresh": "TIKTOK_REFRESH_TOKEN_9D",
    },
}


def _notepad_map(path: Path = NOTEPAD) -> dict[str, str]:
    data: dict[str, str] = {}
    if not path.is_file():
        raise SystemExit(f"missing notepad {path}")
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.lower().startswith("client key:"):
            data["TIKTOK_CLIENT_KEY"] = line.split(":", 1)[1].strip()
            continue
        if line.lower().startswith("client secret:"):
            data["TIKTOK_CLIENT_SECRET"] = line.split(":", 1)[1].strip()
            continue
        if "=" in line:
            key, _, val = line.partition("=")
            data[key.strip()] = val.strip()
    env_key = (os.environ.get("TIKTOK_CLIENT_KEY") or "").strip()
    env_secret = (os.environ.get("TIKTOK_CLIENT_SECRET") or "").strip()
    if env_key:
        data["TIKTOK_CLIENT_KEY"] = env_key
    if env_secret:
        data["TIKTOK_CLIENT_SECRET"] = env_secret
    return data


def _upsert_notepad(updates: dict[str, str], path: Path = NOTEPAD) -> None:
    lines = path.read_text(encoding="utf-8").splitlines()
    seen: set[str] = set()
    out: list[str] = []
    for line in lines:
        stripped = line.strip()
        if "=" in stripped and not stripped.startswith("#"):
            key = stripped.split("=", 1)[0].strip()
            if key in updates:
                out.append(f"{key}={updates[key]}")
                seen.add(key)
                continue
        out.append(line)
    for key, val in updates.items():
        if key not in seen:
            out.append(f"{key}={val}")
    path.write_text("\n".join(out).rstrip() + "\n", encoding="utf-8")


def _http_json(
    url: str,
    *,
    method: str = "GET",
    headers: dict[str, str] | None = None,
    body: bytes | None = None,
) -> dict:
    req = urllib.request.Request(url, data=body, headers=headers or {}, method=method)
    try:
        with urllib.request.urlopen(req, timeout=90) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", errors="replace")
        raise SystemExit(f"HTTP {exc.code} {url}: {raw[:800]}") from exc
    try:
        parsed = json.loads(raw) if raw else {}
    except json.JSONDecodeError as exc:
        raise SystemExit(f"non-JSON from {url}: {raw[:400]}") from exc
    if not isinstance(parsed, dict):
        raise SystemExit(f"unexpected payload from {url}")
    return parsed


def authorize_url(client_key: str, scopes: str, state: str) -> str:
    query = urllib.parse.urlencode(
        {
            "client_key": client_key,
            "response_type": "code",
            "scope": scopes,
            "redirect_uri": REDIRECT_URI,
            "state": state,
            "disable_auto_auth": "1",
        }
    )
    return f"https://www.tiktok.com/v2/auth/authorize/?{query}"


def exchange_code(code: str, creds: dict[str, str]) -> dict:
    payload = urllib.parse.urlencode(
        {
            "client_key": creds["TIKTOK_CLIENT_KEY"],
            "client_secret": creds["TIKTOK_CLIENT_SECRET"],
            "code": code,
            "grant_type": "authorization_code",
            "redirect_uri": REDIRECT_URI,
        }
    ).encode()
    data = _http_json(
        TOKEN_URL,
        method="POST",
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        body=payload,
    )
    token = data.get("access_token") or (data.get("data") or {}).get("access_token")
    if not token:
        raise SystemExit(f"token exchange failed: {json.dumps({k: data.get(k) for k in data if 'token' not in k.lower()})[:500]}")
    return data.get("data") if isinstance(data.get("data"), dict) and data["data"].get("access_token") else data


def user_info(access_token: str) -> dict:
    data = _http_json(
        USERINFO_URL,
        headers={"Authorization": f"Bearer {access_token}"},
    )
    err = (data.get("error") or {}) if isinstance(data.get("error"), dict) else {}
    if err.get("code") not in (None, "", "ok"):
        raise SystemExit(f"user info failed: {err}")
    user = ((data.get("data") or {}).get("user") or {})
    return user if isinstance(user, dict) else {}


def _put_file(upload_url: str, video: Path) -> None:
    blob = video.read_bytes()
    size = len(blob)
    req = urllib.request.Request(
        upload_url,
        data=blob,
        method="PUT",
        headers={
            "Content-Type": "video/mp4",
            "Content-Length": str(size),
            "Content-Range": f"bytes 0-{size - 1}/{size}",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=180) as resp:
            resp.read()
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", errors="replace")
        raise SystemExit(f"upload PUT HTTP {exc.code}: {raw[:500]}") from exc


def post_video(access_token: str, video: Path, *, mode: str, title: str) -> dict:
    size = video.stat().st_size
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json; charset=UTF-8",
    }
    if mode == "direct":
        creator = _http_json(CREATOR_INFO, method="POST", headers=headers, body=b"{}")
        print("creator_info", json.dumps(creator.get("data") or creator, ensure_ascii=False)[:800])
        body = {
            "post_info": {
                "title": title[:150],
                "privacy_level": "SELF_ONLY",
                "disable_duet": False,
                "disable_comment": False,
                "disable_stitch": False,
            },
            "source_info": {
                "source": "FILE_UPLOAD",
                "video_size": size,
                "chunk_size": size,
                "total_chunk_count": 1,
            },
        }
        init_url = DIRECT_INIT
    else:
        body = {
            "source_info": {
                "source": "FILE_UPLOAD",
                "video_size": size,
                "chunk_size": size,
                "total_chunk_count": 1,
            }
        }
        init_url = INBOX_INIT
    init = _http_json(
        init_url,
        method="POST",
        headers=headers,
        body=json.dumps(body).encode(),
    )
    err = init.get("error") or {}
    if isinstance(err, dict) and err.get("code") not in (None, "", "ok"):
        raise SystemExit(f"init failed: {err}")
    data = init.get("data") or {}
    publish_id = str(data.get("publish_id") or "")
    upload_url = str(data.get("upload_url") or "")
    if not publish_id or not upload_url:
        raise SystemExit(f"init missing publish_id/upload_url: {json.dumps(init)[:500]}")
    _put_file(upload_url, video)
    status = _http_json(
        STATUS_URL,
        method="POST",
        headers=headers,
        body=json.dumps({"publish_id": publish_id}).encode(),
    )
    return {"publish_id": publish_id, "status": status}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--brand", choices=sorted(BRAND_KEYS), default="harbor")
    ap.add_argument("--scopes", default="user.info.basic,video.upload")
    ap.add_argument("--print-connect", action="store_true", help="Print live Connect URL")
    ap.add_argument("--code", default="", help="Authorization code from live callback")
    ap.add_argument("--wait-paste", action="store_true", help="Read code from stdin")
    ap.add_argument("--post", action="store_true", help="Upload teaser after token exchange")
    ap.add_argument("--mode", choices=("inbox", "direct"), default="inbox")
    ap.add_argument("--video", default=str(DEFAULT_VIDEO))
    ap.add_argument("--title", default="Harbor Light teaser — Link in Bio")
    args = ap.parse_args()

    creds = _notepad_map()
    if not creds.get("TIKTOK_CLIENT_KEY") or not creds.get("TIKTOK_CLIENT_SECRET"):
        raise SystemExit("Client Key/Secret missing from notepad or env")

    if args.print_connect:
        print("https://picubiancamaria.com/tiktok.html")
        print(authorize_url(creds["TIKTOK_CLIENT_KEY"], args.scopes, "manual-state"))
        return 0

    code = (args.code or "").strip()
    if args.wait_paste and not code:
        print("Paste authorization code from https://picubiancamaria.com/tiktok-callback.html")
        code = sys.stdin.readline().strip()
    if not code:
        raise SystemExit("need --code or --wait-paste (or --print-connect)")

    tokens = exchange_code(code, creds)
    access = str(tokens.get("access_token") or "")
    refresh = str(tokens.get("refresh_token") or "")
    open_id = str(tokens.get("open_id") or "")
    info = user_info(access)
    username = str(info.get("username") or info.get("display_name") or "")
    open_id = str(info.get("open_id") or open_id)
    keys = BRAND_KEYS[args.brand]
    _upsert_notepad(
        {
            keys["open_id"]: open_id,
            keys["username"]: username,
            keys["access"]: access,
            keys["refresh"]: refresh,
        }
    )
    print(f"authorized brand={args.brand} username={username or '?'} open_id_tail={open_id[-4:] if open_id else '?'}")
    print("tokens stored in local notepad (not printed)")

    if args.post:
        video = Path(args.video)
        if not video.is_file():
            raise SystemExit(f"missing video {video}")
        result = post_video(access, video, mode=args.mode, title=args.title)
        status = result["status"]
        print(f"publish_id={result['publish_id']}")
        print("status", json.dumps(status.get("data") or status, ensure_ascii=False)[:800])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
