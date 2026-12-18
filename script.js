/* ==========================================================
   WOOD'S WASTE — site behavior + motion
   ========================================================== */

document.addEventListener('DOMContentLoaded', function () {
  initNav();
  initReveal();
  initCounters();
  initReviewsDrag();
  initFAQ();
  initCityFAQ();
  initAreas();
  initDateTime();
  var y = document.getElementById('year'); if (y) y.textContent = new Date().getFullYear();
});

/* ── Nav: scroll state + mobile menu ── */
function initNav() {
  var nav = document.getElementById('nav');
  var onScroll = function () { nav.classList.toggle('scrolled', window.scrollY > 24); };
  onScroll(); window.addEventListener('scroll', onScroll, { passive: true });

  var ham = document.getElementById('hamburger');
  var links = document.getElementById('navLinks');
  if (ham && links) {
    ham.addEventListener('click', function () { ham.classList.toggle('active'); links.classList.toggle('mobile-open'); });
    links.querySelectorAll('a').forEach(function (a) {
      a.addEventListener('click', function () { ham.classList.remove('active'); links.classList.remove('mobile-open'); });
    });
  }
}

/* 12-11: smooth scrolling only after load (see html.smooth in site.css), so /#quote from an ad jumps straight to the form */
window.addEventListener('load', function () { setTimeout(function () { document.documentElement.classList.add('smooth'); }, 400); });

/* ── Scroll reveal ── */
function initReveal() {
  var els = document.querySelectorAll('.reveal');
  if (!('IntersectionObserver' in window)) { els.forEach(function (e) { e.classList.add('in'); }); return; }
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
    });
  }, { threshold: 0.12, rootMargin: '0px 0px -40px 0px' });
  // light stagger within grids
  ['.feature-grid', '.steps', '.values'].forEach(function (sel) {
    document.querySelectorAll(sel).forEach(function (grid) {
      Array.prototype.forEach.call(grid.children, function (c, i) {
        if (c.classList.contains('reveal')) c.style.transitionDelay = (i % 3) * 70 + 'ms';
      });
    });
  });
  els.forEach(function (e) { io.observe(e); });
}

/* ── Count-up (.num[data-to]) ── */
function initCounters() {
  var nums = document.querySelectorAll('.num[data-to]');
  if (!nums.length) return;
  var ease = function (t) { return 1 - Math.pow(1 - t, 3); };
  var run = function (el) {
    var to = parseInt(el.getAttribute('data-to'), 10) || 0, dur = 1200, t0 = null;
    var tick = function (now) {
      if (!t0) t0 = now;
      var p = Math.min(1, (now - t0) / dur);
      el.textContent = Math.round(ease(p) * to).toLocaleString();
      if (p < 1) requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  };
  if (!('IntersectionObserver' in window)) { nums.forEach(run); return; }
  var io = new IntersectionObserver(function (entries, obs) {
    entries.forEach(function (e) { if (e.isIntersecting) { run(e.target); obs.unobserve(e.target); } });
  }, { threshold: 0.6 });
  nums.forEach(function (n) { io.observe(n); });
}

/* ── Reviews drag-scroll ── */
function initReviewsDrag() {
  var el = document.getElementById('reviewCarousel');
  if (!el) return;
  var down = false, startX, sl;
  el.addEventListener('mousedown', function (e) { down = true; el.style.cursor = 'grabbing'; startX = e.pageX - el.offsetLeft; sl = el.scrollLeft; });
  el.addEventListener('mouseleave', function () { down = false; el.style.cursor = 'grab'; });
  el.addEventListener('mouseup', function () { down = false; el.style.cursor = 'grab'; });
  el.addEventListener('mousemove', function (e) { if (!down) return; e.preventDefault(); el.scrollLeft = sl - (e.pageX - el.offsetLeft - startX) * 1.4; });
}

/* ── FAQ accordion ── */
function initFAQ() {
  document.querySelectorAll('.faq-q').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var item = btn.closest('.faq-item');
      var ans = item.querySelector('.faq-a');
      var isOpen = item.classList.contains('open');
      document.querySelectorAll('.faq-item.open').forEach(function (o) {
        o.classList.remove('open');
        o.querySelector('.faq-a').style.maxHeight = null;
        o.querySelector('.faq-q').setAttribute('aria-expanded', 'false');
      });
      if (!isOpen) {
        item.classList.add('open');
        ans.style.maxHeight = ans.scrollHeight + 'px';
        btn.setAttribute('aria-expanded', 'true');
      }
    });
  });
}

