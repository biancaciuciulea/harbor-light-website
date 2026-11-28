# ARC — Google Apps Script (GRATUIT): Sheet + email automat

Cod gata de lipit (nimic de completat): [`ops/arc_google_apps_script.js`](arc_google_apps_script.js) (= [`ARC_PASTE_ME.js`](ARC_PASTE_ME.js))  
Sheet ID deja în script: `14yESfAgMLbEdo2SMbBU_SAizGsKXrxXO1NW-Cxp8bFA`  
Sheet live: https://docs.google.com/spreadsheets/d/14yESfAgMLbEdo2SMbBU_SAizGsKXrxXO1NW-Cxp8bFA/edit  
Owner: `ing.biancaciuciulea@yahoo.com` (sau emailul Google activ)

**Tab:** scriptul folosește / creează automat foaia **`ARC Signups`**. Tab-ul implicit (`Foaie1` / `Sheet1`) poate rămâne — **nu e nevoie să-l redenumești**.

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

`timestamp, email, first_name, lang, book_id, book_title, asin, review_url, goodreads_url, audiobook_gumroad_url, epub_url, sendtokindle_url, delivery_format, arc_commitment, utm_*, form_type, subject, sent_d0, sent_d6, sent_d14, mail_note`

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
3. Verifică: panel thank-you + email cititor Day 0 + email owner + rând în Sheet (tab **`ARC Signups`**)  

---

## Limite gratuite Google + deliverability

`sendMail_()` încearcă **`GmailApp`** întâi, apoi **`MailApp`** dacă lipsește OAuth Gmail. From name: `Picu Bianca-Maria` (cititor) / `Harbor Light ARC` (owner). Reply-to: `OWNER_EMAIL`.

- Cont consumer: ~100 destinatari/zi — suficient pentru ARC indie.
- **Yahoo ca destinatar** e OK — mailul pleacă din contul Google **Execute as**. Contul Yahoo `OWNER_EMAIL` nu trebuie să aibă Gmail full; trebuie doar autorizarea pe contul Google care rulează scriptul.
- **Yahoo** poate filtra mail transactional (Inbox + Spam goale, dar `sent_d0=yes`). Verifică și **Sent** în Gmail-ul contului Execute-as.
- Coloane Sheet: `sent_d0` = `yes` / `false` / gol; `mail_note` = `via:GmailApp` / `via:MailApp` sau eroare (ambele eșuate) + „owner notify skipped”.

### Obligatoriu după paste / switch Gmail: autorizează OAuth

Workflow-ul e paste-in-editor (nu clasp). `ops/appsscript.json` e doar referință de scopes.

1. Apps Script Editor → selectează **`testSendEmail`** → **Run**
2. Când Google cere permisiuni: **Review permissions** → alege contul Google Execute-as
3. Ecran „Google hasn’t verified this app” → **Advanced** → **Go to … (unsafe)** → **Allow**
4. Trebuie să apară Gmail **și/sau** Mail (Send email) — fără asta Day 0 rămâne `sent_d0=false` și thank-you pe site e blocat (by design)
5. Execution log: `via:GmailApp` sau `via:MailApp` = OK
6. Dacă ai lipit codul nou (fallback): **Deploy → Manage deployments → Edit → New version** → Deploy
7. Reîncearcă formularul ARC pe site

## Nu cumpăra Formspree Gold pentru asta

Autoresponse pe Free rămâne blocat. GAS acoperă email-ul cititorului + Sheet fără cost.

---

## Troubleshooting: `Illegal spreadsheet id or key`

ID corect (copiază exact, nu reintroduce de mână — `I` / `l` / `1` / `L` se confundă ușor):

```
14yESfAgMLbEdo2SMbBU_SAizGsKXrxXO1NW-Cxp8bFA
```

- `MLb` = **L** majusculă (nu `l`, nu `I`)
- `SAiz` = **i** minusculă (nu `I`)
- `1NW` = cifra **1** (nu `l`)

Dacă ID-ul din Apps Script nu e identic → șterge `Cod.gs`, lipește din nou `ops/arc_google_apps_script.js` → Save → **Deploy → Manage deployments → Edit → New version**.

Dacă ID-ul din script e deja corect și tot eșuează: contul care rulează Web App (**Execute as: Me**) trebuie să poată deschide Sheet-ul. Loghează-te ca `ing.biancaciuciulea@yahoo.com` (sau contul Google care deține scriptul), deschide Sheet-ul, iar dacă e pe alt cont → **Share → Editor** pentru contul care execută Apps Script.

---

## Troubleshooting: „Fișierul solicitat nu există” / File not found

### Calea A — verifică Sheet-ul live

1. Loghează-te ca **`ing.biancaciuciulea@yahoo.com`** (același cont ca Apps Script).
2. Deschide **exact** (copiază, nu reintroduce):

```
https://docs.google.com/spreadsheets/d/14yESfAgMLbEdo2SMbBU_SAizGsKXrxXO1NW-Cxp8bFA/edit
```

3. Dacă tot „nu există”: în Drive → Search **`ARC`** / **`Harbor Light ARC`**.

### Calea B — Sheet lipsă: creează unul nou

Nu inventăm că vechiul Sheet există. Dacă Calea A eșuează:

1. Drive (contul `ing.biancaciuciulea@yahoo.com`) → **New → Google Sheets**.
2. Redenumește: **`Harbor Light ARC Signups`**.
3. Copiază ID-ul din URL: între `/d/` și `/edit`  
   Exemplu: `https://docs.google.com/spreadsheets/d/`**`ID_NOU_AICI`**`/edit`
4. Trimite ID-ul în chat → actualizăm `SPREADSHEET_ID` în repo (`ops/arc_google_apps_script.js`) **și** în `Cod.gs` (paste + Save + Redeploy New version).
5. **Headers:** scriptul le creează singur la primul write (`ensureHeaders_` → sheet tab **`ARC Signups`**). Nu e nevoie de rând manual și **nu trebuie redenumit** `Foaie1` — scriptul creează tab-ul corect dacă lipsește. Lista exactă din `HEADERS`:

```
timestamp, email, first_name, lang, book_id, book_title, asin,
review_url, goodreads_url, audiobook_gumroad_url, epub_url,
sendtokindle_url, delivery_format, arc_commitment,
utm_source, utm_medium, utm_campaign, utm_content,
form_type, subject, sent_d0, sent_d6, sent_d14, mail_note
```

6. Apoi: Extensions → Apps Script → paste din `ops/arc_google_apps_script.js` (cu ID nou) → Deploy New version.
