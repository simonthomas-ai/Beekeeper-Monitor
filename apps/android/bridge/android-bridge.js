// SPDX-License-Identifier: GPL-3.0-or-later
// SPDX-FileCopyrightText: 2026 Beekeeper3000-Mitwirkende
// Brücke zwischen der PWA und der Android-Hülle. Wird von der App als erstes Skript in jede Seite eingefügt.
// Der Android-WebView kennt weder Web-Benachrichtigungen (Notification) noch Dateidownloads aus Blob-Adressen –
// beides ersetzt diese Datei durch Aufrufe an das native Objekt `BeekeeperAndroid`.
// Ohne dieses native Objekt (z. B. in einem normalen Browser) tut die Datei nichts.
(function () {
  'use strict';
  var native = window.BeekeeperAndroid;
  if (!native || window.__beekeeperBridge) { return; }
  window.__beekeeperBridge = true;

  var pending = {};
  var counter = 0;
  window.__bmResolve = function (id, value) {
    var resolve = pending[id];
    if (resolve) { delete pending[id]; resolve(String(value)); }
  };
  function newId() { counter += 1; return 'r' + counter.toString(36) + Math.floor(Math.random() * 1e9).toString(36); }

  // ── Systembenachrichtigungen ───────────────────────────────────────────────
  if (!('Notification' in window)) {
    var BeekeeperNotification = function (title, options) {
      options = options || {};
      native.notify(String(title), String(options.body || ''), String(options.tag || ''));
    };
    Object.defineProperty(BeekeeperNotification, 'permission', { get: function () { return String(native.notificationPermission()); } });
    BeekeeperNotification.maxActions = 0;
    BeekeeperNotification.requestPermission = function (callback) {
      return new Promise(function (resolve) {
        var id = newId();
        pending[id] = function (value) { if (typeof callback === 'function') { try { callback(value); } catch (e) { /* ignorieren */ } } resolve(value); };
        native.requestNotificationPermission(id);
      });
    };
    window.Notification = BeekeeperNotification;
  }

  // ── Downloads (Blob-Adressen) ──────────────────────────────────────────────
  var blobs = new Map();
  var originalCreate = URL.createObjectURL.bind(URL);
  var originalRevoke = URL.revokeObjectURL.bind(URL);
  URL.createObjectURL = function (object) {
    var url = originalCreate(object);
    if (typeof Blob !== 'undefined' && object instanceof Blob) { blobs.set(url, object); }
    return url;
  };
  URL.revokeObjectURL = function (url) { originalRevoke(url); };

  var CHUNK = 3 * 128 * 1024; // durch 3 teilbar: Base64-Stücke lassen sich ohne Auffüllzeichen aneinanderreihen
  function readSlice(blob, start) {
    return new Promise(function (resolve, reject) {
      var reader = new FileReader();
      reader.onerror = function () { reject(reader.error || new Error('Lesefehler')); };
      reader.onload = function () {
        var text = String(reader.result);
        resolve(text.slice(text.indexOf(',') + 1));
      };
      reader.readAsDataURL(blob.slice(start, Math.min(start + CHUNK, blob.size)));
    });
  }
  function sendBlob(blob, name) {
    if (String(native.saveBegin(String(name), String(blob.type || 'application/octet-stream'))) !== 'ok') { return Promise.resolve(false); }
    var chain = Promise.resolve();
    var offset;
    for (offset = 0; offset < blob.size; offset += CHUNK) {
      (function (start) {
        chain = chain.then(function () { return readSlice(blob, start); }).then(function (base64) {
          if (String(native.saveChunk(base64)) !== 'ok') { throw new Error('Speichern abgebrochen'); }
        });
      })(offset);
    }
    return chain.then(function () { return String(native.saveEnd()) === 'ok'; }, function () { native.saveAbort(); return false; });
  }
  function downloadTarget(anchor) {
    if (!anchor || !anchor.hasAttribute || !anchor.hasAttribute('download')) { return null; }
    var href = anchor.href;
    return /^blob:/.test(href) && blobs.has(href) ? blobs.get(href) : null;
  }
  var originalClick = HTMLAnchorElement.prototype.click;
  HTMLAnchorElement.prototype.click = function () {
    var blob = downloadTarget(this);
    if (blob) { sendBlob(blob, this.getAttribute('download') || 'download'); return; }
    return originalClick.apply(this, arguments);
  };
  document.addEventListener('click', function (event) {
    var node = event.target;
    while (node && node.nodeType === 1 && node.tagName !== 'A') { node = node.parentNode; }
    var blob = downloadTarget(node);
    if (blob) { event.preventDefault(); sendBlob(blob, node.getAttribute('download') || 'download'); }
  }, true);

  // ── Service Worker ─────────────────────────────────────────────────────────
  // Die Android-Hülle liefert alles aus dem Gerät aus (kein Netz nötig) und die Inhaltsrichtlinie schließt Worker aus. Ein Registrierungsversuch
  // wäre nutzlos und würde nur einen Fehler ins Protokoll schreiben; die Seite fängt die Ablehnung wie bisher ab.
  if (navigator.serviceWorker && typeof navigator.serviceWorker.register === 'function') {
    try {
      navigator.serviceWorker.register = function () {
        return Promise.reject(new DOMException('Service Worker sind in der Android-App abgeschaltet.', 'NotSupportedError'));
      };
    } catch (e) { /* nicht überschreibbar: der Versuch scheitert dann an der Inhaltsrichtlinie */ }
  }

  window.BeekeeperPlatform = Object.freeze({ platform: 'android', info: function () { return String(native.info()); } });
})();
