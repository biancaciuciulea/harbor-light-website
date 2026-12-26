# TikTok brand split — Harbor Soft Hour ↔ 9D

**Same law as Meta/IG** (`ops/META_IG_AUTO_REPLY.md`). Canonical channel map (incl. **Pinterest = Harbor only**): `ops/BRAND_CHANNEL_SPLIT.md`. Secrets stay in `ops/META_TOKENS_NOTEPAD.txt` (gitignored). Never commit tokens. Never paste Client Key/Secret or access tokens in chat.

Do **not** recall/submit TikTok App Review from this doc — ops only.

**Pinterest is not a TikTok twin.** Pinterest stays Harbor Soft Hour / ARC romance only — never 9D music, never AI/tech (see `ops/BRAND_CHANNEL_SPLIT.md` + `ops/pinterest_arc/`).

---

## Brand map (do not mix)

| Brand | TikTok creator account | Content on that account / auto posts | Public CTA in captions + bio | Site pages |
|-------|------------------------|--------------------------------------|------------------------------|------------|
| **Harbor Soft Hour** | Harbor TikTok only | Harbor Soft Hour / romance **only** | `https://picubiancamaria.com/arc.html` | ARC hub (+ romance catalog as needed) |
| **9D House / Picu Bianca** | 9D TikTok only | **9D music AND AI/tech books** (same mix as Meta 9D) | Music + AI: `music.html` · `tech-books.html` | Music catalog + tech books |

### Isolation rules

- **Harbor TikTok** — Soft Hour / romance only; bio + every caption CTA → ARC (`/arc.html`), not generic homepage as the brand CTA.
- **9D TikTok** — music 9D + AI/tech only; bio + captions → `music.html` and/or `tech-books.html`. Never Harbor romance / Soft Hour / ARC.
- Never cross-post: one post = one brand account. Never mixed hashtags/captions that sell romance on 9D or music/AI on Harbor.
- Official site CTAs only in auto copy — no stacked Gumroad/Amazon URLs (same as Meta bot).

### CTA URLs (canonical — aligned with Meta/IG)

| Use | URL |
|-----|-----|
| Harbor TikTok bio / Harbor captions | `https://picubiancamaria.com/arc.html` |
| 9D music | `https://picubiancamaria.com/music.html` |
| 9D AI/tech | `https://picubiancamaria.com/tech-books.html` |

---

## Recommended account + app setup

### Prefer: **two TikTok accounts**, one studio developer app

1. Create / keep **two** TikTok creator accounts with clear brand display names (Harbor Soft Hour vs 9D / Picu Bianca music+AI).
2. Keep **one** TikTok for Developers app as the studio shell (current: **PicuContentStudio** — Login Kit + Content Posting API).
3. Authorize **each** creator account separately via Login Kit; store open_id / tokens in notepad under Harbor vs 9D slots.
4. When posting, the studio app publishes **only** to the account connected for that brand job (`--brand harbor` or `--brand nine_d`).

Why this pattern:

- Matches Meta: one app (PicuAuthorStudio) → two Pages / two IGs
- Brand isolation lives in **accounts + content + CTAs**, not necessarily in separate Client Keys
- Simpler App Review / URL verify / scopes

### Alternative: two developer apps

Use separate Client Key/Secret per brand only if you want hard credential isolation. Not required for the brand law. If used, fill the optional `TIKTOK_*_HARBOR` / `TIKTOK_*_9D` slots in the notepad.

### What PicuContentStudio is

The developer app is an **automation / OAuth shell**. It is **not** a mixed public brand feed. Public audiences follow the **Harbor** TikTok or the **9D** TikTok — never a single “everything” studio account for organic content.

---

## Bio + caption checklist

### Harbor TikTok

- [ ] Display name / branding reads Soft Hour / romance (not 9D music)
- [ ] Link in bio → `https://picubiancamaria.com/arc.html`
- [ ] Captions CTA → ARC (romance site as needed); never music.html / tech-books.html
- [ ] Auto content / teasers: Harbor Soft Hour only

### 9D TikTok

- [ ] Display name / branding reads 9D music + AI/tech (not Soft Hour)
- [ ] Link(s) in bio → `music.html` + `tech-books.html` (dual link / Linktree / lead music + AI in bio text)
- [ ] Captions CTA → music and/or tech books; never arc.html / Soft Hour romance
- [ ] Auto content: DistroKid / 9D clips **and** AI Kindle teasers — both OK on this account only

---

## Ops file map

| Path | Role |
|------|------|
| `ops/BRAND_CHANNEL_SPLIT.md` | Canonical Meta/IG/TikTok/**Pinterest** brand map |
| `ops/TIKTOK_BRAND_SPLIT.md` | This law (TikTok ↔ Meta/IG parity) |
| `ops/META_IG_AUTO_REPLY.md` | Meta/IG brand map + ARC vs music/tech CTAs |
| `ops/pinterest_arc/` | Pinterest = Harbor Soft Hour ARC only (no 9D / no AI) |
| `ops/META_TOKENS_NOTEPAD.txt` | TikTok Client Key/Secret + per-brand open_id/token slots |
| `ops/TIKTOK_OBS_DEMO.md` | App Review OBS demo on the live site (real Login Kit); respects brand split |
| `templates/tiktok.html` | Live Connect page → `https://picubiancamaria.com/tiktok.html` |
| `templates/tiktok_callback.html` | Live OAuth callback → `https://picubiancamaria.com/tiktok-callback.html` |
| `ops/tiktok_api/oauth_and_post.py` | Token exchange + Content Posting on the operator machine |
| `ops/tiktok_demo/index.html` | Local stub only — **never** use in App Review video |
| `ops/TIKTOK_URL_VERIFY.md` | Domain ownership verify for Developers portal |

---

## EN short

1. Two TikTok accounts: Harbor (romance) and 9D (music + AI).
2. One studio app (PicuContentStudio) may authorize both; post per connected brand only.
3. Harbor CTA = ARC. 9D CTAs = music + tech-books. Never mix.
4. Same isolation as Facebook Pages + Instagram Pros in `META_IG_AUTO_REPLY.md`.
5. Pinterest = Harbor Soft Hour only — no 9D / no AI (`BRAND_CHANNEL_SPLIT.md`).
