/**
 * Harbor Light ARC — Google Apps Script (paste-ready)
 * =====================================================
 *
 * SETUP (do not edit IDs unless Sheet moves):
 *   1. Google Sheet → Extensions → Apps Script
 *   2. Delete ALL of Code.gs → paste THIS entire file → Save (Ctrl+S)
 *   3. Deploy → New deployment → Web app
 *      - Execute as: Me
 *      - Who has access: Anyone
 *   4. Deploy → authorize → copy the /exec URL (wire into site ARC_FORM_ENDPOINT)
 *
 * Day-0: Sheet row + localized reader email + owner notify
 * Day-6 / Day-14: processFollowups() — add a time-driven trigger (see SETUP.md)
 *
 * After any change to this file: Redeploy the Web app (Manage deployments → Edit → New version).
 *
 * SPREADSHEET_ID is character-exact — paste from this repo file only (do not retype).
 *   …MLbEdo…  = capital L (L), NOT lowercase l / capital i
 *   …SAizGs…  = lowercase i (i), NOT capital i
 *   …1NW-Cxp… = digit one (1), NOT lowercase L
 * getSheet_() opens this workbook and uses/creates tab SHEET_NAME ("ARC Signups").
 * Default locale tabs (e.g. Foaie1) are left alone — no rename required.
 * Execute-as account must be able to open the Sheet (owner or Editor share).
 */

var SPREADSHEET_ID = "14yESfAgMLbEdo2SMbBU_SAizGsKXrxXO1NW-Cxp8bFA";
var OWNER_EMAIL = "ing.biancaciuciulea@yahoo.com";
var SHEET_NAME = "ARC Signups";
var SITE_BASE = "https://picubiancamaria.com";

var HEADERS = [
  "timestamp",
  "email",
  "first_name",
  "lang",
  "book_id",
  "book_title",
  "asin",
  "review_url",
  "goodreads_url",
  "audiobook_gumroad_url",
  "epub_url",
  "sendtokindle_url",
  "delivery_format",
  "arc_commitment",
  "utm_source",
  "utm_medium",
  "utm_campaign",
  "utm_content",
  "form_type",
  "subject",
  "sent_d0",
  "sent_d6",
  "sent_d14",
];

