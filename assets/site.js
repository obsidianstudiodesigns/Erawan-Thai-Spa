(function () {
  "use strict";
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  /* header: solid once the page moves */
  var top = $(".top"), mark = document.createElement("i");
  mark.style.cssText = "position:absolute;top:0;left:0;width:1px;height:40px;pointer-events:none";
  document.body.prepend(mark);
  new IntersectionObserver(function (e) { top.classList.toggle("solid", !e[0].isIntersecting); }).observe(mark);

  /* mobile menu */
  var menu = $(".menu"), drawer = $("#drawer");
  function setMenu(open) {
    drawer.hidden = !open;
    top.classList.toggle("open", open);
    menu.setAttribute("aria-expanded", String(open));
  }
  menu.addEventListener("click", function () { setMenu(drawer.hidden); });
  drawer.addEventListener("click", function (e) { if (e.target.closest("a")) setMenu(false); });
  addEventListener("keydown", function (e) { if (e.key === "Escape" && !drawer.hidden) { setMenu(false); menu.focus(); } });

  /* the floating WhatsApp button steps aside over the form and footer */
  var floater = $(".wa-float"), over = new Set();
  var fo = new IntersectionObserver(function (es) {
    es.forEach(function (e) { e.isIntersecting ? over.add(e.target) : over.delete(e.target); });
    floater.classList.toggle("away", over.size > 0);
  });
  $$(".form, .foot-end").forEach(function (el) { fo.observe(el); });

  /* treatment index: the photograph follows the list */
  var rows = $$(".index-list a"), figs = $$(".index-stage figure");
  function show(i) {
    figs.forEach(function (f, n) { f.classList.toggle("on", n === i); });
    rows.forEach(function (a, n) { a.classList.toggle("on", n === i); });
  }
  rows.forEach(function (a, i) {
    a.addEventListener("pointerenter", function () { show(i); });
    a.addEventListener("focus", function () { show(i); });
  });
  if (rows.length) show(0);

  /* gallery */
  var light = $(".light");
  if (light) {
    var shots = $$(".shot"), big = $("img", light), at = 0;
    var go = function (i) {
      at = (i + shots.length) % shots.length;
      big.src = shots[at].dataset.full;
      big.alt = $("img", shots[at]).alt;
    };
    shots.forEach(function (s, i) { s.addEventListener("click", function () { go(i); light.showModal(); }); });
    $(".light-close", light).addEventListener("click", function () { light.close(); });
    $(".light-prev", light).addEventListener("click", function () { go(at - 1); });
    $(".light-next", light).addEventListener("click", function () { go(at + 1); });
    light.addEventListener("click", function (e) { if (e.target === light) light.close(); });
    light.addEventListener("keydown", function (e) {
      if (e.key === "ArrowLeft") go(at - 1);
      if (e.key === "ArrowRight") go(at + 1);
    });
  }

  /* map loads only when asked for */
  var map = $(".map");
  if (map) $("button", map).addEventListener("click", function () {
    var f = document.createElement("iframe");
    f.src = map.dataset.src;
    f.title = "Map to Erawan Thai Spa";
    f.referrerPolicy = "no-referrer-when-downgrade";
    map.textContent = "";
    map.classList.add("open");
    map.appendChild(f);
  });

  /* booking */
  var form = $("#booking");
  if (!form) return;
  var treatment = form.elements.treatment, date = form.elements.date, time = form.elements.time;
  var status = $(".status", form);

  // South Africa is UTC+2 all year, whatever the visitor's own clock says
  function saNow() { return new Date(Date.now() + 2 * 3600e3); }
  function iso(d) { return d.toISOString().slice(0, 10); }
  var today = saNow();
  date.min = iso(today);
  date.max = iso(new Date(today.getTime() + 120 * 864e5));

  function hhmm(m) { return String(Math.floor(m / 60)).padStart(2, "0") + ":" + String(m % 60).padStart(2, "0"); }

  function fillTimes() {
    var keep = time.value;
    time.length = 0;
    if (!date.value) { time.add(new Option("Choose a date first", "")); return; }
    var sunday = new Date(date.value + "T00:00:00Z").getUTCDay() === 0;
    var close = (sunday ? 18 : 20) * 60;
    var opt = treatment.selectedOptions[0];
    var length = (opt && Number(opt.dataset.min)) || 60;
    var now = saNow();
    var earliest = date.value === iso(now) ? now.getUTCHours() * 60 + now.getUTCMinutes() + 60 : 0;
    time.add(new Option("Choose a time", ""));
    for (var m = 9 * 60; m + length <= close; m += 30) {
      if (m >= earliest) time.add(new Option(hhmm(m), hhmm(m)));
    }
    if (time.length === 1) time.options[0].text = "No times left that day";
    time.value = keep;
    if (time.selectedIndex < 0) time.selectedIndex = 0;
  }
  date.addEventListener("change", fillTimes);
  treatment.addEventListener("change", fillTimes);

  var wanted = new URLSearchParams(location.search).get("treatment");
  if (wanted) {
    var match = $$("option", treatment).filter(function (o) { return o.dataset.id === wanted; })[0];
    if (match) match.selected = true;
  }
  fillTimes();

  function details() {
    var v = function (n) { return form.elements[n].value.trim(); };
    var day = new Date(v("date") + "T00:00:00Z").toLocaleDateString("en-ZA",
      { weekday: "long", day: "numeric", month: "long", year: "numeric", timeZone: "UTC" });
    var lines = [
      ["Treatment", v("treatment")], ["Date", day], ["Time", v("time")],
      ["People", v("people")], ["Name", v("name")], ["Phone", v("phone")]
    ];
    if (v("email")) lines.push(["Email", v("email")]);
    if (v("notes")) lines.push(["Notes", v("notes")]);
    return lines;
  }
  function text(lines) {
    return "Good day Erawan Thai Spa, I would like to book:\n\n" +
      lines.map(function (l) { return l[0] + ": " + l[1]; }).join("\n");
  }
  function say(msg, bad) { status.textContent = msg; status.classList.toggle("bad", !!bad); }
  function link(href, label) {
    var a = document.createElement("a");
    a.href = href; a.textContent = label;
    if (href.indexOf("https:") === 0) { a.target = "_blank"; a.rel = "noopener"; }
    status.append(" ", a);
  }

  var sending = false;
  form.addEventListener("submit", function (e) {
    e.preventDefault();
    if (sending || form.elements._honey.value) return;
    var by = (e.submitter && e.submitter.value) || "whatsapp";
    var email = form.elements.email;
    email.required = by === "email";
    if (!form.reportValidity()) { email.required = false; return; }
    email.required = false;
    var lines = details(), body = text(lines);

    if (by === "whatsapp") {
      var url = "https://wa.me/" + form.dataset.wa + "?text=" + encodeURIComponent(body);
      var w = window.open(url, "_blank");
      if (w) w.opener = null;
      say("Press send in WhatsApp to finish your request.");
      link(url, "Open WhatsApp");
      return;
    }

    var mail = "mailto:" + form.dataset.email + "?subject=" +
      encodeURIComponent("Booking request from " + form.elements.name.value.trim()) +
      "&body=" + encodeURIComponent(body);
    var data = { _subject: "Booking request from the website", _template: "table", _captcha: "false" };
    lines.forEach(function (l) { data[l[0].toLowerCase() === "email" ? "email" : l[0]] = l[1]; });

    sending = true;
    say("Sending your request...");
    var abort = new AbortController(), timer = setTimeout(function () { abort.abort(); }, 12000);
    fetch("https://formsubmit.co/ajax/" + form.dataset.email, {
      method: "POST",
      headers: { "Content-Type": "application/json", Accept: "application/json" },
      body: JSON.stringify(data),
      signal: abort.signal
    })
      .then(function (r) { return r.json(); })
      .then(function (j) {
        if (String(j.success) !== "true") throw new Error("not delivered");
        form.reset(); fillTimes();
        say("Thank you. Your request has been sent and we will reply to confirm it.");
      })
      .catch(function () {
        say("We could not send it from the website. Your request is ready in your email app; press send there.", true);
        link(mail, "Open email");
        location.href = mail;
      })
      .finally(function () { clearTimeout(timer); sending = false; });
  });
})();
