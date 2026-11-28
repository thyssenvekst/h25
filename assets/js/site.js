/* H25 Immobilien – Entwurf. Keine externen Dienste, keine Cookies. */
(function () {
  "use strict";
  var $ = function (s, c) { return (c || document).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };

  /* Menü und Untermenüs */
  var knopf = $(".menue-knopf"), nav = $("#hauptnav");
  if (knopf && nav) {
    knopf.addEventListener("click", function () {
      var auf = knopf.getAttribute("aria-expanded") !== "true";
      knopf.setAttribute("aria-expanded", String(auf));
      nav.classList.toggle("ist-offen", auf);
      knopf.querySelector("span").textContent = auf ? "Schließen" : "Menü";
    });
    nav.addEventListener("click", function (ev) {
      if (ev.target.closest("a") && nav.classList.contains("ist-offen")) knopf.click();
    });
  }
  var subs = $$("[data-sub]");
  function schliessen(ausser) {
    subs.forEach(function (li) {
      if (li === ausser) return;
      li.classList.remove("ist-offen");
      li.querySelector(".nav-knopf").setAttribute("aria-expanded", "false");
    });
  }
  subs.forEach(function (li) {
    var b = li.querySelector(".nav-knopf");
    b.addEventListener("click", function () {
      var auf = !li.classList.contains("ist-offen");
      schliessen(li);
      li.classList.toggle("ist-offen", auf);
      b.setAttribute("aria-expanded", String(auf));
    });
  });
  document.addEventListener("click", function (ev) { if (!ev.target.closest("[data-sub]")) schliessen(); });
  document.addEventListener("keydown", function (ev) {
    if (ev.key !== "Escape") return;
    var offen = subs.filter(function (li) { return li.classList.contains("ist-offen"); })[0];
    schliessen();
    if (offen) offen.querySelector(".nav-knopf").focus();
  });

  /* Geöffnet-Anzeige nach Geschäftszeiten Mo–Fr 9:30–19:00 (Zeitzone München) */
  var status = $("[data-status]");
  if (status && window.Intl) {
    try {
      var teile = new Intl.DateTimeFormat("de-DE", { timeZone: "Europe/Berlin", weekday: "short", hour: "2-digit", minute: "2-digit", hour12: false }).formatToParts(new Date());
      var w = {}, i;
      for (i = 0; i < teile.length; i++) w[teile[i].type] = teile[i].value;
      var tag = ["So", "Mo", "Di", "Mi", "Do", "Fr", "Sa"].indexOf(w.weekday.replace(".", ""));
      var min = parseInt(w.hour, 10) * 60 + parseInt(w.minute, 10);
      var werktag = tag >= 1 && tag <= 5;
      if (werktag && min >= 570 && min < 1140) {
        status.textContent = "Heute bis 19:00 Uhr geöffnet";
        status.classList.add("ist-offen");
      } else if (werktag && min < 570) {
        status.textContent = "Öffnet heute um 9:30 Uhr";
      } else {
        status.textContent = (tag === 5 || tag === 6 || tag === 0 ? "Öffnet Montag" : "Öffnet morgen") + " um 9:30 Uhr";
      }
    } catch (e) { /* Text bleibt bei den Geschäftszeiten */ }
  }

  /* Schaufenster: seitlich blättern */
  var reihe = $("[data-sf-reihe]"), sfKnoepfe = $("[data-sf-knoepfe]");
  if (reihe && sfKnoepfe) {
    var zurueck = $('[data-sf="-1"]'), vor = $('[data-sf="1"]');
    var pruefen = function () {
      var rest = reihe.scrollWidth - reihe.clientWidth;
      sfKnoepfe.hidden = rest < 8;
      zurueck.disabled = reihe.scrollLeft < 8;
      vor.disabled = reihe.scrollLeft > rest - 8;
    };
    $$("[data-sf]").forEach(function (b) {
      b.addEventListener("click", function () {
        var blatt = reihe.querySelector(".aushang");
        var schritt = blatt ? blatt.getBoundingClientRect().width + 24 : 300;
        reihe.scrollBy({ left: Number(b.getAttribute("data-sf")) * schritt * Math.max(1, Math.floor(reihe.clientWidth / schritt) - 1), behavior: "smooth" });
      });
    });
    reihe.addEventListener("scroll", pruefen, { passive: true });
    window.addEventListener("resize", pruefen);
    pruefen();
  }

  /* Angebote filtern */
  var filter = $("[data-filter]");
  if (filter) {
    var zeilen = $$(".zeile"), treffer = $("[data-treffer]"), leer = $("[data-leer]");
    var anwenden = function () {
      var such = filter.such.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
      var n = 0;
      zeilen.forEach(function (z) {
        var ok = (!filter.art.value || z.dataset.art === filter.art.value) &&
          (!filter.typ.value || z.dataset.typ === filter.typ.value) &&
          (!filter.region.value || z.dataset.region === filter.region.value) &&
          such.every(function (w) { return z.dataset.such.indexOf(w) !== -1; });
        z.hidden = !ok;
        if (ok) n++;
      });
      treffer.textContent = n === 1 ? "1 Angebot" : n + " Angebote";
      leer.hidden = n !== 0;
    };
    filter.addEventListener("input", anwenden);
    filter.addEventListener("submit", function (ev) { ev.preventDefault(); anwenden(); });
    var reset = $("[data-filter-reset]");
    if (reset) reset.addEventListener("click", function () { filter.reset(); anwenden(); filter.such.focus(); });
    var q = new URLSearchParams(location.search);
    ["art", "typ", "region", "such"].forEach(function (k) { if (q.get(k)) filter[k].value = q.get(k); });
    anwenden();
  }

  /* Exposé-Galerie mit Vergrößerung */
  var galerie = $("[data-galerie]");
  if (galerie) {
    var haupt = $(".galerie-haupt img", galerie), nr = $("[data-nr]", galerie), daumen = $$(".galerie-leiste button", galerie);
    var dialog = $("[data-lupe-dialog]"), lupeBild = dialog && $("img", dialog), lupeNr = $("[data-lupe-nr]");
    var aktuell = 0;
    var zeigen = function (i) {
      aktuell = (i + daumen.length) % daumen.length;
      var b = daumen[aktuell];
      haupt.src = b.dataset.bild; haupt.alt = b.dataset.alt;
      haupt.removeAttribute("srcset");
      nr.textContent = aktuell + 1;
      daumen.forEach(function (d, j) { d.setAttribute("aria-current", j === aktuell ? "true" : "false"); });
      if (lupeBild) { lupeBild.src = b.dataset.bild; lupeBild.alt = b.dataset.alt; lupeNr.textContent = (aktuell + 1) + " von " + daumen.length; }
    };
    daumen.forEach(function (b, i) { b.addEventListener("click", function () { zeigen(i); }); });
    if (dialog && dialog.showModal) {
      $("[data-lupe]").addEventListener("click", function () { zeigen(aktuell); dialog.showModal(); });
      $("[data-lupe-zu]").addEventListener("click", function () { dialog.close(); });
      $$("[data-lupe-schritt]").forEach(function (b) { b.addEventListener("click", function () { zeigen(aktuell + Number(b.dataset.lupeSchritt)); }); });
      dialog.addEventListener("click", function (ev) { if (ev.target === dialog) dialog.close(); });
      dialog.addEventListener("keydown", function (ev) {
        if (ev.key === "ArrowRight") zeigen(aktuell + 1);
        if (ev.key === "ArrowLeft") zeigen(aktuell - 1);
      });
    }
  }

  /* Formulare: E-Mail im eigenen Programm vorbereiten */
  $$("[data-mailform]").forEach(function (form) {
    form.addEventListener("submit", function (ev) {
      ev.preventDefault();
      if (!form.reportValidity()) return;
      var daten = {}, reihenfolge = [];
      $$("input, select, textarea", form).forEach(function (f) {
        if (!f.name || ((f.type === "checkbox" || f.type === "radio") && !f.checked) || !f.value.trim()) return;
        if (!(f.name in daten)) { daten[f.name] = []; reihenfolge.push(f.name); }
        daten[f.name].push(f.value.trim());
      });
      var text = reihenfolge.map(function (k) { return k + ": " + daten[k].join(", "); }).join("\n");
      var name = [(daten.Vorname || [""])[0], (daten.Name || [""])[0]].join(" ").trim();
      var betreff = form.dataset.betreff + (name ? " von " + name : "");
      location.href = "mailto:info@h25.de?subject=" + encodeURIComponent(betreff) + "&body=" + encodeURIComponent(text + "\n");
    });
  });
})();
