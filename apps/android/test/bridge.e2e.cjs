// SPDX-License-Identifier: GPL-3.0-or-later
// SPDX-FileCopyrightText: 2026 Beekeeper3000-Mitwirkende
'use strict';
// Browser-Test der Android-Brücke gegen die ECHTE Auslieferung der App:
//   * Der echte AssetServer (Java) liefert die echte PWA-Nutzlast samt echter bridge/android-bridge.js (TESTSTAND-Server nur als HTTP-Hülle).
//   * Ein echtes Chromium führt die PWA aus. Nur das native Android-Objekt `BeekeeperAndroid` ist eine TESTATTRAPPE (init script),
//     weil es auf einem Rechner ohne Android nicht existiert. Sie hält fest, was die Seite an Android übergibt.
//   * `Notification` wird vor dem Start gelöscht, wie es im Android-WebView ist (dort gibt es keine Web-Benachrichtigungen).
// NICHT getestet (nur auf einem Gerät möglich): die Java-Klassen MainActivity, Notifier, PhotoProvider.
// Aufruf: BM_ANDROID_CLASSES=<Klassenordner> BM_PAYLOAD=<Nutzlast> node test/bridge.e2e.cjs   (NODE_PATH muss Playwright enthalten)
const { spawn } = require('node:child_process');
const crypto = require('node:crypto');
const fs = require('node:fs');
const path = require('node:path');
const { chromium } = require('playwright');

const ROOT = path.resolve(__dirname, '..');
const CLASSES = process.env.BM_ANDROID_CLASSES;
const PAYLOAD = process.env.BM_PAYLOAD || path.resolve(ROOT, '..', 'desktop', 'payload');
const BRIDGE = path.join(ROOT, 'bridge', 'android-bridge.js');
if (!CLASSES) { console.error('BM_ANDROID_CLASSES fehlt'); process.exit(2); }

const results = [];
const only = process.argv[2] || '';
function test(name, fn) { if (!only || name.includes(only)) results.push({ name, fn }); }
function assert(condition, message) { if (!condition) throw new Error(`Behauptung verletzt: ${message}`); }
function equal(actual, expected, message) {
  if (JSON.stringify(actual) !== JSON.stringify(expected)) {
    throw new Error(`${message}: erwartet ${JSON.stringify(expected)}, erhalten ${JSON.stringify(actual)}`);
  }
}

let server; let base; let browser;

function startServer() {
  return new Promise((resolve, reject) => {
    server = spawn('java', ['-Dstdout.encoding=UTF-8', '-cp', CLASSES, 'app.beekeeper3000.monitor.HttpHarness', PAYLOAD, BRIDGE, '0'],
      { env: { ...process.env, JAVA_TOOL_OPTIONS: '' }, stdio: ['ignore', 'pipe', 'inherit'] });
    let buffer = '';
    server.stdout.on('data', chunk => {
      buffer += chunk.toString();
      const match = /BEREIT (\d+)/.exec(buffer);
      if (match) { base = `http://127.0.0.1:${match[1]}`; resolve(); }
    });
    server.on('exit', code => reject(new Error(`Teststand-Server beendet (${code})`)));
    setTimeout(() => reject(new Error('Teststand-Server startet nicht')), 20000);
  });
}

// TESTATTRAPPE des nativen Android-Objekts (läuft vor allen Seitenskripten)
function nativeStub() {
  const calls = [];
  const saved = [];
  let current = null;
  let permission = 'default';
  window.__nativeCalls = calls;
  window.__saved = saved;
  window.__native = { refuseSave: false };
  window.BeekeeperAndroid = {
    notificationPermission() { return permission; },
    requestNotificationPermission(id) {
      calls.push(['requestNotificationPermission']);
      setTimeout(() => { permission = 'granted'; window.__bmResolve(id, 'granted'); }, 20);
    },
    notify(title, body, tag) { calls.push(['notify', title, body, tag]); },
    saveBegin(name, mime) {
      calls.push(['saveBegin', name, mime]);
      if (window.__native.refuseSave) { return 'error'; }
      current = { name, mime, parts: [], lengths: [] };
      return 'ok';
    },
    saveChunk(base64) {
      if (!current || !/^[A-Za-z0-9+/]*={0,2}$/.test(base64) || base64.length % 4 !== 0) { return 'error'; }
      const bin = atob(base64);
      const bytes = new Uint8Array(bin.length);
      for (let i = 0; i < bin.length; i += 1) { bytes[i] = bin.charCodeAt(i); }
      current.parts.push(bytes);
      current.lengths.push(base64.length);
      calls.push(['saveChunk']);
      return 'ok';
    },
    saveEnd() {
      if (!current) { return 'error'; }
      const total = current.parts.reduce((sum, part) => sum + part.length, 0);
      const all = new Uint8Array(total);
      let offset = 0;
      for (const part of current.parts) { all.set(part, offset); offset += part.length; }
      saved.push({ name: current.name, mime: current.mime, bytes: Array.from(all.length > 2e6 ? [] : all), size: total, chunks: current.parts.length,
        lengths: current.lengths, hash: null, _all: all });
      calls.push(['saveEnd']);
      current = null;
      return 'ok';
    },
    saveAbort() { calls.push(['saveAbort']); current = null; },
    info() { return JSON.stringify({ platform: 'android', teststand: true }); },
  };
  delete window.Notification;
}