/* ── City-page FAQ accordion (.faq-question / .faq-answer) ── */
function initCityFAQ() {
  document.querySelectorAll('.faq-question').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var ans = btn.nextElementSibling;
      var open = btn.getAttribute('aria-expanded') === 'true';
      document.querySelectorAll('.faq-question').forEach(function (b) {
        b.setAttribute('aria-expanded', 'false');
        if (b.nextElementSibling) b.nextElementSibling.classList.remove('open');
      });
      if (!open) { btn.setAttribute('aria-expanded', 'true'); if (ans) ans.classList.add('open'); }
    });
  });
}

/* ── Service areas toggle ── */
function initAreas() {
  var btn = document.getElementById('areaToggle');
  if (!btn) return;
  btn.addEventListener('click', function () {
    var extras = document.querySelectorAll('#areaGrid .extra');
    var open = btn.getAttribute('data-open') === '1';
    extras.forEach(function (c) { c.classList.toggle('hidden', open); });
    btn.setAttribute('data-open', open ? '0' : '1');
    btn.textContent = open ? 'View all areas ↓' : 'Show fewer areas ↑';
  });
}

/* ── Date / Time picker (fetches booked slots from Apps Script) ── */
function initDateTime() {
  var GAS_URL = 'https://script.google.com/macros/s/AKfycbzGbctgjm5ekt7CFSVRzCHDxff_6X88b6mjY3yyb5gHXzTcGD5ZTtSWOYrP8-I4-IkQVw/exec';
  var ALL_TIMES = ['08:00','09:00','10:00','11:00','12:00','13:00','14:00','15:00','16:00','17:00'];
  var LABELS = {'08:00':'8:00 AM','09:00':'9:00 AM','10:00':'10:00 AM','11:00':'11:00 AM','12:00':'12:00 PM','13:00':'1:00 PM','14:00':'2:00 PM','15:00':'3:00 PM','16:00':'4:00 PM','17:00':'5:00 PM'};
  var dateEl = document.getElementById('bDate'), timeEl = document.getElementById('bTime');
  if (!dateEl || !timeEl) return;

  var today = new Date();
  for (var i = 1; i <= 14; i++) {
    var d = new Date(today); d.setDate(today.getDate() + i);
    var val = d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
    var opt = document.createElement('option');
    opt.value = val;
    opt.textContent = d.toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric' });
    dateEl.appendChild(opt);
  }

  function fill(booked) {
    timeEl.innerHTML = '<option value="">Select a time...</option>';
    ALL_TIMES.forEach(function (t) {
      var o = document.createElement('option');
      o.value = t;
      if (booked.indexOf(t) !== -1) { o.textContent = LABELS[t] + ' — Unavailable'; o.disabled = true; }
      else { o.textContent = LABELS[t]; }
      timeEl.appendChild(o);
    });
    timeEl.disabled = false;
  }

  dateEl.addEventListener('change', function () {
    if (!dateEl.value) return;
    timeEl.disabled = true; timeEl.innerHTML = '<option value="">Loading...</option>';
    fetch(GAS_URL + '?date=' + dateEl.value)
      .then(function (r) { return r.json(); })
      .then(function (data) { fill((data && data.booked) || []); })
      .catch(function () { fill([]); });
  });
}


