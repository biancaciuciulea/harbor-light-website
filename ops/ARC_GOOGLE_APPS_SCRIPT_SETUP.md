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

Gata. Nu edita ID-ul. Nu edita emailul în cod.

**Email delivery (important):** setează `RESEND_API_KEY` în Script properties (vezi secțiunea Resend mai jos). Fără cheie, scriptul cade pe MailApp — Yahoo o dropă silent.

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
3. Verifică: panel thank-you + EPUB pe pagină + rând în Sheet (tab **`ARC Signups`**). Email Day 0 ar trebui să ajungă via **Resend** (dacă e setat `RESEND_API_KEY`).

---

## Resend (recomandat) — email care ajunge în Yahoo

Yahoo **dropă silent** `MailApp` din Apps Script (logul spune OK, Inbox+Spam goale). Soluția: **Resend** HTTP API.

### Product rule (unchanged)

**Thank-you + EPUB pe pagină NU depind de email.** După append reușit în Sheet, API returnează mereu `ok:true` + `epub_url`. Day 0 / 6 / 14 = best-effort; la eșec hard: `sent_d0=false` + `mail_note` + `warn:true`.

### Click-path RO (5 minute)

1. Deschide **https://resend.com** → **Sign up** (gratuit) — folosește **același Yahoo** pe care îl verifici (`ing.biancaciuciulea@yahoo.com` sau emailul tău).
2. Dashboard → **API Keys** → **Create API Key** → nume ex. `Harbor Light ARC` → copiază cheia `re_…` (apare o singură dată).
3. Google Sheet → **Extensions → Apps Script** → stânga: **Project Settings** (⚙️) → scroll la **Script properties** → **Add script property**:
   - Property: `RESEND_API_KEY`
   - Value: `re_…` (cheia copiată)
   - **Save script properties**
   - Opțional: `RESEND_FROM` = `Harbor Light ARC <onboarding@resend.dev>` (default dacă lipsește)
4. Lipeste din nou `ops/ARC_PASTE_ME.js` în `Cod.gs` → **Save** → **Deploy → Manage deployments → Edit → New version → Deploy**
5. Editor → selectează **`testSendEmail`** → **Run** → autorizează UrlFetch/Mail dacă cere → **Advanced → Go to … → Allow**
6. Execution log: trebuie **`via:Resend`** (nu `via:MailApp`)
7. Verifică **Yahoo Inbox + Spam** — de la `onboarding@resend.dev`

**Limită free fără domeniu:** Resend trimite doar **către emailul contului Resend** (signup). Pentru cititori ARC (orice adresă): **Domains → Add** `picubiancamaria.com` → DNS (SPF/DKIM) → apoi setează `RESEND_FROM` = `Harbor Light ARC <arc@picubiancamaria.com>` (sau adresa verificată).

**Helper din editor (alternativă la Script properties UI):** rulează `setResendKey_("re_xxx")` o dată — **nu** lăsa cheia în `Cod.gs`.

### EN quick path

1. https://resend.com → free account (same Yahoo you read)  
2. API Keys → Create → copy `re_…`  
3. Apps Script → Project Settings → Script properties → `RESEND_API_KEY` = `re_…`  
4. Re-paste `ARC_PASTE_ME.js` → Save → Deploy New version  
5. Run `testSendEmail` → log must show `via:Resend` → check Yahoo  

### Alternative fără Resend: Gmail real ca Execute-as

Creează un Gmail gratuit → mută ownership Apps Script / **Execute as** pe acel Gmail → `GmailApp` livrează mai bine decât Yahoo+MailApp. Totuși **Resend rămâne preferat** pentru transactional ARC.

### Transport + Sheet notes

`sendMail_()`: **Resend** dacă există `RESEND_API_KEY`, altfel **MailApp** → **GmailApp**.  
`mail_note`: `via:Resend` / `via:MailApp` / `via:GmailApp` sau eroare.  
Subject Day 0: prefix **`[Harbor Light ARC]`**. Reply-to: `OWNER_EMAIL`.

### Obligatoriu după paste: New version + test

1. Lipeste `ARC_PASTE_ME.js` → **Save** → **Deploy → Manage deployments → Edit → New version** → Deploy  
2. Confirmă `RESEND_API_KEY` în Script properties  
3. Run **`testSendEmail`** → log **`via:Resend`** → Yahoo Inbox  
4. Formular ARC pe site → thank-you + EPUB indiferent de mail  

## Nu cumpăra Formspree Gold pentru asta

Autoresponse pe Free rămâne blocat. GAS + Resend = Sheet + email; EPUB e pe thank-you.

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
