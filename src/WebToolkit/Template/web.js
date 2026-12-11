/*
 * web.js - Web Toolkit for FutureBasic: the browser's half
 *
 * The page is built by FutureBasic. This script sends what the user does to the FB app, asynchronously (AJAX:
 * fetch, JSON), and applies the changes the app answers with - in place, without reloading the page. Events are sent
 * one at a time, in the order they happened, so the FB code sees them as the user made them; the page stays usable
 * meanwhile. Every event carries the values of the page's fields, so FB always reads what the user sees.
 *
 * The page's lifecycle (Web Events.incl): shown (the FB app's answer to the page request), hidden / visible (tab or
 * window switched), leaving (closed or left), and a keep-alive while the page is visible. A page with unsaved changes
 * in a bound form asks before it is left, unless the form saves itself.
 *
 * A table's edited cells (a column with an "input": Web Render.incl) send "edited" when a cell's value changes (Return
 * or leaving the cell): { row, column, value }; the table is marked as having unsaved changes until FB redraws it.
 *
 * Nothing here builds HTML from what a user typed: the server escapes every text, and this script sets text with
 * textContent. No framework, no inline script (the page's Content-Security-Policy allows only this file).
 *
 * The phone's services (WebNativeButton in Web Widgets.incl; docs/design/iOS Design.md): a button with
 * data-fb-native asks for its service - in the iOS shell through window.webkit.messageHandlers.imagery, which the
 * shell answers by calling ImageryNative.done( id, result ); in a browser, location and photo use what the browser has.
 * The answer goes to the FB app as the button's "captured" event (JSON text), or "failed" with the reason.
 *
 * MIT License. Copyright (c) 2026 Imagery Business Systems, LLC. See LICENSE.
 */