var EMAIL_I18N = {
  en: {
    subject_d0: "Your Harbor Light ARC — download link inside",
    subject_d6: "Still in the mist? (ARC check-in)",
    subject_d14: "One honest review (if you finished)",
    greeting: "Hi",
    greeting_anon: "Hi there",
    thanks:
      "Thank you for joining the Harbor Light ARC Team. Your free EPUB is ready.",
    download: "Download EPUB",
    kindle: "Send to Kindle",
    kindle_howto:
      "Kindle in 3 steps: (1) download the EPUB, (2) open Send to Kindle below, (3) drop the file and start reading.",
    review: "Leave an honest Amazon review (after you finish)",
    goodreads: "Goodreads · Want to Read",
    gumroad: "Cinematic audiobook (ARC)",
    timeline:
      "Gentle timeline: take 2–3 weeks if you need them. Slow burn is the point — no pressure.",
    support: "Need help? Just reply to this email.",
    note:
      "Stars are not for sale. DNF is fine — just do not fake a finish. You can also grab the file from the thank-you panel on the site.",
    d6_body:
      "Quiet check-in on your Harbor Light ARC — no pressure.\n\nIf you are mid-read, take your time. If you have finished, a few honest lines on Amazon (and Goodreads if you use it) helps the next reader.",
    d14_body:
      "If you finished, I would love your honest take — good, mixed, or critical.\n\nIf you did not finish, no guilt. Thank you for giving the book a chance.",
    sign: "Warmly,\nPicu Bianca-Maria\nhttps://picubiancamaria.com/arc.html",
  },
  de: {
    subject_d0: "Dein Harbor Light ARC — Download-Link innen",
    subject_d6: "Noch im Nebel? (ARC-Check-in)",
    subject_d14: "Eine ehrliche Rezension (wenn du fertig bist)",
    greeting: "Hallo",
    greeting_anon: "Hallo",
    thanks:
      "Danke, dass du dem Harbor Light ARC-Team beitrittst. Dein kostenloses EPUB ist bereit.",
    download: "EPUB herunterladen",
    kindle: "An Kindle senden",
    kindle_howto:
      "Kindle in 3 Schritten: (1) EPUB laden, (2) An Kindle senden öffnen, (3) Datei ablegen und lesen.",
    review: "Ehrliche Amazon-Rezension hinterlassen (nach dem Lesen)",
    goodreads: "Goodreads · Want to Read",
    gumroad: "Filmisches Hörbuch (ARC)",
    timeline:
      "Sanfter Zeitrahmen: nimm dir 2–3 Wochen, wenn du sie brauchst. Slow Burn ist der Punkt — kein Druck.",
    support: "Brauchst du Hilfe? Antworte einfach auf diese E-Mail.",
    note:
      "Sterne sind nicht käuflich. DNF ist in Ordnung — bitte keinen Abschluss vortäuschen. Den Link findest du auch auf der Danke-Seite.",
    d6_body:
      "Kurzer Check-in zu deinem Harbor-Light-ARC — kein Druck.\n\nWenn du mittendrin bist, nimm dir Zeit. Wenn du fertig bist, helfen ein paar ehrliche Zeilen auf Amazon (und Goodreads) dem nächsten Leser.",
    d14_body:
      "Wenn du fertig bist, freue ich mich über deine ehrliche Meinung — gut, gemischt oder kritisch.\n\nWenn du nicht fertig bist: kein schlechtes Gewissen. Danke, dass du dem Buch eine Chance gegeben hast.",
    sign: "Herzliche Grüße,\nPicu Bianca-Maria\nhttps://picubiancamaria.com/de/arc.html",
  },
  fr: {
    subject_d0: "Votre ARC Harbor Light — lien de téléchargement",
    subject_d6: "Toujours dans la brume ? (rappel ARC)",
    subject_d14: "Un avis honnête (si vous avez terminé)",
    greeting: "Bonjour",
    greeting_anon: "Bonjour",
    thanks:
      "Merci de rejoindre l’équipe ARC Harbor Light. Votre EPUB gratuit est prêt.",
    download: "Télécharger l’EPUB",
    kindle: "Envoyer vers Kindle",
    kindle_howto:
      "Kindle en 3 étapes : (1) téléchargez l’EPUB, (2) ouvrez Envoyer vers Kindle, (3) déposez le fichier et lisez.",
    review: "Laisser un avis Amazon honnête (après lecture)",
    goodreads: "Goodreads · Want to Read",
    gumroad: "Audiolivre cinématique (ARC)",
    timeline:
      "Délai doux : prenez 2–3 semaines si besoin. Le slow burn est le point — aucune pression.",
    support: "Besoin d’aide ? Répondez simplement à cet e-mail.",
    note:
      "Les étoiles ne s’achètent pas. Un DNF est OK — ne simulez pas une fin. Le lien est aussi sur la page de confirmation.",
    d6_body:
      "Petit rappel pour votre ARC Harbor Light — aucune pression.\n\nSi vous êtes en cours de lecture, prenez votre temps. Si vous avez terminé, quelques lignes honnêtes sur Amazon (et Goodreads) aident le prochain lecteur.",
    d14_body:
      "Si vous avez terminé, j’aimerais votre avis honnête — positif, mitigé ou critique.\n\nSi vous n’avez pas terminé, aucune culpabilité. Merci d’avoir donné sa chance au livre.",
    sign: "Bien à vous,\nPicu Bianca-Maria\nhttps://picubiancamaria.com/fr/arc.html",
  },
  es: {
    subject_d0: "Tu ARC de Harbor Light — enlace de descarga",
    subject_d6: "¿Sigues en la niebla? (chequeo ARC)",
    subject_d14: "Una reseña honesta (si terminaste)",
    greeting: "Hola",
    greeting_anon: "Hola",
    thanks:
      "Gracias por unirte al equipo ARC de Harbor Light. Tu EPUB gratis está listo.",
    download: "Descargar EPUB",
    kindle: "Enviar a Kindle",
    kindle_howto:
      "Kindle en 3 pasos: (1) descarga el EPUB, (2) abre Enviar a Kindle, (3) suelta el archivo y lee.",
    review: "Dejar una reseña honesta en Amazon (cuando termines)",
    goodreads: "Goodreads · Want to Read",
    gumroad: "Audiolibro cinematográfico (ARC)",
    timeline:
      "Plazo suave: tómate 2–3 semanas si las necesitas. El slow burn es el punto — sin presión.",
    support: "¿Necesitas ayuda? Solo responde a este correo.",
    note:
      "Las estrellas no se compran. DNF está bien — no finjas haber terminado. El enlace también está en la página de gracias.",
    d6_body:
      "Chequeo suave de tu ARC de Harbor Light — sin presión.\n\nSi vas a mitad, tómate tu tiempo. Si terminaste, unas líneas honestas en Amazon (y Goodreads) ayudan al siguiente lector.",
    d14_body:
      "Si terminaste, me encantaría tu opinión honesta — buena, mixta o crítica.\n\nSi no terminaste, sin culpa. Gracias por darle una oportunidad al libro.",
    sign: "Un abrazo,\nPicu Bianca-Maria\nhttps://picubiancamaria.com/es/arc.html",
  },
  it: {
    subject_d0: "Il tuo ARC Harbor Light — link per scaricare",
    subject_d6: "Ancora nella nebbia? (check-in ARC)",
    subject_d14: "Una recensione onesta (se hai finito)",
    greeting: "Ciao",
    greeting_anon: "Ciao",
    thanks:
      "Grazie per esserti unito/a al team ARC Harbor Light. Il tuo EPUB gratuito è pronto.",
    download: "Scarica EPUB",
    kindle: "Invia a Kindle",
    kindle_howto:
      "Kindle in 3 passi: (1) scarica l’EPUB, (2) apri Invia a Kindle, (3) carica il file e leggi.",
    review: "Lascia una recensione onesta su Amazon (quando finisci)",
    goodreads: "Goodreads · Want to Read",
    gumroad: "Audiolibro cinematografico (ARC)",
    timeline:
      "Tempistiche soft: prenditi 2–3 settimane se ti servono. Lo slow burn è il punto — nessuna pressione.",
    support: "Serve aiuto? Rispondi pure a questa email.",
    note:
      "Le stelle non si comprano. Il DNF va bene — non fingere di aver finito. Il link è anche nella pagina di ringraziamento.",
    d6_body:
      "Check-in soft sul tuo ARC Harbor Light — nessuna pressione.\n\nSe sei a metà, prenditi tempo. Se hai finito, poche righe oneste su Amazon (e Goodreads) aiutano il prossimo lettore.",
    d14_body:
      "Se hai finito, mi farebbe piacere il tuo parere onesto — positivo, misto o critico.\n\nSe non hai finito, nessuna colpa. Grazie per aver dato una chance al libro.",
    sign: "A presto,\nPicu Bianca-Maria\nhttps://picubiancamaria.com/it/arc.html",
  },
};