async function openAndroid(options = {}) {
  const context = await browser.newContext({ acceptDownloads: true, viewport: { width: 420, height: 900 }, ...options });
  await context.addInitScript(nativeStub);
  const page = await context.newPage();
  const problems = [];
  const downloads = [];
  page.on('console', m => { if (['error', 'warning'].includes(m.type())) problems.push(`${m.type()}: ${m.text()}`); });
  page.on('pageerror', e => problems.push(`pageerror: ${e.message}`));
  page.on('download', d => downloads.push(d.suggestedFilename()));
  await page.goto(`${base}/`);
  await page.waitForFunction(() => window.BeekeeperLiveMedia && window.BeekeeperLiveMedia.ready === true && window.BeekeeperAlerts);
  return { context, page, problems, downloads };
}

async function savedFile(page, index = 0, timeout = 10000) {
  await page.waitForFunction(i => window.__saved.length > i, index, { timeout });
  return page.evaluate(i => {
    const entry = window.__saved[i];
    return { name: entry.name, mime: entry.mime, size: entry.size, chunks: entry.chunks, lengths: entry.lengths, bytes: entry.bytes };
  }, index);
}

async function saveObservation(page, note) {
  await page.getByLabel('Eigene Beobachtung').fill(note);
  await page.getByRole('button', { name: 'Auf diesem Gerät speichern' }).click();
  await page.locator('#status').getByText('lokal gespeichert').waitFor();
}

// ───────────────────────────── Tests ─────────────────────────────

test('Auslieferung: Brücke ist erstes Skript, Sicherheits-Kopfzeilen sind gesetzt, Brücke aktiv', async () => {
  const { context, page, problems } = await openAndroid();
  try {
    equal(await page.evaluate(() => document.head.querySelector('script').getAttribute('src')), '/android-bridge.js', 'erstes Skript im Kopf');
    equal(await page.evaluate(() => window.__beekeeperBridge === true && window.BeekeeperPlatform.platform), 'android', 'Brücke aktiv');
    const csp = await page.evaluate(async () => (await fetch('./index.html')).headers.get('content-security-policy'));
    const desktopCsp = require(path.resolve(ROOT, '..', 'desktop', 'lib', 'security.js')).CSP;
    equal(csp, desktopCsp, 'Android-CSP ist identisch mit der Desktop-CSP');
    equal(await page.evaluate(async () => (await fetch('./index.html')).headers.get('x-content-type-options')), 'nosniff', 'nosniff');
    equal(problems.filter(line => !/favicon/i.test(line)), [], 'Konsolenmeldungen');
  } finally { await context.close(); }
});

test('Service Worker: Registrierung wird sauber abgelehnt, ohne Fehler im Protokoll', async () => {
  const { context, page, problems } = await openAndroid();
  try {
    const outcome = await page.evaluate(() => navigator.serviceWorker.register('./sw.js').then(() => 'angenommen', error => error.name));
    equal(outcome, 'NotSupportedError', 'register()');
    await page.waitForTimeout(300);
    equal(problems, [], 'Konsolenmeldungen');
  } finally { await context.close(); }
});