/* ── File upload (called inline from the form) ── */
window._uploadedFiles = [];
function handleFiles(incoming) {
  Array.prototype.slice.call(incoming, 0, 10 - window._uploadedFiles.length).forEach(function (f) {
    if (!window._uploadedFiles.find(function (x) { return x.name === f.name && x.size === f.size; })) window._uploadedFiles.push(f);
  });
  renderFileList();
}
function removeFile(name, size) {
  window._uploadedFiles = window._uploadedFiles.filter(function (f) { return !(f.name === name && f.size === size); });
  renderFileList();
}
function renderFileList() {
  var list = document.getElementById('fileList'); if (!list) return;
  list.innerHTML = '';
  window._uploadedFiles.forEach(function (f) {
    var size = f.size < 1024 * 1024 ? Math.round(f.size / 1024) + 'KB' : (f.size / 1024 / 1024).toFixed(1) + 'MB';
    var row = document.createElement('div'); row.className = 'file-row';
    var thumb = document.createElement('div'); thumb.className = 'file-thumb';
    if (f.type.indexOf('image/') === 0) {
      var img = document.createElement('img'); img.style.cssText = 'width:34px;height:34px;object-fit:cover;border-radius:6px;';
      var r = new FileReader(); r.onload = function (e) { img.src = e.target.result; }; r.readAsDataURL(f);
      thumb.appendChild(img);
    } else { thumb.textContent = '📄'; }
    var info = document.createElement('div'); info.style.cssText = 'flex:1;min-width:0;';
    info.innerHTML = '<div style="font-size:13px;font-weight:500;color:#f7f8f8;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">' + f.name + '</div><div style="font-size:11px;color:#8a8f98;">' + size + '</div>';
    var del = document.createElement('button'); del.type = 'button'; del.textContent = '✕';
    del.style.cssText = 'background:none;border:none;color:#8a8f98;font-size:14px;cursor:pointer;flex-shrink:0;padding:4px;';
    del.onclick = function (ev) { ev.stopPropagation(); removeFile(f.name, f.size); };
    row.append(thumb, info, del);
    list.appendChild(row);
  });
}
function readFileAsBase64(file) {
  return new Promise(function (resolve, reject) {
    var r = new FileReader();
    r.onload = function (e) { resolve(e.target.result.split(',')[1]); };
    r.onerror = reject;
    r.readAsDataURL(file);
  });
}
// 12-11: phone photos are 3–5 MB each. Each image is shrunk to at most 1600px as a JPEG (a few hundred KB) before sending,
// so uploads are quick on cell data and stay far under Apps Script's request limit. The no-cors post can't see a
// rejected request, so a too-big upload would show "Got it!" while the lead never arrived.
// Resolves with base64 JPEG data, or null to send the original (not an image, the browser can't decode it, or it's already smaller).
var WW_PHOTO_MAX = 1600, WW_PHOTO_Q = 0.72;
function wwShrinkImage(file) {
  return new Promise(function (resolve) {
    if (!file || !file.type || file.type.indexOf('image/') !== 0 || file.type === 'image/gif') return resolve(null);
    var url, img = new Image();
    function done(v) { try { URL.revokeObjectURL(url); } catch (e) {} resolve(v); }
    img.onload = function () {
      try {
        var w = img.naturalWidth, h = img.naturalHeight, k = Math.min(1, WW_PHOTO_MAX / Math.max(w, h));
        if (!w || !h) return done(null);
        var c = document.createElement('canvas'); c.width = Math.round(w * k); c.height = Math.round(h * k);
        var ctx = c.getContext('2d'); ctx.fillStyle = '#fff'; ctx.fillRect(0, 0, c.width, c.height);   // transparent PNGs → white, not black
        ctx.drawImage(img, 0, 0, c.width, c.height);
        var data = c.toDataURL('image/jpeg', WW_PHOTO_Q).split(',')[1] || '';
        done(data && data.length * 0.75 < file.size ? data : null);
      } catch (e) { done(null); }
    };
    img.onerror = function () { done(null); };
    try { url = URL.createObjectURL(file); img.src = url; } catch (e) { resolve(null); }
  });
}
async function wwPhotoPayload(f) {
  var small = await wwShrinkImage(f);
  if (small) return { name: f.name.replace(/\.[^.]*$/, '') + '.jpg', type: 'image/jpeg', data: small };
  return { name: f.name, type: f.type, data: await readFileAsBase64(f) };
}

/* ── Lead source (12-10): which page a quote came from and how the visitor reached the site ──
   Saved on each landing (last outside visit wins, kept 30 days) and added to quote-form leads as a
   "From:" line. Stores only a page path and a source label, nothing personal. */
