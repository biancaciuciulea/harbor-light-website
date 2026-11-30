# TikTok — Verify URL properties

Official docs:

- [Register Your App → Verify URL ownership](https://developers.tiktok.com/doc/getting-started-create-an-app)
- [Media Transfer Guide → Ownership verification](https://developers.tiktok.com/docs/en/content-posting-api-media-transfer-guide)

## Why the form rejects Terms / Privacy

For apps created after **2024-09-09**, TikTok requires ownership verification of:

- Terms of Service URL
- Privacy Policy URL
- Web / Desktop URL

Error: **"This URL is not verified. Verify URL properties"** means the URLs are fine as pages, but the **domain (or URL prefix) is not yet claimed** on the app’s URL properties.

Terms and Privacy must be **distinct URLs** (same pattern as Pinterest):

| Field   | URL |
|---------|-----|
| Terms   | `https://picubiancamaria.com/terms.html` |
| Privacy | `https://picubiancamaria.com/privacy.html` |

## Important: not a meta tag

Unlike Pinterest (`<meta name="p:domain_verify" …>`), **TikTok does not verify via a site `<head>` meta tag**.

Two methods only:

| Method | Proof | Best for |
|--------|--------|----------|
| **Domain** | DNS **TXT** record with TikTok’s signature | Prefer this — verifies all paths under `picubiancamaria.com` (covers Terms + Privacy + homepage) |
| **URL prefix** | Download TikTok’s **signature file**, upload under that HTTPS prefix | Hosts where you can only upload files, not edit DNS |

## Step-by-step (recommended: Domain)

1. Open [TikTok for Developers](https://developers.tiktok.com/) → **Manage apps** → your app.
2. Switch to **Production mode** (Sandbox only needs this for Content Posting API).
3. Click **URL properties** (top of the app page).
4. Click **Verify properties**.
5. Choose **Domain**.
6. Enter: `picubiancamaria.com` (and subdomain only if TikTok asks for one).
7. Click **Verify** — TikTok shows a **signature** string.
8. In your DNS host (wherever the domain’s DNS lives), add a **TXT** record:
   - Host / name: usually `@` or `picubiancamaria.com` (follow your DNS UI)
   - Value: paste the **exact** signature TikTok gave you
9. Wait for DNS to propagate (often minutes; can be up to ~48h).
10. Back in TikTok, confirm / finish verification until the property shows **verified**.
11. In the app form, set:
    - Terms of Service URL → `https://picubiancamaria.com/terms.html`
    - Privacy Policy URL → `https://picubiancamaria.com/privacy.html`
12. Save. Both should pass once the domain property is verified.

## Alternate: URL prefix (file upload)

1. Same **URL properties** → **Verify properties**.
2. Choose **URL prefix**.
3. Enter a prefix such as `https://picubiancamaria.com/` (must end with `/` per TikTok’s definition: `https://` + host + path + `/`).
4. Download the provided **signature file** (`file_name` + `.txt`).
5. Put that file in **both**:
   - `static_root/tiktokXXXX.txt` (source of truth — `generator.py` copies this into `docs/` after every wipe)
   - `docs/tiktokXXXX.txt` (live Pages root path)
   so it is served at `https://picubiancamaria.com/tiktokXXXX.txt`.
6. Commit + push so GitHub Pages deploys it (CI runs `generator.py`, which would drop a docs-only file).
7. Click verify again in TikTok.

Do **not** commit secrets from `META_TOKENS_NOTEPAD`. The TikTok signature file is a public ownership proof only.

## If TikTok ever shows a meta / head snippet

Current official docs do **not** use a meta tag for URL properties. If the console UI ever shows an HTML meta instruction anyway:

1. Paste the exact tag here (or into a chat with the agent).
2. Wire it into `templates/_analytics.html` (or a shared head include) the same way Pinterest’s `p:domain_verify` is wired.
3. Run `python generator.py` and push.

Until then, use **DNS TXT (domain)** or **signature file (prefix)** only.

## Wire checklist for this site

- [x] Distinct Terms page: `terms.html`
- [x] Distinct Privacy page: `privacy.html` (already live)
- [ ] Domain or prefix verified in TikTok Production → URL properties
- [ ] App form Terms + Privacy fields point at the two URLs above