test('Unterseiten bekommen die Brücke ebenfalls und laden ohne Fehler', async () => {
  const { context, page, problems } = await openAndroid();
  try {
    const manifest = await page.evaluate(async () => (await fetch('./payload-manifest.json')).json());
    const pages = manifest.files.map(file => file.path).filter(file => file.endsWith('.html'));
    assert(pages.length >= 5, `genug Seiten (${pages.length})`);
    for (const file of pages) {
      await page.goto(`${base}/${file}`);
      const state = await page.evaluate(() => ({ first: document.head.querySelector('script') && document.head.querySelector('script').getAttribute('src'),
        bridge: window.__beekeeperBridge === true, heading: (document.querySelector('h1') || {}).textContent }));
      equal(state.first, '/android-bridge.js', `${file}: erstes Skript`);
      assert(state.bridge && state.heading && state.heading.trim().length > 0, `${file}: Brücke aktiv und Überschrift vorhanden`);
    }
    equal(problems.filter(line => !/favicon/i.test(line)), [], 'Konsolenmeldungen beim Durchblättern');
  } finally { await context.close(); }
});

test('Benachrichtigungen: Ersatz für Notification, Berechtigung über Android, Test-Warnung geht an Android', async () => {
  const { context, page } = await openAndroid();
  try {
    equal(await page.evaluate(() => ({ type: typeof Notification, permission: Notification.permission })), { type: 'function', permission: 'default' },
      'Notification-Ersatz vor der Berechtigung');
    await page.locator('#alert-permission').click();
    await page.waitForFunction(() => Notification.permission === 'granted');
    equal(await page.evaluate(() => window.__nativeCalls.filter(c => c[0] === 'requestNotificationPermission').length), 1, 'Berechtigungsanfrage an Android');
    await page.locator('#alert-test').click();
    await page.locator('#alert-list li').first().getByText('TEST').waitFor();
    const notify = await page.evaluate(() => window.__nativeCalls.filter(c => c[0] === 'notify'));
    assert(notify.length >= 1, 'notify an Android übergeben');
    equal([notify[0][1], notify[0][2], notify[0][3]], ['Beekeeper Monitor – Test', 'TEST: So würde eine Warnung aussehen (kein echter Fund).', 'hornet-test'],
      'Titel, Text und Kennung der Test-Warnung');
  } finally { await context.close(); }
});

test('Benachrichtigungen: echtes Ereignis löst genau eine Android-Benachrichtigung aus', async () => {
  const { context, page } = await openAndroid();
  try {
    await page.locator('#alert-permission').click();
    await page.waitForFunction(() => Notification.permission === 'granted');
    await page.locator('#alert-enabled').check();
    await page.evaluate(() => {
      const now = new Date().toISOString();
      const row = { event_id: 'f'.repeat(64), received_at: now,
        event: { kind: 'camera_detection', device_id: 'yard_cam_north', timestamp: now, source: 'hornet3000', schema_version: 1,
          payload: { label: 'unverified_candidate:vespa_velutina', confidence: 1, verification_status: 'unverified', origin_event_id: 'camera-9' } } };
      window.BeekeeperAlerts.process([row]);
      window.BeekeeperAlerts.process([row]);
    });
    await page.waitForFunction(() => window.__nativeCalls.some(c => c[0] === 'notify'));
    await page.waitForTimeout(500); // die Seite meldet asynchron – hier sieht man auch eine zu späte zweite Meldung
    const notes = await page.evaluate(() => window.__nativeCalls.filter(c => c[0] === 'notify'));
    equal(notes.length, 1, 'Anzahl Android-Benachrichtigungen');
    equal(notes[0][1], 'Möglicher Hornissenfund (unbestätigt)', 'Titel nennt „unbestätigt“');
    assert(notes[0][2].includes('yard_cam_north'), 'Text nennt das Gerät');
  } finally { await context.close(); }
});

test('Export JSON: Datei geht Stück für Stück an Android, kein Browser-Download', async () => {
  const { context, page, downloads } = await openAndroid();
  try {
    const note = 'Echte Notiz für den Android-Export';
    await saveObservation(page, note);
    page.once('dialog', dialog => dialog.accept());
    await page.getByRole('button', { name: 'Als JSON exportieren' }).click();
    const file = await savedFile(page);
    equal(file.name, 'beekeeper-beobachtungen.json', 'Dateiname');
    equal(file.mime, 'application/json', 'MIME');
    const json = JSON.parse(Buffer.from(file.bytes).toString('utf8'));
    equal(json.format, 'beekeeper-monitor-v2', 'Format');
    equal(json.observations.map(o => o.note), [note], 'Notizen');
    await page.waitForTimeout(400);
    equal(downloads, [], 'Browser-Downloads');
  } finally { await context.close(); }
});