var SENDTOKINDLE = {
  en: "https://www.amazon.com/sendtokindle",
  de: "https://www.amazon.de/sendtokindle",
  fr: "https://www.amazon.fr/sendtokindle",
  es: "https://www.amazon.es/sendtokindle",
  it: "https://www.amazon.it/sendtokindle",
};

function doGet() {
  return jsonOut_({
    ok: true,
    service: "harbor-light-arc",
    hint: "POST form fields: email, first_name, lang, book_id, asin, review_url, goodreads_url, audiobook_gumroad_url, epub_url, arc_commitment, utm_* …",
  });
}

function doPost(e) {
  try {
    var data = parsePost_(e);
    if (String(data._gotcha || data.gotcha || "").trim()) {
      return jsonOut_({ ok: true, skipped: "honeypot" });
    }

    var email = String(data.email || "").trim();
    if (!email || email.indexOf("@") < 1) {
      return jsonOut_({ ok: false, error: "email required" });
    }

    var lang = normalizeLang_(data.lang);
    var firstName = String(data.first_name || data.name || "").trim();
    var bookId = String(data.book_id || data.book || "").trim();
    var bookTitle = String(data.book_title || "").trim();
    var asin = String(data.asin || "").trim();
    var reviewUrl = String(data.review_url || "").trim();
    var goodreadsUrl = String(data.goodreads_url || "").trim();
    var gumroadUrl = String(data.audiobook_gumroad_url || "").trim();
    var epubUrl = String(data.epub_url || "").trim();
    var sendtokindle =
      String(data.sendtokindle_url || "").trim() ||
      SENDTOKINDLE[lang] ||
      SENDTOKINDLE.en;
    var delivery = String(data.delivery_format || "epub").trim() || "epub";
    var commitment = String(
      data.arc_commitment || data.age_18 || data.honest_review || ""
    ).trim();
    var formType = String(data.form_type || "arc").trim() || "arc";
    var subject = String(data._subject || data.subject || "").trim();
    var utm = {
      source: String(data.utm_source || "").trim(),
      medium: String(data.utm_medium || "").trim(),
      campaign: String(data.utm_campaign || "").trim(),
      content: String(data.utm_content || "").trim(),
    };

    appendSignupRow_({
      email: email,
      first_name: firstName,
      lang: lang,
      book_id: bookId,
      book_title: bookTitle,
      asin: asin,
      review_url: reviewUrl,
      goodreads_url: goodreadsUrl,
      audiobook_gumroad_url: gumroadUrl,
      epub_url: epubUrl,
      sendtokindle_url: sendtokindle,
      delivery_format: delivery,
      arc_commitment: commitment,
      utm_source: utm.source,
      utm_medium: utm.medium,
      utm_campaign: utm.campaign,
      utm_content: utm.content,
      form_type: formType,
      subject: subject,
      sent_d0: epubUrl ? "yes" : "",
      sent_d6: "",
      sent_d14: "",
    });

    if (epubUrl) {
      sendReaderEmail_({
        to: email,
        first_name: firstName,
        lang: lang,
        book_title: bookTitle,
        book_id: bookId,
        epub_url: epubUrl,
        sendtokindle_url: sendtokindle,
        review_url: reviewUrl,
        goodreads_url: goodreadsUrl,
        audiobook_gumroad_url: gumroadUrl,
        asin: asin,
        kind: "d0",
      });
    }

    sendOwnerEmail_({
      email: email,
      first_name: firstName,
      lang: lang,
      book_id: bookId,
      book_title: bookTitle,
      asin: asin,
      review_url: reviewUrl,
      goodreads_url: goodreadsUrl,
      audiobook_gumroad_url: gumroadUrl,
      epub_url: epubUrl,
      utm: utm,
    });

    return jsonOut_({ ok: true });
  } catch (err) {
    return jsonOut_({
      ok: false,
      error: String(err && err.message ? err.message : err),
    });
  }
}