var WW_SRC_KEY = 'ww_src';
function wwSourceLabel(search, referrer, host) {
  var q = {};
  (search || '').replace(/^\?/, '').split('&').forEach(function (kv) {
    if (!kv) return;
    var i = kv.indexOf('='), k = i < 0 ? kv : kv.slice(0, i), v = i < 0 ? '' : kv.slice(i + 1);
    try { k = decodeURIComponent(k.replace(/\+/g, ' ')); v = decodeURIComponent(v.replace(/\+/g, ' ')); } catch (e) {}
    q[k.toLowerCase()] = v;
  });
  if (q.utm_source) return [q.utm_source, q.utm_medium, q.utm_campaign].filter(Boolean).join(' / ').slice(0, 80);
  if ('gclid' in q || 'gbraid' in q || 'wbraid' in q) return 'Google ad';
  if ('fbclid' in q) return 'Facebook/Instagram';
  var r = '';
  try { r = referrer ? new URL(referrer).hostname.replace(/^www\./, '') : ''; } catch (e) {}
  if (!r || r === (host || '').replace(/^www\./, '')) return '';          // typed/bookmarked, or a click inside this site
  if (/(^|\.)google\.[a-z.]+$/.test(r)) return 'Google';
  if (/(^|\.)bing\.com$/.test(r)) return 'Bing';
  if (/(^|\.)(facebook\.com|fb\.com|instagram\.com)$/.test(r)) return 'Facebook/Instagram';
  return r.slice(0, 60);
}
(function () {
  try {
    var label = wwSourceLabel(location.search, document.referrer, location.hostname), now = Date.now(), saved = null;
    try { saved = JSON.parse(localStorage.getItem(WW_SRC_KEY) || 'null'); } catch (e) {}
    if (saved && !(now - saved.t < 30 * 864e5)) saved = null;
    if (label || !saved) localStorage.setItem(WW_SRC_KEY, JSON.stringify({ s: label || 'Direct', p: location.pathname || '/', t: now }));
  } catch (e) {}
})();
function wwLeadFrom() {
  var page = location.pathname || '/', s = null;
  try { s = JSON.parse(localStorage.getItem(WW_SRC_KEY) || 'null'); } catch (e) {}
  if (!s) { var l = ''; try { l = wwSourceLabel(location.search, document.referrer, location.hostname); } catch (e) {} s = { s: l || 'Direct', p: page }; }
  return 'From: ' + page + ' | ' + s.s + (s.p && s.p !== page ? ' (landed on ' + s.p + ')' : '');
}