test('Export CSV (datensparsam) kommt vollständig an', async () => {
  const { context, page } = await openAndroid();
  try {
    await page.evaluate(async () => {
      const db = await new Promise((resolve, reject) => {
        const request = indexedDB.open('beekeeper-monitor-v2', 1);
        request.onsuccess = () => resolve(request.result); request.onerror = () => reject(request.error);
      });
      await new Promise((resolve, reject) => {
        const tx = db.transaction('observations', 'readwrite');
        tx.objectStore('observations').put({ id: 'android-privacy-1', at: '2026-11-21T08:00:00.000Z', type: 'Varroa', note: 'GEHEIM' });
        tx.oncomplete = () => { db.close(); resolve(); }; tx.onerror = () => reject(tx.error);
      });
    });
    page.once('dialog', dialog => dialog.accept());
    await page.getByRole('button', { name: 'Datensparsame Monatsübersicht (CSV)' }).click();
    const file = await savedFile(page);
    equal(file.name, 'beekeeper-monatsuebersicht-datensparsam.csv', 'Dateiname');
    const csv = Buffer.from(file.bytes).toString('utf8');
    assert(csv.includes('"2026-11";"Varroa";"1"') && !csv.includes('GEHEIM') && !csv.includes('android-privacy-1'), 'CSV-Inhalt');
  } finally { await context.close(); }
});

test('Große Datei (1 MB zufällig) kommt bitgenau in Stücken an', async () => {
  const { context, page, downloads } = await openAndroid();
  try {
    const expected = await page.evaluate(async () => {
      const bytes = new Uint8Array(1000003);
      for (let i = 0; i < bytes.length; i += 65536) { crypto.getRandomValues(bytes.subarray(i, Math.min(i + 65536, bytes.length))); }
      window.__expectedHash = Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256', bytes))).map(b => b.toString(16).padStart(2, '0')).join('');
      const url = URL.createObjectURL(new Blob([bytes], { type: 'application/zip' }));
      const a = document.createElement('a');
      a.href = url; a.download = 'feldaufnahmen.zip';
      a.click();
      return window.__expectedHash;
    });
    await page.waitForFunction(() => window.__saved.length === 1, null, { timeout: 15000 });
    const actual = await page.evaluate(async () => {
      const entry = window.__saved[0];
      const digest = Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256', entry._all))).map(b => b.toString(16).padStart(2, '0')).join('');
      return { size: entry.size, chunks: entry.chunks, lengths: entry.lengths, digest, name: entry.name, mime: entry.mime };
    });
    equal(actual.digest, expected, 'SHA-256 der empfangenen Bytes');
    equal(actual.size, 1000003, 'Größe');
    equal(actual.chunks, Math.ceil(1000003 / 393216), 'Anzahl Stücke');
    assert(actual.lengths.slice(0, -1).every(length => length === 524288), 'alle Stücke außer dem letzten sind 384 KiB (Base64: 524288 Zeichen)');
    equal([actual.name, actual.mime], ['feldaufnahmen.zip', 'application/zip'], 'Name und Typ');
    equal(downloads, [], 'Browser-Downloads');
  } finally { await context.close(); }
});

test('Echter Fingertipp auf einen Download-Link und a.click() lösen je genau einen Export aus', async () => {
  const { context, page } = await openAndroid();
  try {
    await page.evaluate(() => {
      const url = URL.createObjectURL(new Blob(['hallo'], { type: 'text/plain' }));
      const a = document.createElement('a');
      a.id = 'dl'; a.href = url; a.download = 'hallo.txt'; a.textContent = 'Test-Download'; a.style.cssText = 'display:block;padding:20px';
      document.body.prepend(a);
    });
    await page.locator('#dl').click();
    await page.waitForFunction(() => window.__saved.length === 1);
    await page.evaluate(() => document.getElementById('dl').click());
    await page.waitForFunction(() => window.__saved.length === 2);
    await page.waitForTimeout(300);
    equal(await page.evaluate(() => window.__nativeCalls.filter(c => c[0] === 'saveBegin').length), 2, 'saveBegin-Aufrufe');
    equal(await page.evaluate(() => window.__saved.map(s => String.fromCharCode(...s.bytes))), ['hallo', 'hallo'], 'Inhalt');
  } finally { await context.close(); }
});

