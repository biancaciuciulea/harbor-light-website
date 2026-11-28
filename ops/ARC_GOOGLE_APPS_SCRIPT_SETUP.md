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
3. Verifică: panel thank-you + EPUB pe pagină + rând în Sheet (tab **`ARC Signups`**). Email Day 0 = bonus (Yahoo poate dropa silent).  

---

## Limite gratuite Google + deliverability

`sendMail_()` folosește **`MailApp`** întâi (obligatoriu pentru login Google pe Yahoo, unde Gmail service e dezactivat), apoi **`GmailApp`** doar dacă MailApp eșuează. From name: `Picu Bianca-Maria` (cititor) / `Harbor Light ARC` (owner). Reply-to: `OWNER_EMAIL`. Subject Day 0: prefix **`[Harbor Light ARC]`** (ușor de căutat).

### Product rule (important)

**Thank-you + EPUB pe pagină NU depind de email.** După append reușit în Sheet, API returnează mereu `ok:true` + `epub_url`. Day 0 / 6 / 14 rămân best-effort via MailApp; la eșec hard: `sent_d0=false` + `mail_note` + `warn:true` — formularul tot arată thank-you.

### Yahoo dropă silent Apps Script mail

Cont Google pe Yahoo + `MailApp`: logul spune OK (`via:MailApp` / `sent_d0=yes`), dar **Inbox + Spam pot rămâne goale**. Yahoo filtrează adesea mail transactional Apps Script fără bounce. Asta **nu** e un fail de deploy.

- Cititorii iau EPUB-ul din panelul thank-you pe site — emailul e bonus.
- Opțional mai târziu: **Resend / SendGrid**, sau un cont **Gmail real** ca Execute-as (deliverability mai bună decât Yahoo+MailApp).
- Cont consumer: ~100 destinatari/zi — suficient pentru ARC indie.
- Autorizează Mail la `testSendEmail` (obligatoriu o dată după paste).
- Coloane Sheet: `sent_d0` = `yes` / `false` / gol; `mail_note` = `via:MailApp` / `via:GmailApp` sau eroare + „owner notify skipped”.

### Obligatoriu după paste: autorizează OAuth + New version

Workflow-ul e paste-in-editor (nu clasp). `ops/appsscript.json` e doar referință de scopes.

1. Lipeste din nou `ARC_PASTE_ME.js` → **Save** → **Deploy → Manage deployments → Edit → New version** → Deploy
2. Apps Script Editor → selectează **`testSendEmail`** → **Run**
3. Când Google cere permisiuni: **Review permissions** → alege contul Google Execute-as
4. Ecran „Google hasn’t verified this app” → **Advanced** → **Go to … (unsafe)** → **Allow** (Mail / Send email)
5. Execution log: `via:MailApp` = API OK (nu garantează inbox Yahoo)
6. Verifică Yahoo Inbox + Spam — dacă e gol, e filtrul Yahoo, nu scriptul
7. Reîncearcă formularul ARC pe site → trebuie să vezi thank-you + EPUB indiferent de mail

## Nu cumpăra Formspree Gold pentru asta

Autoresponse pe Free rămâne blocat. GAS acoperă Sheet + email best-effort; EPUB e pe thank-you.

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
