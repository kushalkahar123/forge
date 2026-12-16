// Forge motion kit: press feedback, rolling numbers, blur swaps, sliding segmented controls,
// a draggable sheet and a toast. Vanilla, no libraries. Everything rests under reduced motion.
const FX = (() => {
  const RM = matchMedia('(prefers-reduced-motion: reduce)');
  const reduce = () => RM.matches;
  const EASE = 'cubic-bezier(.23,1,.32,1)';
  // Inside a phone frame on the comparison page, the page scrolls without a visible bar, like a phone.
  if (location.hash === '#phone') document.documentElement.classList.add('in-phone');
  // iOS Safari only applies :active after a touch listener exists.
  document.addEventListener('touchstart', () => {}, {passive: true});

  // Numbers that roll like iOS numeric text: only the characters that changed move.
  function roll(el, next, dir = 1) {
    if (!el) return;
    next = String(next);
    const prev = el.dataset.v != null ? el.dataset.v : el.textContent;
    el.dataset.v = next;
    el.setAttribute('aria-label', next);
    if (prev === next && el.textContent === next) return;
    if (reduce() || !prev) { el.textContent = next; return; }
    let s = 0; while (s < prev.length && s < next.length && prev[s] === next[s]) s++;
    let e = 0; while (e < prev.length - s && e < next.length - s && prev[prev.length - 1 - e] === next[next.length - 1 - e]) e++;
    const head = next.slice(0, s), midN = next.slice(s, next.length - e), midO = prev.slice(s, prev.length - e), tail = next.slice(next.length - e);
    el.textContent = '';
    const wrap = document.createElement('span'); wrap.className = 'fx-roll';
    const inn = document.createElement('span'); inn.setAttribute('aria-hidden', 'true');
    [...midN].forEach((c, i) => {
      const sp = document.createElement('span'); sp.textContent = c; sp.className = 'fx-ch'; inn.append(sp);
      sp.animate([{transform: `translateY(${dir * 0.5}em)`, opacity: 0, filter: 'blur(4px)'}, {transform: 'none', opacity: 1, filter: 'blur(0)'}],
        {duration: 460, delay: i * 26, easing: EASE, fill: 'backwards'});
    });
    const out = document.createElement('span'); out.className = 'fx-out'; out.textContent = midO; out.setAttribute('aria-hidden', 'true');
    wrap.append(inn, out);
    el.append(document.createTextNode(head), wrap, document.createTextNode(tail));
    out.animate([{transform: 'none', opacity: 1, filter: 'blur(0)'}, {transform: `translateY(${-dir * 0.5}em)`, opacity: 0, filter: 'blur(4px)'}],
      {duration: 240, easing: EASE, fill: 'forwards'}).onfinish = () => out.remove();
  }

  // Replace an element's content with a short blur crossfade (masks the swap of two states).
  const swapping = new WeakMap();
  function swap(el, html, key) {
    if (!el) return;
    const same = key != null && el.dataset.k === String(key);
    if (key != null) el.dataset.k = String(key);
    if (same || reduce() || !el.childElementCount) { el.innerHTML = html; return; }
    const prev = swapping.get(el); if (prev) prev.cancel();
    el.innerHTML = html;
    const a = el.animate([{opacity: .25, filter: 'blur(6px)', transform: 'scale(.985)'}, {opacity: 1, filter: 'blur(0)', transform: 'none'}], {duration: 380, easing: EASE});
    swapping.set(el, a);
  }

  // Segmented controls: radio inputs in .seg, a .seg-thumb slides to the checked one.
  function segs(root = document) {
    root.querySelectorAll('.seg').forEach(seg => {
      let th = seg.querySelector('.seg-thumb');
      if (!th) { th = document.createElement('span'); th.className = 'seg-thumb'; th.setAttribute('aria-hidden', 'true'); seg.prepend(th); }
      const place = () => {
        const on = seg.querySelector('input:checked');
        if (!on) { th.style.opacity = 0; return; }
        const l = on.closest('label');
        th.style.opacity = 1;
        th.style.width = l.offsetWidth + 'px';
        th.style.transform = `translateX(${l.offsetLeft}px)`;
      };
      if (!seg._fx) {
        seg._fx = place;
        seg.addEventListener('change', place);
        new ResizeObserver(place).observe(seg);
        // press: the thumb squeezes a little while held, like the system control
        seg.addEventListener('pointerdown', e => { if (e.target.closest('label:has(input:checked)')) seg.classList.add('held'); });
        addEventListener('pointerup', () => seg.classList.remove('held'));
        requestAnimationFrame(() => { place(); requestAnimationFrame(() => seg.classList.add('ready')); });
      }
      place();
    });
  }

  // Toast: a capsule that rises, says one thing, and leaves.
  let toastEl, toastT;
  function toast(msg) {
    if (!toastEl) {
      toastEl = document.createElement('div'); toastEl.className = 'fx-toast'; toastEl.setAttribute('role', 'status'); toastEl.setAttribute('aria-live', 'polite');
      document.body.append(toastEl);
    }
    toastEl.innerHTML = `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg><span></span>`;
    toastEl.querySelector('span').textContent = msg;
    toastEl.classList.remove('on'); void toastEl.offsetWidth; toastEl.classList.add('on');
    clearTimeout(toastT); toastT = setTimeout(() => toastEl.classList.remove('on'), 1900);
  }

  async function copy(text) {
    let ok = false;
    try { await navigator.clipboard.writeText(text); ok = true; } catch (e) {
      const t = document.createElement('textarea'); t.value = text; t.setAttribute('readonly', ''); t.style.cssText = 'position:fixed;opacity:0';
      document.body.append(t); t.select(); try { ok = document.execCommand('copy'); } catch (e2) { ok = false; } t.remove();
    }
    toast(ok ? 'Summary copied' : 'Copy failed: select the text instead');
    return ok;
  }

  // Sheet: a bottom sheet on phones, a centred card on wide screens. Drag it down to dismiss;
  // a flick is enough. Esc, the close button and the dimmed area close it too.
  const Sheet = (() => {
    let dlg, panel, body, titleEl, opener, onClose;
    let drag = null;
    function build() {
      dlg = document.createElement('dialog'); dlg.className = 'fx-sheet'; dlg.setAttribute('aria-labelledby', 'fxSheetTitle');
      dlg.innerHTML = `<div class="fx-panel"><div class="fx-grab" aria-hidden="true"><i></i></div><header class="fx-head"><h2 id="fxSheetTitle"></h2><button type="button" class="fx-x" aria-label="Close"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 7l10 10M17 7L7 17"/></svg></button></header><div class="fx-body"></div></div>`;
      document.body.append(dlg);
      panel = dlg.querySelector('.fx-panel'); body = dlg.querySelector('.fx-body'); titleEl = dlg.querySelector('#fxSheetTitle');
      dlg.querySelector('.fx-x').addEventListener('click', () => close());
      dlg.addEventListener('cancel', e => { e.preventDefault(); close(); });
      dlg.addEventListener('click', e => { if (e.target === dlg) close(); });
      panel.addEventListener('pointerdown', down);
    }
    const wide = () => matchMedia('(min-width: 760px)').matches;
    function open(title, html, from) {
      if (!dlg) build();
      opener = from || document.activeElement;
      titleEl.textContent = title; body.innerHTML = html; body.scrollTop = 0;
      panel.style.transform = ''; panel.style.transition = '';
      dlg.showModal();
      document.documentElement.classList.add('fx-sheet-on');
      requestAnimationFrame(() => requestAnimationFrame(() => dlg.classList.add('open')));
      return body;
    }
    function close(fromY) {
      if (!dlg || !dlg.open || dlg.classList.contains('closing')) return;
      dlg.classList.add('closing'); dlg.classList.remove('open');
      document.documentElement.classList.remove('fx-sheet-on');
      if (fromY != null) { panel.style.transition = 'transform 260ms cubic-bezier(.32,.72,0,1)'; panel.style.transform = wide() ? 'translateY(24px) scale(.96)' : 'translateY(100%)'; }
      const done = () => { dlg.classList.remove('closing'); panel.style.transform = ''; panel.style.transition = ''; dlg.close(); if (opener && opener.focus) opener.focus({preventScroll: true}); if (onClose) onClose(); };
      if (reduce()) done(); else setTimeout(done, 280);
    }
    // drag to dismiss, 1:1 with the finger, rubber-banded upwards, velocity decides
    function down(e) {
      if (wide() || e.button > 0) return;
      const inBody = e.target.closest('.fx-body');
      if (inBody && body.scrollTop > 0) return;
      if (e.target.closest('button, a, input, label, select, textarea') && !e.target.closest('.fx-head')) {
        if (!inBody) return;
      }
      drag = {y0: e.clientY, y: e.clientY, t: e.timeStamp, v: 0, on: false, id: e.pointerId, inBody: !!inBody};
      panel.addEventListener('pointermove', move);
      panel.addEventListener('pointerup', up);
      panel.addEventListener('pointercancel', up);
    }
    function move(e) {
      if (!drag || e.pointerId !== drag.id) return;
      const dy = e.clientY - drag.y0;
      if (!drag.on) {
        if (Math.abs(dy) < 8) return;
        if (drag.inBody && dy < 0) { cleanup(); return; } // scrolling up inside the body: let it scroll
        drag.on = true; panel.setPointerCapture(e.pointerId); panel.style.transition = 'none'; dlg.classList.add('dragging');
      }
      const dt = Math.max(1, e.timeStamp - drag.t);
      drag.v = 0.8 * ((e.clientY - drag.y) / dt) + 0.2 * drag.v; drag.y = e.clientY; drag.t = e.timeStamp;
      const off = dy >= 0 ? dy : -(Math.abs(dy) * 60) / (60 + Math.abs(dy)); // resist past the top
      panel.style.transform = `translateY(${off}px)`;
      const p = Math.max(0, Math.min(1, dy / panel.offsetHeight));
      dlg.style.setProperty('--fx-drag', String(1 - p));
      e.preventDefault();
    }
    function up() {
      if (!drag) return;
      const d = drag; cleanup();
      if (!d.on) return;
      dlg.classList.remove('dragging'); dlg.style.removeProperty('--fx-drag');
      const dy = d.y - d.y0;
      if (dy > panel.offsetHeight * 0.3 || d.v > 0.45) close(dy);
      else { panel.style.transition = 'transform 520ms var(--spring-sheet, cubic-bezier(.32,.72,0,1))'; panel.style.transform = 'translateY(0)'; }
    }
    function cleanup() {
      panel.removeEventListener('pointermove', move); panel.removeEventListener('pointerup', up); panel.removeEventListener('pointercancel', up);
      drag = null;
    }
    return {open, close, set onClose(f) { onClose = f; }, get body() { return body; }};
  })();

  return {roll, swap, segs, toast, copy, Sheet, reduce};
})();
