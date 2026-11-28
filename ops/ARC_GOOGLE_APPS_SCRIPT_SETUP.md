# ARC — Google Apps Script (GRATUIT): Sheet + email automat

Cod gata de lipit (nimic de completat): [`ops/arc_google_apps_script.js`](arc_google_apps_script.js)  
Sheet ID deja în script: `1eA69Bg56IS4YS22htq4AlEUfVQgiv8IWXmW6HvrPfuw`  
Owner: `ing.biancaciuciulea@yahoo.com` (sau emailul Google activ)

---

## Lipire + Deploy (4 pași — nu schimba nimic)

1. Deschide Sheet-ul → **Extensions → Apps Script**
2. **Șterge tot** în `Cod.gs` → **lipește tot** fișierul `ops/arc_google_apps_script.js` → **nu schimba nimic** → **Save** (Ctrl+S / 💾)
3. **Deploy → New deployment** → tip **Web app**
   - **Execute as:** Eu (Me)
   - **Who has access:** Oricine (Anyone)
4. **Deploy** → autorizează → **copiază URL-ul `/exec`** și trimite-l (îl legăm pe site după)

Gata. Nu umple Script properties. Nu edita ID-ul. Nu edita emailul.

### Redeploy după update-uri

Orice schimbare la `ops/arc_google_apps_script.js` cere **redeploy**:
1. Paste din nou în `Cod.gs` → Save  
2. **Deploy → Manage deployments → ✏️ Edit → New version → Deploy**

Fără New version, site-ul rămâne pe scriptul vechi.

---

## Ce face după deploy

| Funcție | Status |
|---------|--------|
| Rând automat în Google Sheet | ✅ |
| Email cititor Day 0 EN/DE/FR/ES/IT (EPUB + Kindle 3-step + review + Goodreads dacă există + Gumroad dacă există + timeline + reply support) | ✅ |
| Follow-up Day 6 + Day 14 (`processFollowups`) | ✅ (necesită trigger) |
| Email notify owner | ✅ |
| Thank-you pe pagină (site) | ✅ deja live |

### Coloane Sheet (inclusiv noi)

`timestamp, email, first_name, lang, book_id, book_title, asin, review_url, goodreads_url, audiobook_gumroad_url, epub_url, sendtokindle_url, delivery_format, arc_commitment, utm_*, form_type, subject, sent_d0, sent_d6, sent_d14`

---

## Trigger follow-up (Day 6 + Day 14) — o singură dată

În Apps Script → **Triggers** (ceasul din stânga) → **Add Trigger**:

| Câmp | Valoare |
|------|---------|
| Function | `processFollowups` (nu `processFollowups_` — underscore = privat, nu apare în dropdown) |
| Deployment | Head |
| Event source | Time-driven |
| Type of time based trigger | Day timer |
| Time of day | orice oră (ex. 9am–10am) |

Salvează → autorizează dacă cere. Rulează o dată pe zi; marchează `sent_d6` / `sent_d14` ca să nu retrimită.

Test manual: rulează `processFollowups` din editor (selectează funcția → Run).

---

## După ce ai URL-ul `/exec`

Trimite URL-ul. Abia atunci se pune în `config.py` → `ARC_FORM_ENDPOINT` + `python generator.py` + push.  
**Nu legăm site-ul până nu ai `/exec`.**

Opțional dual Formspree: `ARC_FORM_DUAL_FORMSPREE = True`.

---

## Test rapid (după legare pe site)

1. https://picubiancamaria.com/arc/book1-en.html  
2. Trimite cu un email pe care îl controlezi  
3. Verifică: panel thank-you + email cititor Day 0 + email owner + rând în Sheet  

---

## Limite gratuite Google

MailApp ~100 emailuri/zi (cont consumer). Suficient pentru ARC indie.

## Nu cumpăra Formspree Gold pentru asta

Autoresponse pe Free rămâne blocat. GAS acoperă email-ul cititorului + Sheet fără cost.