/* ── Form submit → Apps Script (no-cors, base64 files) ── */
document.addEventListener('DOMContentLoaded', function () {
  var form = document.getElementById('bookingForm');
  if (!form) return;
  form.addEventListener('submit', async function (e) {
    e.preventDefault();
    var btn = document.getElementById('submitBtn'), status = document.getElementById('formStatus');
    btn.disabled = true; btn.textContent = 'Sending...';
    var files = [];
    try {
      files = await Promise.all(window._uploadedFiles.map(wwPhotoPayload));   // 12-11: images shrunk first, see wwShrinkImage
    } catch (err) {
      status.style.display = 'block'; status.style.background = 'rgba(239,68,68,.12)'; status.style.color = '#fca5a5';
      status.textContent = 'Error reading files. Please try again.';
      btn.disabled = false; btn.textContent = 'Get my free quote →'; return;
    }
    var payload = {
      name: document.getElementById('bName').value,
      phone: document.getElementById('bPhone').value,
      address: document.getElementById('bAddress').value,
      items: document.getElementById('bItems').value,
      // 11-20: quotes happen by text/call — one "when" question instead of a date + time slot. The Apps Script still gets
      // date/time fields (date = the answer, time empty) and the answer is also at the top of items, so it shows on his phone.
      // 12-11: 'when' is optional now; a blank answer goes to the Apps Script as 'Not given'
      date: (document.getElementById('bWhen') || {}).value || 'Not given',
      time: '',
      files: files
    };
    if (payload.date && payload.date !== 'Not given') payload.items = 'When: ' + payload.date + '\n' + payload.items;
    try { payload.items = payload.items + '\n\n' + wwLeadFrom(); } catch (err) {}   // 12-10: page + source, see wwLeadFrom
    try {
      await fetch('https://script.google.com/macros/s/AKfycbzGbctgjm5ekt7CFSVRzCHDxff_6X88b6mjY3yyb5gHXzTcGD5ZTtSWOYrP8-I4-IkQVw/exec', {
        method: 'POST', mode: 'no-cors', body: JSON.stringify(payload)
      });
      wwTrack('lead');
      // 11-20: a clear "it went through" — the whole form turns into a confirmation card, scrolled into view
      var first = (payload.name || '').trim().split(/\s+/)[0];
      var done = document.createElement('div'); done.className = 'form-done';
      done.innerHTML = '<div class="form-done-ic">✓</div><h3>Got it' + (first ? ', ' + first.replace(/[<>&"]/g, '') : '') + '!</h3>'
        + '<p>Your request came through. We\'ll text you a price, usually the same day.</p>'
        + '<p class="form-done-sub">Need it sooner? <a href="tel:5072981179">Call</a> or <a href="sms:+15072981179">text (507) 298-1179</a>.</p>';
      form.style.display = 'none';
      form.parentNode.insertBefore(done, form.nextSibling);
      done.scrollIntoView({ behavior: 'smooth', block: 'center' });
      form.reset(); window._uploadedFiles = []; renderFileList();
    } catch (err) {
      status.style.display = 'block'; status.className = 'form-status form-status-err';
      status.innerHTML = 'That didn\'t go through. Please <a href="sms:+15072981179">text</a> or <a href="tel:5072981179">call (507) 298-1179</a>.';
      status.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }
    btn.disabled = false; btn.textContent = 'Get my free quote →';
  });
});


/* ── 11-20: Call / Text bar pinned to the bottom on phones (every page) ── */
(function () {
  function addBar() {
    if (document.getElementById('wwCallBar') || document.getElementById('bookFlow')) return;   // 12-16: not on /book, it covers the step buttons
    var ios = /iPad|iPhone|iPod/.test(navigator.userAgent);
    var sms = 'sms:+15072981179' + (ios ? '&' : '?') + 'body=' + encodeURIComponent('Hi! Junk removal quote, photos attached:');
    var bar = document.createElement('div'); bar.id = 'wwCallBar'; bar.className = 'ww-callbar';
    // icons: Lucide (ISC), sized inline so they line up even if site.css is cached
    var ic = function (d) { return '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="vertical-align:-3px;margin-right:8px">' + d + '</svg>'; };
    var PHONE = ic('<path d="M13.832 16.568a1 1 0 0 0 1.213-.303l.355-.465A2 2 0 0 1 17 15h3a2 2 0 0 1 2 2v3a2 2 0 0 1-2 2A18 18 0 0 1 2 4a2 2 0 0 1 2-2h3a2 2 0 0 1 2 2v3a2 2 0 0 1-.8 1.6l-.468.351a1 1 0 0 0-.292 1.233 14 14 0 0 0 6.392 6.384"/>');
    var CHAT = ic('<path d="M2.992 16.342a2 2 0 0 1 .094 1.167l-1.065 3.29a1 1 0 0 0 1.236 1.168l3.413-.998a2 2 0 0 1 1.099.092 10 10 0 1 0-4.777-4.719"/>');
    bar.innerHTML = '<a href="tel:5072981179" class="ww-cb-call">' + PHONE + 'Call</a><a href="' + sms + '" class="ww-cb-text">' + CHAT + 'Text a photo</a>';
    document.body.appendChild(bar); document.body.classList.add('has-callbar');
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', addBar); else addBar();
})();

/* ── 11-20: ad tracking. Fill in the IDs (Google Ads "AW-…" + its conversion label, Meta Pixel id) and every page
   reports calls, texts and quote-form leads. Empty = nothing loads. ── */
var WW_TRACK = { ga4: 'G-JK7QRF151K', googleAds: '', googleLeadLabel: '', googleCallLabel: '', metaPixel: '1159614763457485' };   // ga4 = Google Analytics "G-…" (property woodswastemn.com, made 12-10); Meta Pixel "Woods Waste website" (ad account 1189668392634837), made 2026-12-08
function wwTrack(kind) {
  try {
    if (window.gtag && (WW_TRACK.ga4 || WW_TRACK.googleAds)) {
      var lbl = kind === 'lead' ? WW_TRACK.googleLeadLabel : WW_TRACK.googleCallLabel;
      if (WW_TRACK.googleAds && lbl) gtag('event', 'conversion', { send_to: WW_TRACK.googleAds + '/' + lbl });
      gtag('event', kind === 'lead' ? 'generate_lead' : 'contact', { method: kind });   // GA4: generate_lead = quote form, contact = call/text tap
    }
    if (window.fbq && WW_TRACK.metaPixel) fbq('track', kind === 'lead' ? 'Lead' : 'Contact', { method: kind });
  } catch (e) {}
}
(function () {
  if (WW_TRACK.ga4 || WW_TRACK.googleAds) {
    var g = document.createElement('script'); g.async = true; g.src = 'https://www.googletagmanager.com/gtag/js?id=' + (WW_TRACK.ga4 || WW_TRACK.googleAds);
    document.head.appendChild(g);
    window.dataLayer = window.dataLayer || []; window.gtag = function () { dataLayer.push(arguments); };
    gtag('js', new Date());
    if (WW_TRACK.ga4) gtag('config', WW_TRACK.ga4);
    if (WW_TRACK.googleAds) gtag('config', WW_TRACK.googleAds);
  }
  if (WW_TRACK.metaPixel) {
    !function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)};
    if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;
    s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}(window,document,'script','https://connect.facebook.net/en_US/fbevents.js');
    fbq('init', WW_TRACK.metaPixel); fbq('track', 'PageView');
  }
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href^="tel:"],a[href^="sms:"]');
    if (a) wwTrack(a.getAttribute('href').indexOf('sms:') === 0 ? 'text' : 'call');
  }, true);
})();


