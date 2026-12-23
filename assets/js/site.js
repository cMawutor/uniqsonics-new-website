/* UniqSonics Audio Consult: site behaviour. No editing needed here. */
/* CONFIG (phone, email, social links) comes from assets/js/config.js,
   which is generated from content/site.json. Do not add details here. */

document.documentElement.classList.add("js");

function waLink(text, which) {
  const number = which === "second" && CONFIG.whatsappSecond ? CONFIG.whatsappSecond : CONFIG.whatsapp;
  return "https://wa.me/" + number + "?text=" + encodeURIComponent(text || CONFIG.defaultMessage);
}

/* WhatsApp buttons, email, socials */
document.querySelectorAll("[data-wa]").forEach((a) => {
  a.href = waLink(a.getAttribute("data-wa"), a.getAttribute("data-wa-number"));
  a.target = "_blank";
  a.rel = "noopener";
});
document.querySelectorAll("[data-email]").forEach((a) => {
  a.href = "mailto:" + CONFIG.email;
  if (!a.textContent.trim()) a.textContent = CONFIG.email;
});
document.querySelectorAll("[data-social]").forEach((a) => {
  const url = CONFIG.socials[a.getAttribute("data-social")];
  if (url) { a.href = url; a.target = "_blank"; a.rel = "noopener"; }
});

/* Mobile nav */
const toggle = document.querySelector(".nav-toggle");
const nav = document.getElementById("nav");
if (toggle && nav) {
  toggle.addEventListener("click", () => {
    const open = nav.classList.toggle("open");
    toggle.setAttribute("aria-expanded", String(open));
    toggle.textContent = open ? "Close" : "Menu";
  });
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && nav.classList.contains("open")) {
      nav.classList.remove("open");
      toggle.setAttribute("aria-expanded", "false");
      toggle.textContent = "Menu";
      toggle.focus();
    }
  });
}

/* Hairline under the header once the page has scrolled */
const header = document.querySelector(".site-header");
if (header) {
  const mark = () => header.classList.toggle("scrolled", window.scrollY > 8);
  window.addEventListener("scroll", mark, { passive: true });
  mark();
}