function parsePost_(e) {
  var out = {};
  if (!e) return out;
  if (e.parameter) {
    Object.keys(e.parameter).forEach(function (k) {
      out[k] = e.parameter[k];
    });
  }
  if (e.postData && e.postData.contents) {
    var raw = e.postData.contents;
    var type = String(e.postData.type || "").toLowerCase();
    if (type.indexOf("application/json") >= 0) {
      try {
        var parsed = JSON.parse(raw);
        Object.keys(parsed).forEach(function (k) {
          out[k] = parsed[k];
        });
      } catch (ignore) {
        /* keep parameter map */
      }
    }
  }
  return out;
}

function normalizeLang_(raw) {
  var code = String(raw || "en").toLowerCase().slice(0, 2);
  if (EMAIL_I18N[code]) return code;
  return "en";
}

function ownerEmail_() {
  try {
    var active = Session.getActiveUser().getEmail();
    if (active && String(active).indexOf("@") > 0) {
      return String(active).trim();
    }
  } catch (ignore) {
    /* fallback below */
  }
  return OWNER_EMAIL;
}

function getSheet_() {
  var ss = SpreadsheetApp.openById(SPREADSHEET_ID);
  var sh = ss.getSheetByName(SHEET_NAME);
  if (!sh) sh = ss.insertSheet(SHEET_NAME);
  ensureHeaders_(sh);
  return sh;
}