/* ── 12-16: /book "Check availability" flow ──
   Step 1 ZIP (checked against window.WW_ZIPS, built from _build/zips.json) → 2 day + arrival window → 3 what's going (+ photos)
   → 4 name, phone, street. Sends the same Apps Script payload as the quote form, with date = YYYY-MM-DD and time = the window's
   start ("10:00"), so a window someone books here comes back from ?date= as taken and is greyed out for the next person.
   Only windows booked through this page show as taken: jobs he books by phone don't, which is why the copy says "we text to confirm". */
var WW_BOOK = {
  days: 10,                 // how many days ahead you can pick (today included)
  closed: [6],              // 12-16 his call: no Saturday pickups. Days of the week with no pickups: 0 = Sunday … 6 = Saturday, e.g. [0] for no Sundays
  skip: ['12-25', '01-01', '07-04'],   // MM-DD dates never offered (holidays)
  leadMinutes: 360,         // 12-17 his call: same-day is fine, but a window must start at least 6 hours from now (truck rental)
  windows: [['08:00', '8–10 AM'], ['10:00', '10 AM–12 PM'], ['12:00', '12–2 PM'], ['14:00', '2–3 PM']]  // 12-17: dump closes at 4:30, so 4–6 PM is gone and the last window is a 1-hour 2–3 PM
};
var WW_GAS = 'https://script.google.com/macros/s/AKfycbzGbctgjm5ekt7CFSVRzCHDxff_6X88b6mjY3yyb5gHXzTcGD5ZTtSWOYrP8-I4-IkQVw/exec';
document.addEventListener('DOMContentLoaded', function () {
  var card = document.getElementById('bookFlow');
  if (!card) return;
  var $ = function (id) { return document.getElementById(id); };
  var st = { step: 1, zip: '', town: '', day: null, win: null };
  var booked = {};
  var pad = function (n) { return String(n).padStart(2, '0'); };
  var ymd = function (d) { return d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()); };
  var dayLabel = function (d) { return d.toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric' }); };
  function msg(id, text, kind) { var m = $(id); m.textContent = text || ''; m.className = 'bk-msg' + (kind ? ' ' + kind : ''); }

  function show(n) {
    st.step = n;
    card.querySelectorAll('.bk-step').forEach(function (s) { s.hidden = +s.getAttribute('data-s') !== n; });
    $('bkBar').style.width = Math.min(100, n * 25) + '%';
    $('bkCount').textContent = n <= 4 ? 'Step ' + n + ' of 4' : 'Done';
    $('bkWhere').hidden = !(n >= 2 && n <= 4 && st.zip);
    if (n === 2 && !$('bkDays').children.length) renderDays();
    var f = card.querySelector('.bk-step[data-s="' + n + '"] input, .bk-step[data-s="' + n + '"] textarea');
    if (window.scrollY > card.offsetTop) card.scrollIntoView({ behavior: 'smooth', block: 'start' });
    if (f && n !== 2 && window.matchMedia('(min-width:900px)').matches) f.focus();
  }
  function summary() {
    $('sumWhere').textContent = st.zip ? (st.town ? st.town + ' ' : '') + st.zip : '–';
    $('bkWhereT').textContent = st.zip ? (st.town ? st.town + ', ' : 'ZIP ') + st.zip : '';
    $('sumWhen').textContent = st.day && st.win ? dayLabel(st.day) + ', ' + st.win[1] : (st.day ? dayLabel(st.day) : '–');
  }

  // step 1: ZIP
  function checkZip() {
    var z = ($('bkZip').value || '').replace(/\D/g, '').slice(0, 5);
    $('bkZip').value = z; st.zip = ''; st.town = '';
    if (z.length < 5) { msg('bkZipMsg', z ? 'Enter all 5 digits.' : ''); summary(); return false; }
    if (window.WW_ZIPS && WW_ZIPS[z]) { st.zip = z; st.town = WW_ZIPS[z]; msg('bkZipMsg', 'Good news, we come to ' + st.town + '.', 'ok'); }
    else if (/^5[56]/.test(z)) { st.zip = z; msg('bkZipMsg', 'That’s a bit outside our usual area, but send your request and we’ll let you know if we can make it.', 'warn'); }
    else { msg('bkZipMsg', 'We only work in the Twin Cities south metro, Minnesota. Double-check the ZIP?', 'err'); summary(); return false; }
    summary(); return true;
  }
  $('bkZip').addEventListener('input', checkZip);
  $('bkChange').addEventListener('click', function () { show(1); });
  $('bkZip').addEventListener('keydown', function (e) { if (e.key === 'Enter') { e.preventDefault(); if (checkZip()) show(2); } });

  // step 2: day + window
  function winsLeft(d) {
    var now = new Date();
    return WW_BOOK.windows.filter(function (w) {
      var t = new Date(d); t.setHours(+w[0].slice(0, 2), +w[0].slice(3), 0, 0);
      return t - now >= WW_BOOK.leadMinutes * 60000;
    });
  }
  function renderDays() {
    var box = $('bkDays'), now = new Date();
    for (var i = 0; i < WW_BOOK.days; i++) {
      var d = new Date(now.getFullYear(), now.getMonth(), now.getDate() + i);
      if (WW_BOOK.closed.indexOf(d.getDay()) !== -1 || WW_BOOK.skip.indexOf(ymd(d).slice(5)) !== -1 || !winsLeft(d).length) continue;
      var b = document.createElement('button'); b.type = 'button'; b.className = 'bk-day'; b.setAttribute('role', 'radio'); b.setAttribute('aria-checked', 'false');
      b.innerHTML = '<small>' + (i === 0 ? 'Today' : i === 1 ? 'Tmrw' : d.toLocaleDateString('en-US', { weekday: 'short' })) + '</small><b>' + d.getDate() + '</b><span>' + d.toLocaleDateString('en-US', { month: 'short' }) + '</span>';
      b.setAttribute('aria-label', dayLabel(d)); b._d = d;
      b.addEventListener('click', function () { pickDay(this); });
      box.appendChild(b);
    }
  }
  function pickDay(btn) {
    $('bkDays').querySelectorAll('.bk-day').forEach(function (x) { x.setAttribute('aria-checked', x === btn ? 'true' : 'false'); });
    st.day = btn._d; st.win = null; summary(); msg('bkWhenMsg', '');
    var key = ymd(st.day);
    if (booked[key]) return renderWins(booked[key]);
    $('bkWins').innerHTML = '<p class="bk-help">Checking open times…</p>';
    var done = false, fin = function (list) { if (done) return; done = true; booked[key] = list; if (st.day && ymd(st.day) === key) renderWins(list); };
    setTimeout(function () { fin([]); }, 6000);       // slow connection: show every window, he confirms by text anyway
    fetch(WW_GAS + '?date=' + key).then(function (r) { return r.json(); }).then(function (d) { fin((d && d.booked) || []); }).catch(function () { fin([]); });
  }
  function renderWins(taken) {
    var box = $('bkWins'), open = winsLeft(st.day).map(function (w) { return w[0]; });
    box.innerHTML = '';
    WW_BOOK.windows.forEach(function (w) {
      if (open.indexOf(w[0]) === -1) return;
      var b = document.createElement('button'); b.type = 'button'; b.className = 'bk-win'; b.setAttribute('role', 'radio'); b.setAttribute('aria-checked', 'false');
      b.textContent = w[1];
      if (taken.indexOf(w[0]) !== -1) { b.disabled = true; b.setAttribute('aria-label', w[1] + ', taken'); }
      b.addEventListener('click', function () {
        box.querySelectorAll('.bk-win').forEach(function (x) { x.setAttribute('aria-checked', x === b ? 'true' : 'false'); });
        st.win = w; summary(); msg('bkWhenMsg', '');
      });
      box.appendChild(b);
    });
    if (!box.querySelector('.bk-win:not([disabled])')) box.innerHTML = '<p class="bk-help">That day is full. Try another day.</p>';
  }

  // next / back
  var checks = {
    1: function () { if (!checkZip()) { if (!$('bkZipMsg').textContent) msg('bkZipMsg', 'Enter your ZIP code to continue.', 'err'); return false; } return true; },
    2: function () { if (!st.day || !st.win) { msg('bkWhenMsg', st.day ? 'Pick an arrival window.' : 'Pick a day and an arrival window.', 'err'); return false; } return true; },
    3: function () { if (!$('bkItems').value.trim() && !window._uploadedFiles.length) { msg('bkItemsMsg', 'Tell us what’s going, or add a photo.', 'err'); return false; } msg('bkItemsMsg', ''); return true; }
  };
  card.querySelectorAll('[data-next]').forEach(function (b) { b.addEventListener('click', function () { if (checks[st.step]()) show(st.step + 1); }); });
  card.querySelectorAll('[data-back]').forEach(function (b) { b.addEventListener('click', function () { show(st.step - 1); }); });

  // step 4: send
  $('bkSend').addEventListener('click', async function () {
    var btn = this, name = $('bkName').value.trim(), phone = $('bkPhone').value.trim(), street = $('bkStreet').value.trim();
    if (!name) return msg('bkSendMsg', 'Add your name.', 'err');
    if (phone.replace(/\D/g, '').length < 10) return msg('bkSendMsg', 'Add a 10-digit phone number so we can text you.', 'err');
    msg('bkSendMsg', ''); btn.disabled = true; btn.textContent = 'Sending…';
    var files = [];
    try { files = await Promise.all(window._uploadedFiles.map(wwPhotoPayload)); } catch (e) { files = []; }
    var when = dayLabel(st.day) + ', ' + st.win[1] + ' arrival';
    var where = st.zip + (st.town ? ' (' + st.town + ')' : ' (outside usual area)');
    var items = 'BOOKING REQUEST: ' + when + '\nZIP ' + where + '\n\n' + ($('bkItems').value.trim() || '(see photos)');
    try { items += '\n\n' + wwLeadFrom(); } catch (e) {}
    var payload = { name: name, phone: phone, address: street ? street + ', ' + where : 'ZIP ' + where, items: items, date: ymd(st.day), time: st.win[0], files: files };
    try {
      await fetch(WW_GAS, { method: 'POST', mode: 'no-cors', body: JSON.stringify(payload) });
      wwTrack('lead');
      var first = name.split(/\s+/)[0].replace(/[<>&"]/g, '');
      $('bkDoneH').textContent = 'Thanks, ' + first + '! Request sent.';
      // 12-16: they price from photos before pickup day (the truck is rented per job), so no photos = we ask for some by text
      $('bkDoneP').textContent = 'You asked for ' + when + '. ' + (files.length
        ? 'We’ll text you at ' + phone + ' with your exact price and to confirm the time.'
        : 'We’ll text you at ' + phone + ' to get a few photos, then send your exact price and confirm the time.');
      show(5);
      window._uploadedFiles = []; renderFileList();
    } catch (e) {
      msg('bkSendMsg', 'That didn’t go through. Please call or text (507) 298-1179.', 'err');
    }
    btn.disabled = false; btn.textContent = 'Request this time';
  });

  // arriving from a homepage ZIP box (/book?zip=55044): fill it in and go straight to the days
  var qz = (new URLSearchParams(location.search).get('zip') || '').replace(/\D/g, '').slice(0, 5);
  if (qz) { $('bkZip').value = qz; if (checkZip() && st.town) show(2); }   // outside the usual area: stay on step 1 so they see the note
});