(function () {
  'use strict';

  const meta = (name) => (document.querySelector('meta[name="' + name + '"]') || {}).content || '';
  const token = meta('fb-token');
  const base = meta('fb-base') || '/';
  const eventURL = base + 'fbweb/event';
  const TYPING_PAUSE = 400;          // ms after the last key before "typed" is sent
  const KEEP_ALIVE = 4 * 60 * 1000;  // while the page is visible
  const BUSY_AFTER = 250;            // ms before the busy bar shows

  let queue = Promise.resolve();
  let pending = 0;
  let busyTimer = null;
  let expired = false;
  const typingTimers = new Map();

  const widgetOf = (el) => (el && el.closest ? el.closest('[data-fb-id]') : null);
  const byId = (id) => document.querySelector('[data-fb-id="' + CSS.escape(id) + '"]');
  const listens = (w, name) => !!w && (' ' + (w.getAttribute('data-fb-events') || '') + ' ').includes(' ' + name + ' ');
  const inputOf = (w) => (w.hasAttribute('data-fb-input') ? w : w.querySelector('[data-fb-input]'));

  // the values of every field on the page: { widgetId: value }
  function values() {
    const out = {};
    document.querySelectorAll('[data-fb-input]').forEach((el) => {
      const w = widgetOf(el);
      if (!w || el.tagName === 'BUTTON') return;
      const id = w.getAttribute('data-fb-id');
      if (el.hasAttribute('data-fb-radio')) {
        const on = el.querySelector('input[type=radio]:checked');
        out[id] = on ? on.value : '';
      } else if (el.type === 'checkbox') {
        out[id] = el.checked;
      } else {
        out[id] = el.value;
      }
    });
    return out;
  }

  function busy(on) {
    pending += on ? 1 : -1;
    if (pending > 0 && !busyTimer) {
      busyTimer = setTimeout(() => document.documentElement.classList.add('fb-is-busy'), BUSY_AFTER);
    } else if (pending <= 0) {
      pending = 0;
      clearTimeout(busyTimer);
      busyTimer = null;
      document.documentElement.classList.remove('fb-is-busy');
    }
  }

  function banner(text, role) {
    let b = document.querySelector('.fb-banner');
    if (!b) {
      b = document.createElement('div');
      b.className = 'fb-banner';
      b.setAttribute('role', 'status');
      document.body.appendChild(b);
    }
    b.textContent = text;
    b.className = 'fb-banner alert alert-' + (role || 'info');
    b.hidden = !text;
  }

  function sessionEnded() {
    if (expired) return;
    expired = true;
    banner('This page has been idle too long and starts again.', 'warning');
    setTimeout(() => window.location.reload(), 1500);
  }

  // one event, after those before it; answers with the FB app's updates applied
  function send(widget, event, value) {
    const body = JSON.stringify({ token, widget, event, value: value == null ? '' : String(value), values: values() });
    busy(true);
    queue = queue.then(() =>
      fetch(eventURL, { method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/json' }, body })
        .then((r) => {
          if (!r.ok) throw new Error('HTTP ' + r.status);
          return r.json();
        })
        .then((answer) => {
          banner('');
          if (answer.expired) sessionEnded();
          else apply(answer.updates || []);
        })
        .catch(() => banner('The server did not answer. Check the connection and try again.', 'danger'))
        .finally(() => busy(false)));
    return queue;
  }
  window.fbSend = send;   // for an app's own script, if it has one

  // the lifecycle's last word: the browser does not wait for an answer
  function sendLast(event) {
    const body = JSON.stringify({ token, widget: 'page', event, value: '', values: values() });
    const blob = new Blob([body], { type: 'application/json' });
    if (!(navigator.sendBeacon && navigator.sendBeacon(eventURL, blob))) {
      fetch(eventURL, { method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/json' }, body, keepalive: true }).catch(() => {});
    }
  }

  function fromHTML(html) {
    const t = document.createElement('template');
    t.innerHTML = html;
    return t.content;
  }

  function setText(w, text) {
    if (w.classList.contains('alert')) {
      w.textContent = text;
      w.classList.toggle('fb-empty', !text);
    } else if (w.matches('.fb-field, .fb-check, .fb-radio')) {
      const label = w.querySelector('label, legend');
      if (label) label.textContent = text;
    } else {
      w.textContent = text;
    }
  }

  function setValue(w, value) {
    const el = inputOf(w);
    if (!el) return;
    if (el.hasAttribute('data-fb-radio')) {
      el.querySelectorAll('input[type=radio]').forEach((r) => { r.checked = r.value === value; });
    } else if (el !== document.activeElement || el.value !== value) {
      el.value = value;
    }
  }

  function setEnabled(w, on) {
    const targets = w.matches('button, input, select, textarea') ? [w] : w.querySelectorAll('button, input, select, textarea');
    targets.forEach((el) => { el.disabled = !on; });
    w.classList.toggle('fb-disabled', !on);
  }

  function apply(updates) {
    for (const u of updates) {
      if (u.op === 'navigate') { window.location.assign(u.value); continue; }
      if (u.op === 'theme') {
        if (u.value) document.documentElement.setAttribute('data-fb-theme', u.value);
        else document.documentElement.removeAttribute('data-fb-theme');
        continue;
      }
      if (u.op === 'append') {
        const parent = byId(u.parent);
        if (parent && u.html && !byId(u.id)) {
          const box = parent.matches('.fb-field, .fb-table, .fb-list') ? parent.parentNode : parent;
          box.appendChild(fromHTML(u.html));
        }
        continue;
      }
      const w = byId(u.id);
      if (!w) continue;
      switch (u.op) {
        case 'text': setText(w, u.value == null ? '' : String(u.value)); break;
        case 'value': setValue(w, u.value == null ? '' : String(u.value)); break;
        case 'checked': { const el = inputOf(w); if (el) el.checked = !!u.value; break; }
        case 'enabled': setEnabled(w, !!u.value); break;
        case 'visible': w.hidden = !u.value; break;
        case 'dirty': w.toggleAttribute('data-fb-dirty', !!u.value); break;
        case 'remove': w.remove(); break;
        case 'focus': { const el = inputOf(w) || w; el.focus(); break; }
        case 'redraw': {
          if (!u.html) break;
          const focusedId = document.activeElement && document.activeElement.id;
          w.replaceWith(fromHTML(u.html));
          if (focusedId) { const again = document.getElementById(focusedId); if (again) again.focus(); }
          break;
        }
      }
    }
  }

  // a bound form shows its unsaved changes at once (the FB app learns of them with the next event)
  function edited(el) {
    const form = el.closest('[data-fb-bound]');
    if (form) form.setAttribute('data-fb-dirty', '');
  }

  // --- the phone's services ---

  const PHOTO_SIZE = 1280;           // a photo's long side, in pixels (an event carries at most 1 MB)
  const waiting = new Map();
  let nextRequest = 1;
  const inShell = () => !!(window.webkit && window.webkit.messageHandlers && window.webkit.messageHandlers.imagery);

  function onlyInApp() { return Promise.reject(new Error('Only in the app')); }

  // a photo from the browser's own picker (the camera on a phone), scaled down and sent as JPEG
  function browserPhoto() {
    return new Promise((resolve, reject) => {
      const input = document.createElement('input');
      input.type = 'file';
      input.accept = 'image/*';
      input.setAttribute('capture', 'environment');
      input.addEventListener('cancel', () => reject(new Error('No photo was taken.')));
      input.addEventListener('change', () => {
        const file = input.files && input.files[0];
        if (!file) { reject(new Error('No photo was taken.')); return; }
        // decoded in memory: no blob: or data: URL, which the page's Content-Security-Policy would refuse
        createImageBitmap(file).then((bitmap) => {
          const scale = Math.min(1, PHOTO_SIZE / Math.max(bitmap.width, bitmap.height));
          const canvas = document.createElement('canvas');
          canvas.width = Math.round(bitmap.width * scale);
          canvas.height = Math.round(bitmap.height * scale);
          canvas.getContext('2d').drawImage(bitmap, 0, 0, canvas.width, canvas.height);
          bitmap.close();
          const jpeg = canvas.toDataURL('image/jpeg', 0.8).split(',')[1];
          resolve({ jpeg, width: canvas.width, height: canvas.height, type: 'image/jpeg' });
        }).catch(() => reject(new Error('The photo could not be read.')));
      });
      input.click();
    });
  }

  function browserService(service) {
    switch (service) {
      case 'location':
        if (!navigator.geolocation) return Promise.reject(new Error('This browser cannot tell where it is.'));
        return new Promise((resolve, reject) => navigator.geolocation.getCurrentPosition(
          (p) => resolve({ latitude: p.coords.latitude, longitude: p.coords.longitude, accuracy: p.coords.accuracy }),
          (err) => reject(new Error(err.code === 1 ? 'The location was not allowed.' : 'The location could not be found.')),
          { enableHighAccuracy: true, timeout: 15000, maximumAge: 0 }));
      case 'photo':
        return browserPhoto();
      case 'share':
        if (!navigator.share) return onlyInApp();
        return navigator.share({ title: document.title, url: window.location.href }).then(() => ({ ok: true }));
      case 'haptic':
        if (navigator.vibrate) navigator.vibrate(15);
        return Promise.resolve({});
      default:
        return onlyInApp();
    }
  }

  // ask the phone (the shell) or the browser for a service; a promise of the answer
  function request(service, args) {
    if (!inShell()) return browserService(service);
    return new Promise((resolve, reject) => {
      const id = nextRequest++;
      waiting.set(id, { resolve, reject });
      window.webkit.messageHandlers.imagery.postMessage({ id, service, args: args || {} });
    });
  }

  // the shell's answer: { ok: true, value: {...} } or { ok: false, error: "..." }
  function done(id, result) {
    const w = waiting.get(id);
    if (!w) return;
    waiting.delete(id);
    if (result && result.ok) w.resolve(result.value || {});
    else w.reject(new Error((result && result.error) || 'The phone did not answer.'));
  }
  window.ImageryNative = Object.freeze({ inShell, request, done });

  function nativeClick(button) {
    const id = button.getAttribute('data-fb-id');
    const service = button.getAttribute('data-fb-native');
    button.classList.add('fb-waiting');
    request(service, {})
      .then((value) => { if (listens(button, 'captured')) send(id, 'captured', JSON.stringify(value)); })
      .catch((err) => { if (listens(button, 'failed')) send(id, 'failed', err.message || String(err)); })
      .finally(() => button.classList.remove('fb-waiting'));
  }

  // --- what the user does ---

  document.addEventListener('click', (e) => {
    const nativeButton = e.target.closest('[data-fb-native]');
    if (nativeButton && !nativeButton.disabled) { nativeClick(nativeButton); return; }
    // a cell's link button: "linked" with { row, column } (the row on the page shown, the column's key) - another page
    const linkButton = e.target.closest('[data-fb-link]');
    if (linkButton) {
      const linkRow = linkButton.closest('[data-fb-row]');
      const lw = widgetOf(linkButton);
      if (linkRow && lw && listens(lw, 'linked')) send(lw.getAttribute('data-fb-id'), 'linked', JSON.stringify({ row: Number(linkRow.getAttribute('data-fb-row')), column: linkButton.getAttribute('data-fb-link'), value: '' }));
      return;
    }
    const row = e.target.closest('[data-fb-row]');
    if (row) {
      // a click in an edited cell chooses its row once (typing in the row chosen sends nothing until the change)
      if (!e.target.hasAttribute('data-fb-cell') || row.getAttribute('aria-selected') !== 'true') chooseRow(row);
      return;
    }
    const w = widgetOf(e.target);
    if (!w) return;
    if (w.tagName === 'A' && w.getAttribute('href') === '#') e.preventDefault();
    if (w.matches('button') || w.tagName === 'A' || listens(w, 'clicked')) {
      if (listens(w, 'clicked')) send(w.getAttribute('data-fb-id'), 'clicked', '');
    }
  });

  function chooseRow(row) {
    const w = widgetOf(row);
    if (!w) return;
    w.querySelectorAll('[data-fb-row]').forEach((r) => {
      const on = r === row;
      r.classList.toggle(r.tagName === 'TR' ? 'table-active' : 'active', on);
      if (on) r.setAttribute('aria-selected', 'true'); else r.removeAttribute('aria-selected');
    });
    send(w.getAttribute('data-fb-id'), 'selected', row.getAttribute('data-fb-row'));
  }

  document.addEventListener('keydown', (e) => {
    if (e.key !== 'Enter') return;
    if (e.target.hasAttribute && e.target.hasAttribute('data-fb-cell')) { e.preventDefault(); e.target.blur(); return; }   // Return ends the cell: its change is sent
    const row = e.target.closest && e.target.closest('[data-fb-row]');
    if (row) { e.preventDefault(); chooseRow(row); return; }
    const w = widgetOf(e.target);
    if (w && e.target.tagName === 'INPUT' && listens(w, 'entered')) {
      e.preventDefault();
      send(w.getAttribute('data-fb-id'), 'entered', e.target.value);
    }
  });

  // an edited cell of a table: "edited" with { row, column, value } (the row on the page shown, the column's key)
  function cellEdited(cell) {
    const w = widgetOf(cell);
    const row = cell.closest('[data-fb-row]');
    if (!w || !row) return;
    w.setAttribute('data-fb-dirty', '');
    if (!listens(w, 'edited')) return;
    const value = cell.type === 'checkbox' ? (cell.checked ? '1' : '0') : cell.value;
    send(w.getAttribute('data-fb-id'), 'edited', JSON.stringify({ row: Number(row.getAttribute('data-fb-row')), column: cell.getAttribute('data-fb-cell'), value }));
  }

  document.addEventListener('input', (e) => {
    if (e.target.hasAttribute && e.target.hasAttribute('data-fb-cell')) return;
    edited(e.target);
    const w = widgetOf(e.target);
    if (!w || !listens(w, 'typed')) return;
    const id = w.getAttribute('data-fb-id');
    clearTimeout(typingTimers.get(id));
    typingTimers.set(id, setTimeout(() => send(id, 'typed', e.target.value), TYPING_PAUSE));
  });

  document.addEventListener('change', (e) => {
    if (e.target.hasAttribute && e.target.hasAttribute('data-fb-cell')) { cellEdited(e.target); return; }
    edited(e.target);
    const w = widgetOf(e.target);
    if (!w || !listens(w, 'changed')) return;
    const v = e.target.type === 'checkbox' ? e.target.checked : e.target.value;
    send(w.getAttribute('data-fb-id'), 'changed', v);
  });

  document.addEventListener('submit', (e) => {
    e.preventDefault();
    const w = widgetOf(e.target);
    if (w && listens(w, 'submitted')) send(w.getAttribute('data-fb-id'), 'submitted', '');
  });

  // --- the page's lifecycle ---

  let keepAlive = null;
  function startKeepAlive() {
    clearInterval(keepAlive);
    keepAlive = setInterval(() => send('page', 'alive', ''), KEEP_ALIVE);
  }

  document.addEventListener('visibilitychange', () => {
    if (expired) return;
    if (document.visibilityState === 'hidden') {
      clearInterval(keepAlive);
      sendLast('hidden');
    } else {
      startKeepAlive();
      send('page', 'visible', '');
    }
  });

  window.addEventListener('pagehide', () => { if (!expired) sendLast('leaving'); });

  // unsaved changes in a form that does not save itself: the browser asks before the page is left
  window.addEventListener('beforeunload', (e) => {
    if (!expired && document.querySelector('[data-fb-bound][data-fb-dirty]:not([data-fb-autosave]), .fb-table[data-fb-dirty]')) {
      e.preventDefault();
      e.returnValue = '';
    }
  });

  startKeepAlive();
})();