function ensureHeaders_(sh) {
  var lastCol = Math.max(sh.getLastColumn(), HEADERS.length);
  var existing = sh.getRange(1, 1, 1, lastCol).getValues()[0];
  var blank = !existing || !existing[0];
  if (blank) {
    sh.getRange(1, 1, 1, HEADERS.length).setValues([HEADERS]);
    sh.setFrozenRows(1);
    return;
  }
  // Extend headers if new columns were added (non-destructive).
  var map = {};
  existing.forEach(function (h, i) {
    if (h) map[String(h)] = i;
  });
  var missing = HEADERS.filter(function (h) {
    return map[h] == null;
  });
  if (missing.length) {
    var start = existing.length + 1;
    sh.getRange(1, start, 1, missing.length).setValues([missing]);
  }
}

function colIndex_(sh, name) {
  var headers = sh.getRange(1, 1, 1, sh.getLastColumn()).getValues()[0];
  for (var i = 0; i < headers.length; i++) {
    if (String(headers[i]) === name) return i;
  }
  return -1;
}

function appendSignupRow_(row) {
  var sh = getSheet_();
  var headers = sh.getRange(1, 1, 1, Math.max(sh.getLastColumn(), HEADERS.length)).getValues()[0];
  var values = headers.map(function (h) {
    if (!h) return "";
    if (h === "timestamp") return new Date().toISOString();
    return row[h] != null ? row[h] : "";
  });
  sh.appendRow(values);
}

function buildReaderBody_(opts, kind) {
  var t = EMAIL_I18N[opts.lang] || EMAIL_I18N.en;
  var name = opts.first_name;
  var hello = name ? t.greeting + " " + name + "," : t.greeting_anon + ",";
  var titleBit = opts.book_title
    ? opts.book_title
    : opts.book_id
      ? "Book " + opts.book_id
      : "Harbor Light";
  var lines = [hello, ""];

  if (kind === "d6") {
    lines.push(t.d6_body, "", titleBit);
  } else if (kind === "d14") {
    lines.push(t.d14_body, "", titleBit);
  } else {
    lines.push(t.thanks, "", titleBit, "", t.download + ":", opts.epub_url || "");
    lines.push("", t.kindle + ":", opts.sendtokindle_url || "");
    lines.push("", t.kindle_howto);
  }

  if (opts.epub_url && kind !== "d0") {
    lines.push("", t.download + ":", opts.epub_url);
  }

  if (opts.review_url) {
    lines.push("", t.review + ":", opts.review_url);
  } else if (opts.asin) {
    lines.push(
      "",
      t.review + ":",
      "https://www.amazon.com/review/create-review/?asin=" + opts.asin
    );
  }
  if (opts.goodreads_url) {
    lines.push("", t.goodreads + ":", opts.goodreads_url);
  }
  if (opts.audiobook_gumroad_url) {
    lines.push("", t.gumroad + ":", opts.audiobook_gumroad_url);
  }

  lines.push("", t.timeline, "", t.support);
  if (kind === "d0") {
    lines.push("", t.note);
  }
  lines.push("", t.sign);
  return lines.join("\n");
}

function sendReaderEmail_(opts) {
  var t = EMAIL_I18N[opts.lang] || EMAIL_I18N.en;
  var kind = opts.kind || "d0";
  var subject =
    kind === "d6"
      ? t.subject_d6
      : kind === "d14"
        ? t.subject_d14
        : t.subject_d0;
  MailApp.sendEmail({
    to: opts.to,
    subject: subject,
    body: buildReaderBody_(opts, kind),
    name: "Picu Bianca-Maria",
    replyTo: OWNER_EMAIL,
  });
}