/* Waveform art: flat bars, deterministic per seed */
function rng(seed) {
  let a = seed >>> 0;
  return () => {
    a |= 0; a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
function drawWave(el) {
  const seed = Number(el.dataset.seed || 1);
  const bars = Number(el.dataset.bars || 90);
  const playhead = el.dataset.playhead ? Number(el.dataset.playhead) : null;
  const rand = rng(seed);
  const W = 1000, H = 100, gap = 3, bw = W / bars - gap;
  let out = "";
  for (let i = 0; i < bars; i++) {
    const x = (i / bars) * W;
    const env = 0.35 + 0.65 * Math.abs(Math.sin(i / (bars / (2 + (seed % 3))) + seed));
    const h = Math.max(4, (0.25 + rand() * 0.75) * env * H);
    const cls = h > H * 0.78 ? ' class="peak"' : "";
    out += `<rect${cls} x="${x.toFixed(1)}" y="${((H - h) / 2).toFixed(1)}" width="${bw.toFixed(1)}" height="${h.toFixed(1)}" rx="1"/>`;
  }
  if (playhead !== null) {
    const px = (playhead / 100) * W;
    out += `<line class="playhead" x1="${px}" x2="${px}" y1="0" y2="${H}"/>`;
  }
  el.innerHTML = out;
  el.classList.add("drawn");
}
document.querySelectorAll("svg.wave").forEach(drawWave);

/* Reveal on scroll (opacity and transform only) */
const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
const revealEls = document.querySelectorAll(".reveal");
if (reduce || !("IntersectionObserver" in window)) {
  revealEls.forEach((el) => el.classList.add("in"));
} else {
  const io = new IntersectionObserver((entries) => {
    entries.forEach((e) => { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } });
  }, { rootMargin: "0px 0px -8% 0px" });
  revealEls.forEach((el) => io.observe(el));
}

/* Video previews: load YouTube only when pressed, and play one at a time */
let playing = null;
function stopVideo() {
  if (playing) { playing.frame.replaceWith(playing.link); playing = null; }
}
document.querySelectorAll("a.play[data-video]").forEach((link) => {
  link.addEventListener("click", (e) => {
    if (location.protocol === "file:" || e.metaKey || e.ctrlKey) return;
    e.preventDefault();
    stopVideo();
    const frame = document.createElement("iframe");
    frame.src = "https://www.youtube-nocookie.com/embed/" + link.dataset.video + "?autoplay=1&playsinline=1&rel=0";
    frame.title = link.getAttribute("aria-label");
    frame.allow = "autoplay; encrypted-media; picture-in-picture; fullscreen";
    frame.allowFullscreen = true;
    frame.referrerPolicy = "strict-origin-when-cross-origin";
    link.replaceWith(frame);
    frame.focus();
    playing = { frame, link };
  });
});

/* Portfolio filter */
const filters = document.querySelectorAll(".chip[data-filter]");
if (filters.length) {
  const cards = document.querySelectorAll(".work[data-cat]");
  const count = document.getElementById("filter-status");
  filters.forEach((btn) => btn.addEventListener("click", () => {
    const f = btn.dataset.filter;
    stopVideo();
    filters.forEach((b) => b.setAttribute("aria-pressed", String(b === btn)));
    let n = 0;
    cards.forEach((c) => {
      const show = f === "all" || c.dataset.cat === f;
      c.hidden = !show;
      if (show) n++;
    });
    if (count) count.textContent = n + (n === 1 ? " project shown" : " projects shown");
  }));
}

/* Enquiry form: validates, then opens WhatsApp with the message filled in */
const form = document.getElementById("enquiry");
if (form) {
  const rules = {
    name: (v) => (v.trim().length < 2 ? "Enter your name." : ""),
    service: (v) => (!v ? "Choose a service." : ""),
    details: (v) => (v.trim().length < 10 ? "Add a few details so the quote can be accurate." : ""),
  };
  const setError = (field, msg) => {
    const input = form.elements[field];
    const err = document.getElementById(field + "-error");
    input.setAttribute("aria-invalid", msg ? "true" : "false");
    err.textContent = msg;
  };
  Object.keys(rules).forEach((f) => {
    form.elements[f].addEventListener("blur", () => setError(f, rules[f](form.elements[f].value)));
    form.elements[f].addEventListener("input", () => {
      if (form.elements[f].getAttribute("aria-invalid") === "true") setError(f, rules[f](form.elements[f].value));
    });
  });
  const status = document.getElementById("form-status");
  const submit = form.querySelector('button[type="submit"]');
  form.addEventListener("submit", (e) => {
    e.preventDefault();
    let firstBad = null;
    Object.keys(rules).forEach((f) => {
      const msg = rules[f](form.elements[f].value);
      setError(f, msg);
      if (msg && !firstBad) firstBad = form.elements[f];
    });
    if (firstBad) { firstBad.focus(); status.textContent = ""; return; }
    const d = Object.fromEntries(new FormData(form).entries());
    const lines = [
      "Hello UniqSonics Audio Consult,",
      "Name: " + d.name.trim(),
      d.phone && d.phone.trim() ? "Phone: " + d.phone.trim() : null,
      "Service: " + d.service,
      d.date ? "Date: " + d.date : null,
      "Details: " + d.details.trim(),
    ].filter(Boolean);
    const original = submit.textContent;
    submit.disabled = true;
    submit.textContent = "Opening WhatsApp…";
    window.open(waLink(lines.join("\n")), "_blank", "noopener");
    setTimeout(() => {
      submit.disabled = false;
      submit.textContent = original;
      status.textContent = "WhatsApp should now be open with your message ready. Press send to finish.";
    }, 900);
  });
}