test('Verweigert Android das Speichern, geht nichts verloren und die Seite bleibt benutzbar', async () => {
  const { context, page, downloads } = await openAndroid();
  try {
    await saveObservation(page, 'Eintrag bleibt trotz verweigertem Export');
    await page.evaluate(() => { window.__native.refuseSave = true; });
    page.once('dialog', dialog => dialog.accept());
    await page.getByRole('button', { name: 'Als JSON exportieren' }).click();
    await page.waitForFunction(() => window.__nativeCalls.some(c => c[0] === 'saveBegin'));
    await page.waitForTimeout(400);
    equal(await page.evaluate(() => window.__nativeCalls.filter(c => c[0] === 'saveChunk').length), 0, 'keine Stücke nach Ablehnung');
    equal(await page.evaluate(() => window.__saved.length), 0, 'nichts gespeichert');
    equal(downloads, [], 'Browser-Downloads');
    await page.locator('#entries').getByText('Eintrag bleibt trotz verweigertem Export').waitFor();
    await page.evaluate(() => { window.__native.refuseSave = false; });
    page.once('dialog', dialog => dialog.accept());
    await page.getByRole('button', { name: 'Als JSON exportieren' }).click();
    const file = await savedFile(page);
    assert(JSON.parse(Buffer.from(file.bytes).toString('utf8')).observations.length === 1, 'zweiter Versuch klappt');
  } finally { await context.close(); }
});

test('Gewöhnliche Links und Anker bleiben unverändert', async () => {
  const { context, page } = await openAndroid();
  try {
    await page.evaluate(() => {
      const a = document.createElement('a'); a.id = 'plain'; a.href = '#ziel'; a.textContent = 'Anker'; document.body.append(a);
      const target = document.createElement('div'); target.id = 'ziel'; document.body.append(target);
    });
    await page.evaluate(() => document.getElementById('plain').click());
    await page.waitForFunction(() => location.hash === '#ziel');
    equal(await page.evaluate(() => window.__nativeCalls.filter(c => c[0].startsWith('save')).length), 0, 'kein Export ausgelöst');
  } finally { await context.close(); }
});

test('PWA-Kernfunktionen laufen mit Brücke und Android-CSP: Speichern, Import, Löschen, Foto, Kamera, Mikrofon', async () => {
  const { context, page, problems } = await openAndroid();
  try {
    await saveObservation(page, 'Eintrag unter Android-Auslieferung');
    await page.reload();
    await page.locator('#entries').getByText('Eintrag unter Android-Auslieferung').waitFor();
    const backup = { format: 'beekeeper-monitor-v2', observations: [{ id: 'import-1', at: '2026-11-19T10:00:00.000Z', type: 'Varroa', note: 'Importiert' }] };
    await page.locator('#import').setInputFiles({ name: 'backup.json', mimeType: 'application/json', buffer: Buffer.from(JSON.stringify(backup)) });
    await page.locator('#status').getByText('1 Beobachtungen vollständig wiederhergestellt').waitFor();
    const png = Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR4nGP4z8DwHwAFAAH/q842iQAAAABJRU5ErkJggg==', 'base64');
    await page.getByLabel('Eigene Beobachtung').fill('Mit Foto');
    await page.locator('#photo').setInputFiles({ name: 'punkt.png', mimeType: 'image/png', buffer: png });
    await page.getByRole('button', { name: 'Auf diesem Gerät speichern' }).click();
    await page.locator('#entries').getByText('(Foto vorhanden)').waitFor();
    page.once('dialog', dialog => dialog.accept());
    await page.getByRole('button', { name: 'Beobachtung löschen: Varroa' }).click();
    await page.waitForFunction(() => !document.querySelector('#entries').textContent.includes('Importiert'));
    await page.locator('#start-camera').click();
    await page.locator('#live-media-status').getByText('Kamera-Vorschau aktiv').waitFor({ timeout: 15000 });
    await page.locator('#stop-media').click();
    await page.locator('#start-mic').click();
    await page.locator('#live-media-status').getByText('Mikrofon-Pegel aktiv').waitFor({ timeout: 15000 });
    await page.locator('#stop-media').click();
    equal(problems.filter(line => !/favicon/i.test(line)), [], 'Konsolenmeldungen');
  } finally { await context.close(); }
});