function sendOwnerEmail_(opts) {
  var owner = ownerEmail_();
  if (!owner) return;
  var utm = opts.utm || {};
  var body = [
    "New ARC signup",
    "",
    "Email: " + opts.email,
    "Name: " + (opts.first_name || "—"),
    "Lang: " + opts.lang,
    "Book: " +
      (opts.book_id || "—") +
      (opts.book_title ? " — " + opts.book_title : ""),
    "ASIN: " + (opts.asin || "—"),
    "EPUB: " + (opts.epub_url || "—"),
    "Review: " + (opts.review_url || "—"),
    "Goodreads: " + (opts.goodreads_url || "—"),
    "Gumroad audio: " + (opts.audiobook_gumroad_url || "—"),
    "UTM: " +
      [utm.source, utm.medium, utm.campaign, utm.content]
        .filter(Boolean)
        .join(" / "),
    "",
    "Sheet: " + SPREADSHEET_ID,
    "Site: " + SITE_BASE,
    "Reader email " + (opts.epub_url ? "sent (Day 0)." : "skipped (no epub_url)."),
  ].join("\n");
  MailApp.sendEmail({
    to: owner,
    subject:
      "[ARC] " +
      (opts.lang || "en").toUpperCase() +
      " book" +
      (opts.book_id || "?") +
      " — " +
      opts.email,
    body: body,
    name: "Harbor Light ARC",
  });
}

/**
 * Time-driven trigger entry (public — no trailing underscore).
 * Apps Script hides trailing-underscore names from the trigger/run UI.
 * Apps Script → Triggers → Add trigger:
 *   Function: processFollowups
 *   Event source: Time-driven
 *   Type: Day timer · once a day (any hour)
 */
function processFollowups() {
  return processFollowups_();
}

function processFollowups_() {
  var sh = getSheet_();
  var lastRow = sh.getLastRow();
  if (lastRow < 2) return;
  var lastCol = sh.getLastColumn();
  var headers = sh.getRange(1, 1, 1, lastCol).getValues()[0];
  var rows = sh.getRange(2, 1, lastRow - 1, lastCol).getValues();
  var idx = {};
  headers.forEach(function (h, i) {
    idx[String(h)] = i;
  });

  function cell(row, key) {
    var i = idx[key];
    return i == null ? "" : row[i];
  }

  var now = new Date();
  for (var r = 0; r < rows.length; r++) {
    var row = rows[r];
    var email = String(cell(row, "email") || "").trim();
    if (!email) continue;
    var tsRaw = cell(row, "timestamp");
    var ts = tsRaw instanceof Date ? tsRaw : new Date(tsRaw);
    if (!(ts instanceof Date) || isNaN(ts.getTime())) continue;
    var days = (now.getTime() - ts.getTime()) / (1000 * 60 * 60 * 24);
    var lang = normalizeLang_(cell(row, "lang"));
    var payload = {
      to: email,
      first_name: String(cell(row, "first_name") || "").trim(),
      lang: lang,
      book_title: String(cell(row, "book_title") || "").trim(),
      book_id: String(cell(row, "book_id") || "").trim(),
      epub_url: String(cell(row, "epub_url") || "").trim(),
      sendtokindle_url:
        String(cell(row, "sendtokindle_url") || "").trim() ||
        SENDTOKINDLE[lang] ||
        SENDTOKINDLE.en,
      review_url: String(cell(row, "review_url") || "").trim(),
      goodreads_url: String(cell(row, "goodreads_url") || "").trim(),
      audiobook_gumroad_url: String(cell(row, "audiobook_gumroad_url") || "").trim(),
      asin: String(cell(row, "asin") || "").trim(),
    };

    var sheetRow = r + 2;
    if (days >= 6 && !String(cell(row, "sent_d6") || "").trim()) {
      sendReaderEmail_(Object.assign({}, payload, { kind: "d6" }));
      var c6 = idx["sent_d6"];
      if (c6 != null) sh.getRange(sheetRow, c6 + 1).setValue(new Date().toISOString());
    }
    if (days >= 14 && !String(cell(row, "sent_d14") || "").trim()) {
      sendReaderEmail_(Object.assign({}, payload, { kind: "d14" }));
      var c14 = idx["sent_d14"];
      if (c14 != null) sh.getRange(sheetRow, c14 + 1).setValue(new Date().toISOString());
    }
  }
}

/** JSON response for the site AJAX form (CORS-safe for simple POST). */
function jsonOut_(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(
    ContentService.MimeType.JSON
  );
}
