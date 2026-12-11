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
    if (document.getElementById('wwCallBar')) return;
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
