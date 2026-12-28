# TikTok App Review — OBS demo (RO)

**Scop:** video pentru App Review: **Login Kit real** + **Content Posting API real**.  
**Site live:** https://picubiancamaria.com/tiktok.html  
**Callback live:** https://picubiancamaria.com/tiktok-callback.html  
**Brand law:** `ops/TIKTOK_BRAND_SPLIT.md`  
**Nu filma / nu arăta:** Client Secret, tokens, `META_TOKENS_NOTEPAD.txt`.  
**Nu submit App Review** din sesiunea de docs — user-ul trimite după filmare.

## De ce a picat review-ul anterior

TikTok a respins clipul pentru că rula pe stub local
`http://127.0.0.1:8765` cu eticheta `LOCAL REVIEW STUB — NOT LIVE OAUTH`.
Review-ul cere:

- site-ul live din formular (`picubiancamaria.com`)
- OAuth TikTok real (Sandbox e acceptat)
- Content Posting API real
- fără mock / localhost

**Lege:** nu mai filma `ops/tiktok_demo/index.html` și nu mai deschide `127.0.0.1` în clipul de review.

**Lege App Review (2026-12-27):** Privacy și Terms de pe site-ul live nu trebuie să descrie PicuContentStudio ca uz personal / privat / „not a public multi-user product”. TikTok respinge aplicațiile pentru private or personal use.

**Lege App Review (2026-12-28):** aceeași iconiță trimisă la review trebuie să fie vizibilă pe site (header + homepage), ca favicon în tab, și în header sau în top pe **Privacy** și **Terms**. Vezi `.cursor/rules/tiktok-app-review-icon.mdc`.

## Portal (înainte de filmare)

1. App **PicuContentStudio** → **Sandbox**.
2. Login Kit → Redirect URI exact:
   `https://picubiancamaria.com/tiktok-callback.html`
3. Target user = contul TikTok de brand care va autoriza.
4. Products: Login Kit + Content Posting API.
5. Scopes pe app trebuie să coincidă cu ce cere pagina live:
   `user.info.basic`, `video.upload`
   (adaugă `video.publish` doar dacă Direct Post e pornit și apare în video).
6. Confirmă că paginile live răspund:
   - https://picubiancamaria.com/tiktok.html
   - https://picubiancamaria.com/privacy.html
   - https://picubiancamaria.com/terms.html

## Shot list

| # | Ce se filmează | Ce trebuie să se vadă |
|---|----------------|------------------------|
| 1 | https://picubiancamaria.com/ | Domeniul live + footer Privacy / Terms |
| 2 | https://picubiancamaria.com/tiktok.html | Connect pe domeniul live, brand Harbor |
| 3 | Click **Connect TikTok account** | Redirect real `tiktok.com/v2/auth/authorize` |
| 4 | Login + consent TikTok | Ecranul real TikTok, nu mock |
| 5 | https://picubiancamaria.com/tiktok-callback.html | Întoarcere pe domeniul live, „TikTok account authorized” |
| 6 | Terminal studio | `ops/tiktok_api/oauth_and_post.py --brand harbor --wait-paste --post` |
| 7 | Rezultat API | `publish_id` + status upload; fără token pe ecran |
| 8 | TikTok app | Inbox/draft sau post privat pe contul autorizat |

Mute OK. Fără secrete. Fișier ≤ 50 MB.

## Comenzi operator

```bat
cd /d "D:\Romane romance\harbor-light-website"
python ops\tiktok_api\oauth_and_post.py --print-connect
python ops\tiktok_api\oauth_and_post.py --brand harbor --wait-paste --post --mode inbox
```

Sandbox: Content Posting nu publică video public. Inbox/draft sau `SELF_ONLY` e suficient pentru review.

## După PASS

Abia atunci Production + tokeni de brand. Până atunci rămânem pe Sandbox.