test('Inhaltsrichtlinie greift: kein Inline-Skript, kein eval, keine fremden Quellen', async () => {
  const { context, page } = await openAndroid();
  try {
    const outcome = await page.evaluate(async () => {
      const result = {};
      try { await fetch('https://example.org/'); result.remote = 'erreicht'; } catch (_) { result.remote = 'blockiert'; }
      window.__inline = false;
      const script = document.createElement('script'); script.textContent = 'window.__inline = true'; document.head.appendChild(script);
      result.inline = window.__inline ? 'ausgeführt' : 'blockiert';
      window.__evalRan = false;
      setTimeout('window.__evalRan = true', 0);
      await new Promise(resolve => setTimeout(resolve, 300));
      result.eval = window.__evalRan ? 'erlaubt' : 'blockiert';
      return result;
    });
    equal(outcome, { remote: 'blockiert', inline: 'blockiert', eval: 'blockiert' }, 'CSP-Wirkung');
  } finally { await context.close(); }
});

test('Auslieferung: Ausbruchsversuche und unbekannte Dateien ergeben 404, Methoden außer GET/HEAD 405', async () => {
  const http = require('node:http');
  const request = (method, rawPath) => new Promise((resolve, reject) => {
    const req = http.request({ host: '127.0.0.1', port: new URL(base).port, method, path: rawPath }, res => { res.resume(); res.on('end', () => resolve(res.statusCode)); });
    req.on('error', reject); req.end();
  });
  for (const rawPath of ['/../package.json', '/%2e%2e/package.json', '/..%2f..%2fetc/passwd', '/nicht-vorhanden.html', '/%00', '/a//b']) {
    equal(await request('GET', rawPath), 404, `GET ${rawPath}`);
  }
  // Kaputte Prozentcodierung weist schon der JDK-HTTP-Server (Teststand) mit 400 ab; der AssetServer selbst liefert 404 (siehe CoreTest).
  assert([400, 404].includes(await request('GET', '/%E0%A4%A')), 'kaputte Prozentcodierung wird abgewiesen');
  equal(await request('POST', '/'), 405, 'POST');
  equal(await request('DELETE', '/index.html'), 405, 'DELETE');
  equal(await request('GET', '/'), 200, 'GET /');
  equal(await request('GET', '/android-bridge.js'), 200, 'GET Brücke');
  equal(await request('HEAD', '/index.html'), 200, 'HEAD');
});

test('Ohne natives Android-Objekt (normaler Browser) bleibt alles unverändert', async () => {
  const context = await browser.newContext({ acceptDownloads: true });
  const page = await context.newPage();
  const downloads = [];
  page.on('download', d => downloads.push(d.suggestedFilename()));
  try {
    await page.goto(`${base}/`);
    await page.waitForFunction(() => window.BeekeeperLiveMedia && window.BeekeeperLiveMedia.ready === true);
    const state = await page.evaluate(() => ({ bridge: window.__beekeeperBridge, platform: typeof window.BeekeeperPlatform,
      nativeNotification: /\[native code\]/.test(String(Notification)), nativeCreate: /\[native code\]/.test(String(URL.createObjectURL)) }));
    equal(state, { platform: 'undefined', nativeNotification: true, nativeCreate: true }, 'unveränderte Browser-Funktionen');
    await saveObservation(page, 'Browser-Export');
    page.once('dialog', dialog => dialog.accept());
    const download = page.waitForEvent('download');
    await page.getByRole('button', { name: 'Als JSON exportieren' }).click();
    equal((await download).suggestedFilename(), 'beekeeper-beobachtungen.json', 'echter Browser-Download');
  } finally { await context.close(); }
});

// ───────────────────────────── Ablauf ─────────────────────────────

(async () => {
  let failed = 0;
  try {
    await startServer();
    browser = await chromium.launch({ args: ['--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream'] });
    for (const { name, fn } of results) {
      const started = Date.now();
      try {
        await fn();
        console.log(`  ✔ ${name} (${((Date.now() - started) / 1000).toFixed(1)} s)`);
      } catch (error) {
        failed += 1;
        console.log(`  ✘ ${name}\n      ${String(error && error.stack ? error.stack : error).split('\n').slice(0, 5).join('\n      ')}`);
      }
    }
  } finally {
    if (browser) { await browser.close(); }
    if (server) { server.removeAllListeners('exit'); server.kill(); }
  }
  console.log(`\n${results.length - failed} von ${results.length} Brücken-Tests bestanden.`);
  process.exit(failed === 0 ? 0 : 1);
})().catch(error => { console.error(error); process.exit(1); });
