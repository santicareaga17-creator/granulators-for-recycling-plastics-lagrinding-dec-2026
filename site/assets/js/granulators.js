(function () {
  var $ = function (s, r) { return (r || document).querySelector(s); }, $$ = function (s, r) { return [].slice.call((r || document).querySelectorAll(s)); };

  /* ---- product sections (knives, screens, shredders): the left filters work on all, each has its own sort and show more ---- */
  var root = $('.hd-lists');
  if (root) {
    var side = $('.hd-side'), opener = $('.hd-side__open'), boxes = $$('[data-k]', side), chips = $('.hd-chips', root), phone = matchMedia('(max-width:767.98px)').matches, STEP = phone ? 8 : 24; /* phones: never more than 4 rows (8 cards) at a time */
    var lists = $$('.hd-list', root).map(function (el) {
      var l = { el: el, grid: $('.hd-grid', el), cards: $$('.hd-p', el), more: $('.hd-more', el), sort: $('.hd-sort select', el), step: phone ? Math.min(8, el.dataset.step / 2) : +el.dataset.step }, order = l.cards.slice();
      l.max = l.step;
      l.more.onclick = function () { l.max += STEP; draw(); };
      l.sort.onchange = function () {
        var d = l.sort.value === 'za' ? -1 : 1;
        l.cards = order.slice();
        if (l.sort.value) l.cards.sort(function (a, b) { return d * a.dataset.n.localeCompare(b.dataset.n, 'en', { numeric: true }); });
        l.cards.forEach(function (c) { l.grid.appendChild(c); }); draw();
      };
      return l;
    });
    var draw = function () {
      var on = {}, total = 0;
      boxes.forEach(function (b) { if (b.checked) (on[b.dataset.k] = on[b.dataset.k] || []).push(b.value); });
      lists.forEach(function (l) {
        var n = 0;
        l.cards.forEach(function (c) {
          var ok = Object.keys(on).every(function (k) { var have = c.dataset[k].split('|'); return on[k].some(function (v) { return have.indexOf(v) > -1; }); });
          c.hidden = !ok || ++n > l.max;
        });
        $('.hd-count b', l.el).textContent = n; l.more.hidden = n <= l.max; l.el.hidden = !n; total += n;
      });
      $('.hd-none', root).hidden = total > 0;
      chips.textContent = '';
      boxes.filter(function (b) { return b.checked; }).forEach(function (b) {
        var x = document.createElement('button'); x.type = 'button'; x.textContent = b.value + '  ✕'; x.setAttribute('aria-label', 'Remove filter ' + b.value);
        x.onclick = function () { b.checked = false; redraw(); }; chips.appendChild(x);
      });
    };
    var redraw = function () { var any = boxes.some(function (b) { return b.checked; }); lists.forEach(function (l) { l.max = any ? STEP : l.step; }); draw(); };
    boxes.forEach(function (b) { b.onchange = function () { redraw(); root.scrollIntoView(); }; });
    /* phones: the rail becomes a drawer */
    var drawer = function (on) { side.classList.toggle('is-open', on); opener.setAttribute('aria-expanded', on); (on ? $('.hd-side__close', side) : opener).focus(); };
    opener.onclick = function () { drawer(true); };
    $('.hd-side__close', side).onclick = function () { drawer(false); };
    document.addEventListener('keydown', function (ev) { if (ev.key === 'Escape' && side.classList.contains('is-open')) drawer(false); });
    /* keep the rail just under the sticky header */
    var head = $('header'), top = function () { document.documentElement.style.setProperty('--top', Math.round(head.getBoundingClientRect().height + 14) + 'px'); };
    addEventListener('resize', top); top();
    document.addEventListener('click', function (ev) {
      var a = ev.target.closest('[data-set]');
      if (a) {
        var i = a.dataset.set.indexOf(':'), k = a.dataset.set.slice(0, i), v = a.dataset.set.slice(i + 1).split('|');
        boxes.forEach(function (b) { b.checked = b.dataset.k === k && v.indexOf(b.value) > -1; }); redraw();
      }
      if (side.classList.contains('is-open') && !side.contains(ev.target) && !opener.contains(ev.target)) drawer(false);
    });
    draw();
  }

  /* ---- carousels with 1/2 pager ---- */
  $$('[data-car]').forEach(function (car) {
    var row = $('.hd-row', car), b = $$('.hd-pager button', car), out = $('.hd-pager span', car);
    var upd = function () {
      var w = row.clientWidth, g = parseFloat(getComputedStyle(row).columnGap) || 0, pages = Math.max(1, Math.ceil((row.scrollWidth + g - 20) / (w + g))), end = row.scrollLeft >= row.scrollWidth - w - 4, at = end ? pages : Math.min(pages, Math.round(row.scrollLeft / (w + g)) + 1);
      out.textContent = at + '/' + pages; b[0].parentNode.hidden = pages < 2; car.style.setProperty('--w', 100 / pages + '%'); car.style.setProperty('--x', pages > 1 ? (at - 1) / (pages - 1) * 100 + '%' : 0); b[0].disabled = row.scrollLeft < 4; b[1].disabled = end;
    };
    b.forEach(function (x, i) { x.onclick = function () { row.scrollBy({ left: (i ? 1 : -1) * row.clientWidth, behavior: 'smooth' }); }; });
    row.addEventListener('scroll', function () { requestAnimationFrame(upd); }, { passive: true }); addEventListener('resize', upd); upd();
  });

  /* ---- Technical Data: one product family at a time; its models open with a button and show 8 (phones 4), then Show more ---- */
  var fams = $$('.td-fam'), navs = $$('.td-nav button'), cur = 0, few = matchMedia('(max-width:767.98px)').matches ? 4 : 8;
  function slide(n) {
    cur = n;
    fams.forEach(function (f, i) { f.hidden = i !== n; });
    navs.forEach(function (b, i) { b.classList.toggle('is-on', i === n); b.setAttribute('aria-pressed', i === n); });
    navs[n].parentNode.scrollLeft = navs[n].offsetLeft - 16;
    $('.td-step b').textContent = '0' + (n + 1) + ' / 0' + fams.length;
  }
  function go(n) { $('.td-slides').className = 'td-slides ' + (n < cur ? 'from-left' : 'from-right'); slide((n + fams.length) % fams.length); }
  navs.forEach(function (b, i) { b.onclick = function () { go(i); }; });
  $$('.td-step button').forEach(function (b, i) { b.onclick = function () { go(cur + (i ? 1 : -1)); }; });
  fams.forEach(function (f) {
    var b = $('.td-open', f), box = document.getElementById(b.getAttribute('aria-controls')), rows = $$('tbody tr', box), more = $('.hd-more', box), max = few;
    function draw() { rows.forEach(function (r, i) { r.hidden = i >= max; }); more.hidden = rows.length <= max; $('.td-count', box).textContent = 'Showing ' + Math.min(max, rows.length) + ' of ' + rows.length + ' results'; }
    more.onclick = function () { var from = max; max += few; draw(); $('a', rows[from]).focus({ preventScroll: true }); };
    b.onclick = function () { var on = box.hidden; box.hidden = !on; b.setAttribute('aria-expanded', on); b.firstChild.textContent = on ? 'Hide models' : 'View models'; };
    draw();
  });
  slide(0);
  /* swipe: finger on a phone, mouse drag or two fingers on a trackpad on a computer */
  var x0, y0, dragged, wheel = 0, wheelEnd, slides = $('.td-slides');
  function swipe(dx, dy) { if (Math.abs(dx) > 60 && Math.abs(dx) > 2 * Math.abs(dy)) go(cur + (dx < 0 ? 1 : -1)); }
  slides.addEventListener('touchstart', function (ev) { x0 = ev.touches[0].clientX; y0 = ev.touches[0].clientY; }, { passive: true });
  slides.addEventListener('touchend', function (ev) { swipe(ev.changedTouches[0].clientX - x0, ev.changedTouches[0].clientY - y0); }, { passive: true });
  slides.addEventListener('mousedown', function (ev) {
    dragged = false;
    if (ev.button || !ev.target.closest('.td-fam__top')) return;      /* the models table stays selectable */
    x0 = ev.clientX; y0 = ev.clientY;
    function move(e) { if (Math.abs(e.clientX - x0) > 8) { dragged = true; slides.classList.add('is-drag'); } }
    function up(e) { removeEventListener('mousemove', move); removeEventListener('mouseup', up); slides.classList.remove('is-drag'); if (dragged) { getSelection().removeAllRanges(); swipe(e.clientX - x0, e.clientY - y0); } }
    addEventListener('mousemove', move); addEventListener('mouseup', up);
  });
  slides.addEventListener('dragstart', function (ev) { ev.preventDefault(); });
  slides.addEventListener('click', function (ev) { if (dragged) { ev.preventDefault(); ev.stopPropagation(); dragged = false; } }, true);
  slides.addEventListener('wheel', function (ev) {
    if (Math.abs(ev.deltaX) <= Math.abs(ev.deltaY)) return;
    ev.preventDefault();      /* or the browser goes back a page */
    clearTimeout(wheelEnd); wheelEnd = setTimeout(function () { wheel = 0; }, 180);
    if (wheel === null) return;
    wheel += ev.deltaX;
    if (Math.abs(wheel) > 60) { go(cur + (wheel > 0 ? 1 : -1)); wheel = null; }      /* one step per gesture */
  }, { passive: false });

  /* the Technical Data buttons of the cards open their family */
  $$('[data-tab]').forEach(function (a) { a.addEventListener('click', function () { slide(navs.findIndex(function (b) { return b.dataset.fam === a.dataset.tab; })); }); });

  /* ---- FAQ: 4 questions, then Show more ---- */
  var rest = $$('.gr-faq details').slice(4), faqMore = $('.gr-faq .hd-more');
  if (rest.length) {
    rest.forEach(function (d) { d.hidden = true; }); faqMore.hidden = false;
    faqMore.onclick = function () { rest.forEach(function (d) { d.hidden = false; }); faqMore.hidden = true; $('summary', rest[0]).focus({ preventScroll: true }); };
  }

  /* ---- quote popup: prefill the part, then validate ---- */
  document.addEventListener('click', function (ev) {
    var a = ev.target.closest('[data-target="#granulatorsModal"]'); if (!a) return;
    var m = $('#granulatorsModal');
    $('[name="machine-name"]', m).value = a.dataset.machine || '';
    $('[name="model-number"]', m).value = a.dataset.model || '';
    $('[name="your-product-info"]', m).value = a.dataset.item ? 'I would like a quote for: ' + a.dataset.item : '';
  }, true);
  $$('.g-recaptcha').forEach(function (r) { r.className = 'hd-cap'; r.textContent = 'reCAPTCHA appears here on lagrinding.com'; });
  /* shortcut: preview does not send anything, connect to Contact Form 7 (ids 579, 580 and 964) when this moves to lagrinding.com */
  $$('.wpcf7-form').forEach(function (f) {
    f.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var bad = $$('[aria-required="true"]', f).filter(function (i) { var no = !i.value.trim() || (i.type === 'email' && !i.validity.valid); i.classList.toggle('hd-bad', no); i.setAttribute('aria-invalid', no); return no; });
      var msg = $('.hd-sent', f) || f.appendChild(Object.assign(document.createElement('p'), { className: 'hd-sent' }));
      msg.setAttribute('role', 'alert');
      msg.textContent = bad.length ? 'Please fill in the highlighted fields.' : 'This is a preview site, so your request was not sent. Call 818-846-9134 (CA), 623-780-9134 (AZ) or 702-835-9099 (NV).';
      if (bad[0]) bad[0].focus();
    });
  });
})();
