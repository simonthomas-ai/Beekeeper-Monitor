// SPDX-License-Identifier: GPL-3.0-or-later
// SPDX-FileCopyrightText: 2026 Beekeeper3000-Mitwirkende
'use strict';
// Ende-zu-Ende-Test der Desktop-Hülle: startet die ECHTE Electron-App (echtes Chromium, echte Nutzlast, echte IndexedDB)
// und bedient sie über Playwright. Es gibt keine Attrappen im Produkt. Nur das Testumfeld nutzt
//   * Chromiums eingebaute Test-Kamera/-Mikrofon (--use-fake-device-for-media-stream) statt echter Hardware und
//   * einen kleinen lokalen HTTP-Server auf 127.0.0.1:8765 als TESTSTAND-Station für den Menüpunkt „Lokale Station“.
// Aufruf (Linux, ohne Bildschirm):  xvfb-run -a node test/e2e.cjs      (als root zusätzlich ELECTRON_TEST_NO_SANDBOX=1)
const fs = require('node:fs');
const http = require('node:http');
const os = require('node:os');
const path = require('node:path');
const { _electron: electron } = require('playwright');
if (process.argv[2] === '--help') { console.log('Aufruf: node test/e2e.cjs [Namensteil]   (BM_E2E_EXECUTABLE=Pfad prüft ein installiertes Paket)'); process.exit(0); }

const APP_DIR = path.resolve(__dirname, '..');
// Optional: ein bereits gebautes, installiertes Paket statt des Quellordners prüfen (z. B. /opt/beekeeper-monitor/beekeeper-monitor).
const EXECUTABLE = process.env.BM_E2E_EXECUTABLE || '';
const appArgs = () => (EXECUTABLE ? [] : [APP_DIR]);
const NO_SANDBOX = process.env.ELECTRON_TEST_NO_SANDBOX === '1' || (typeof process.getuid === 'function' && process.getuid() === 0);
const results = [];
const only = process.argv[2] || '';

function assert(condition, message) { if (!condition) throw new Error(`Behauptung verletzt: ${message}`); }
function equal(actual, expected, message) {
  if (JSON.stringify(actual) !== JSON.stringify(expected)) {
    throw new Error(`${message}: erwartet ${JSON.stringify(expected)}, erhalten ${JSON.stringify(actual)}`);
  }
}

async function launch(extra = {}) {
  const userData = fs.mkdtempSync(path.join(os.tmpdir(), 'bm-e2e-'));
  const args = [...appArgs(), `--user-data-dir=${userData}`, '--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream'];
  if (NO_SANDBOX) args.push('--no-sandbox');
  const app = await electron.launch({ ...(EXECUTABLE ? { executablePath: EXECUTABLE } : {}), args, env: { ...process.env, NODE_OPTIONS: '', ...extra } });
  const page = await app.firstWindow();
  const problems = [];
  page.on('console', message => { if (['error', 'warning'].includes(message.type())) problems.push(`${message.type()}: ${message.text()}`); });
  page.on('pageerror', error => problems.push(`pageerror: ${error.message}`));
  await page.waitForLoadState('domcontentloaded');
  await page.waitForFunction(() => window.BeekeeperLiveMedia && window.BeekeeperLiveMedia.ready === true && window.BeekeeperAlerts);
  const close = async () => { try { await app.close(); } catch (_) { /* schon beendet */ } fs.rmSync(userData, { recursive: true, force: true }); };
  return { app, page, problems, userData, close };
}

/** Lenkt Downloads in ein Testverzeichnis um (statt in den nativen Speichern-Dialog, den es ohne Mensch nicht zu bedienen gibt). */
async function routeDownloads(app, dir) {
  await app.evaluate(({ session }, { target, sep }) => {
    session.defaultSession.on('will-download', (_event, item) => { item.setSavePath(target + sep + item.getFilename()); });
  }, { target: dir, sep: path.sep });
}

async function waitForFile(file, timeout = 8000) {
  const start = Date.now();
  while (Date.now() - start < timeout) {
    if (fs.existsSync(file) && fs.statSync(file).size > 0) return fs.readFileSync(file);
    await new Promise(resolve => setTimeout(resolve, 100));
  }
  throw new Error(`Datei wurde nicht geschrieben: ${file}`);
}

async function save(page, note) {
  await page.getByLabel('Eigene Beobachtung').fill(note);
  await page.getByRole('button', { name: 'Auf diesem Gerät speichern' }).click();
}

function test(name, fn) {
  if (only && !name.includes(only)) return;
  results.push({ name, fn });
}

// ───────────────────────────── Tests ─────────────────────────────

test('Start: eigene Adresse, sicherer Kontext, kein Node in der Seite, keine Konsolenfehler', async () => {
  const ctx = await launch();
  try {
    equal(ctx.page.url(), 'beekeeper://app/', 'Adresse');
    const state = await ctx.page.evaluate(() => ({ secure: isSecureContext, require: typeof require, process: typeof process,
      idb: !!window.indexedDB, origin: location.origin }));
    equal(state, { secure: true, require: 'undefined', process: 'undefined', idb: true, origin: 'beekeeper://app' }, 'Seitenkontext');
    await ctx.page.getByRole('heading', { name: 'Beekeeper Monitor' }).waitFor();
    equal(await ctx.page.title(), 'Beekeeper Monitor', 'Seitentitel');
    const windowTitle = await ctx.app.evaluate(({ BrowserWindow }) => BrowserWindow.getAllWindows()[0].getTitle());
    assert(windowTitle.includes('ENTWURF'), `Fenstertitel kennzeichnet Nicht-Release-Stände (erhalten: ${windowTitle})`);
    await ctx.page.waitForTimeout(800);
    equal(ctx.problems, [], 'Konsolenmeldungen (Fehler/Warnungen)');
  } finally { await ctx.close(); }
});

test('KI-Erkennung ist sichtbar NICHT SCHARF, keine Modell-Laufzeit geladen', async () => {
  const ctx = await launch();
  try {
    const text = await ctx.page.locator('#ai-readiness-status').textContent();
    assert(text.includes('KI-Erkennung: NICHT SCHARF') && text.includes('kein freigegebenes Modellgewicht'), 'Statustext');
    const sources = await ctx.page.locator('script[src]').evaluateAll(list => list.map(script => script.getAttribute('src')));
    assert(!sources.includes('./camera-onnx-runtime.js'), 'ONNX-Laufzeit nicht eingebunden');
    equal(await ctx.page.locator('#modellstatus .modellkarten article').count(), 7, 'Modellkarten');
  } finally { await ctx.close(); }
});

test('Beobachtung wird gespeichert, bleibt nach Neustart der App erhalten und wird exportiert', async () => {
  const userData = fs.mkdtempSync(path.join(os.tmpdir(), 'bm-e2e-keep-'));
  const downloads = fs.mkdtempSync(path.join(os.tmpdir(), 'bm-e2e-dl-'));
  const note = 'Echte Testeingabe in der Desktop-App';
  const open = async () => {
    const args = [...appArgs(), `--user-data-dir=${userData}`];
    if (NO_SANDBOX) args.push('--no-sandbox');
    const app = await electron.launch({ ...(EXECUTABLE ? { executablePath: EXECUTABLE } : {}), args, env: { ...process.env, NODE_OPTIONS: '' } });
    const page = await app.firstWindow();
    await page.waitForLoadState('domcontentloaded');
    await page.waitForFunction(() => window.BeekeeperLiveMedia && window.BeekeeperLiveMedia.ready === true);
    return { app, page };
  };
  try {
    let session = await open();
    await save(session.page, note);
    await session.page.locator('#status').getByText('lokal gespeichert').waitFor();
    await session.page.locator('#entries').getByText(note).waitFor();
    await session.app.close();
    // Zweiter, vollständig neuer Prozess auf demselben Datenverzeichnis: die Daten müssen wirklich auf der Platte liegen.
    session = await open();
    await session.page.locator('#entries').getByText(note).waitFor();
    await routeDownloads(session.app, downloads);
    session.page.once('dialog', dialog => dialog.accept());
    await session.page.getByRole('button', { name: 'Als JSON exportieren' }).click();
    const file = path.join(downloads, 'beekeeper-beobachtungen.json');
    const json = JSON.parse((await waitForFile(file)).toString('utf8'));
    equal(json.format, 'beekeeper-monitor-v2', 'Exportformat');
    equal(json.observations.length, 1, 'Anzahl exportierter Beobachtungen');
    equal(json.observations[0].note, note, 'exportierte Notiz');
    await session.app.close();
  } finally {
    fs.rmSync(userData, { recursive: true, force: true });
    fs.rmSync(downloads, { recursive: true, force: true });
  }
});

test('Export abbrechen lädt nichts herunter', async () => {
  const ctx = await launch();
  const downloads = fs.mkdtempSync(path.join(os.tmpdir(), 'bm-e2e-dl-'));
  try {
    await routeDownloads(ctx.app, downloads);
    await save(ctx.page, 'Lokaler Export mit möglichem Standortbezug');
    await ctx.page.locator('#status').getByText('lokal gespeichert').waitFor();
    ctx.page.once('dialog', async dialog => { assert(dialog.message().includes('GPS-Koordinaten'), 'Warnhinweis'); await dialog.dismiss(); });
    await ctx.page.getByRole('button', { name: 'Als JSON exportieren' }).click();
    await ctx.page.locator('#status').getByText('Export abgebrochen').waitFor();
    await ctx.page.waitForTimeout(500);
    equal(fs.readdirSync(downloads), [], 'Dateien im Downloadordner');
  } finally { await ctx.close(); fs.rmSync(downloads, { recursive: true, force: true }); }
});

test('Datensparsame CSV enthält weder IDs, Notizen, Bilder noch Koordinaten', async () => {
  const ctx = await launch();
  const downloads = fs.mkdtempSync(path.join(os.tmpdir(), 'bm-e2e-dl-'));
  try {
    await routeDownloads(ctx.app, downloads);
    await ctx.page.evaluate(async () => {
      const db = await new Promise((resolve, reject) => {
        const request = indexedDB.open('beekeeper-monitor-v2', 1);
        request.onsuccess = () => resolve(request.result); request.onerror = () => reject(request.error);
      });
      await new Promise((resolve, reject) => {
        const tx = db.transaction('observations', 'readwrite');
        tx.objectStore('observations').put({ id: 'privacy-test-001', at: '2026-11-21T08:00:00.000Z', type: 'Asiatische Hornisse',
          note: 'PRIVATE NOTE MUST NOT EXPORT', photo: { name: 'private.jpg', type: 'image/jpeg', content: 'data:image/jpeg;base64,aGVsbG8=' },
          location: { latitude: 51.5, longitude: 7.4, accuracyMeters: 5 } });
        tx.oncomplete = () => { db.close(); resolve(); }; tx.onerror = () => { db.close(); reject(tx.error); };
      });
    });
    ctx.page.once('dialog', dialog => dialog.accept());
    await ctx.page.getByRole('button', { name: 'Datensparsame Monatsübersicht (CSV)' }).click();
    const csv = (await waitForFile(path.join(downloads, 'beekeeper-monatsuebersicht-datensparsam.csv'))).toString('utf8');
    assert(csv.includes('"2026-11";"Asiatische Hornisse";"1"'), 'Zeile mit Monat/Typ/Anzahl');
    for (const secret of ['privacy-test-001', 'PRIVATE NOTE MUST NOT EXPORT', 'data:image/', '51.5', '7.4', 'latitude', 'longitude']) {
      assert(!csv.includes(secret), `CSV darf nicht enthalten: ${secret}`);
    }
  } finally { await ctx.close(); fs.rmSync(downloads, { recursive: true, force: true }); }
});

test('Sicherung wiederherstellen: gültig ohne Duplikate, ungültig wird abgelehnt', async () => {
  const ctx = await launch();
  try {
    const backup = { format: 'beekeeper-monitor-v2', observations: [{ id: 'backup-test-001', at: '2026-11-19T10:00:00.000Z', type: 'Varroa',
      note: 'Aus echter Sicherungsdatei wiederhergestellt' }] };
    const buffer = Buffer.from(JSON.stringify(backup));
    await ctx.page.locator('#import').setInputFiles({ name: 'backup.json', mimeType: 'application/json', buffer });
    await ctx.page.locator('#status').getByText('1 Beobachtungen vollständig wiederhergestellt').waitFor();
    await ctx.page.locator('#entries').getByText('Aus echter Sicherungsdatei wiederhergestellt').waitFor();
    await ctx.page.locator('#import').setInputFiles({ name: 'backup.json', mimeType: 'application/json', buffer });
    await ctx.page.locator('#status').getByText('0 Beobachtungen vollständig wiederhergestellt').waitFor();
    equal(await ctx.page.locator('#entries li').count(), 1, 'Anzahl Einträge nach zweitem Import');
    await ctx.page.locator('#import').setInputFiles({ name: 'invalid.json', mimeType: 'application/json',
      buffer: Buffer.from('{"format":"unknown","observations":[]}') });
    await ctx.page.locator('#status').getByText('Import abgebrochen').waitFor();
  } finally { await ctx.close(); }
});

test('Löschen verlangt Bestätigung und bleibt nach Neuladen erhalten', async () => {
  const ctx = await launch();
  try {
    await save(ctx.page, 'Zu löschender lokaler Eintrag');
    await ctx.page.locator('#entries').getByText('Zu löschender lokaler Eintrag').waitFor();
    ctx.page.once('dialog', dialog => dialog.dismiss());
    await ctx.page.getByRole('button', { name: 'Beobachtung löschen: Asiatische Hornisse' }).click();
    await ctx.page.waitForTimeout(300);
    assert((await ctx.page.locator('#entries').textContent()).includes('Zu löschender lokaler Eintrag'), 'nach „Abbrechen“ noch vorhanden');
    ctx.page.once('dialog', dialog => dialog.accept());
    await ctx.page.getByRole('button', { name: 'Beobachtung löschen: Asiatische Hornisse' }).click();
    await ctx.page.locator('#entries').getByText('Noch keine Beobachtungen').waitFor();
    await ctx.page.reload();
    await ctx.page.locator('#entries').getByText('Noch keine Beobachtungen').waitFor();
  } finally { await ctx.close(); }
});

test('Bösartige Notiz wird als Text angezeigt, nicht als HTML', async () => {
  const ctx = await launch();
  try {
    await save(ctx.page, '<img src=x onerror=alert(1)>');
    await ctx.page.locator('#entries').getByText('<img src=x onerror=alert(1)>').waitFor();
    equal(await ctx.page.locator('#entries img').count(), 0, 'Bilder in der Liste');
    await ctx.page.waitForTimeout(300);
    assert(!ctx.problems.some(line => line.startsWith('pageerror')), 'kein Seitenfehler');
  } finally { await ctx.close(); }
});

test('Unzulässige Dateianhänge werden abgelehnt', async () => {
  const ctx = await launch();
  try {
    await ctx.page.getByLabel('Eigene Beobachtung').fill('Unzulässiger Dateianhang');
    await ctx.page.locator('#photo').setInputFiles({ name: 'unsafe.txt', mimeType: 'text/plain', buffer: Buffer.from('unsafe') });
    await ctx.page.getByRole('button', { name: 'Auf diesem Gerät speichern' }).click();
    await ctx.page.locator('#status').getByText('Nur unterstützte Bilddateien').waitFor();
    assert(!(await ctx.page.locator('#entries').textContent()).includes('Unzulässiger Dateianhang'), 'nichts gespeichert');
  } finally { await ctx.close(); }
});

test('Foto (PNG) wird lokal gespeichert und im Eintrag angezeigt', async () => {
  const ctx = await launch();
  try {
    const png = Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR4nGP4z8DwHwAFAAH/q842iQAAAABJRU5ErkJggg==', 'base64');
    await ctx.page.getByLabel('Eigene Beobachtung').fill('Eintrag mit Foto');
    await ctx.page.locator('#photo').setInputFiles({ name: 'punkt.png', mimeType: 'image/png', buffer: png });
    await ctx.page.getByRole('button', { name: 'Auf diesem Gerät speichern' }).click();
    await ctx.page.locator('#status').getByText('lokal gespeichert').waitFor();
    assert((await ctx.page.locator('#entries').textContent()).includes('(Foto vorhanden)'), 'Eintrag vermerkt das Foto');
    const stored = await ctx.page.evaluate(() => new Promise(resolve => {
      const request = indexedDB.open('beekeeper-monitor-v2');
      request.onsuccess = () => {
        const rows = request.result.transaction('observations').objectStore('observations').getAll();
        rows.onsuccess = () => { resolve(rows.result[0].photo); request.result.close(); };
      };
    }));
    assert(stored && /^data:image\/png;base64,/.test(stored.content), 'Foto liegt als Bilddaten in der IndexedDB');
    equal(ctx.problems.filter(line => /Content Security Policy|Refused/.test(line)), [], 'keine CSP-Verstöße durch die Fotovorschau');
  } finally { await ctx.close(); }
});

test('Kamera: Vorschau startet mit echtem Videostrom, Beide-ausschalten beendet jede Spur', async () => {
  const ctx = await launch();
  try {
    await ctx.page.locator('#start-camera').click();
    await ctx.page.locator('#live-media-status').getByText('Kamera-Vorschau aktiv').waitFor({ timeout: 15000 });
    const live = await ctx.page.evaluate(() => {
      const video = document.querySelector('#live-camera');
      const tracks = video.srcObject ? video.srcObject.getVideoTracks() : [];
      return { tracks: tracks.length, state: tracks[0] && tracks[0].readyState };
    });
    equal(live, { tracks: 1, state: 'live' }, 'Videospur');
    await ctx.page.waitForFunction(() => document.querySelector('#live-camera').videoWidth > 0, null, { timeout: 15000 });
    await ctx.page.locator('#stop-media').click();
    await ctx.page.locator('#live-media-status').getByText('ausgeschaltet').waitFor();
    equal(await ctx.page.evaluate(() => document.querySelector('#live-camera').srcObject), null, 'srcObject nach Stopp');
  } finally { await ctx.close(); }
});

test('Kamera-Einzelbild wird ausdrücklich übernommen und als unbestimmtes Shadow-Bild gespeichert', async () => {
  const ctx = await launch();
  try {
    await ctx.page.locator('#start-camera').click();
    await ctx.page.locator('#live-media-status').getByText('Kamera-Vorschau aktiv').waitFor({ timeout: 15000 });
    await ctx.page.waitForFunction(() => document.querySelector('#live-camera').videoWidth > 0, null, { timeout: 15000 });
    await ctx.page.locator('#capture-shadow-frame').click();
    await ctx.page.locator('#camera-shadow-status').getByText('Einzelbild bereit').waitFor();
    equal(await ctx.page.locator('#observation-type').inputValue(), 'Kamera-Shadow-Test (nicht bestimmt)', 'Beobachtungstyp');
    await ctx.page.getByRole('button', { name: 'Auf diesem Gerät speichern' }).click();
    await ctx.page.locator('#status').getByText('lokal gespeichert').waitFor();
    const saved = await ctx.page.evaluate(() => new Promise(resolve => {
      const request = indexedDB.open('beekeeper-monitor-v2');
      request.onsuccess = () => {
        const rows = request.result.transaction('observations').objectStore('observations').getAll();
        rows.onsuccess = () => { resolve(rows.result[0]); request.result.close(); };
      };
    }));
    equal(saved.type, 'Kamera-Shadow-Test (nicht bestimmt)', 'gespeicherter Typ');
    assert(/^data:image\/jpeg;base64,/.test(saved.photo.content) && saved.photo.content.length > 500, 'echtes JPEG-Bild gespeichert');
    assert(saved.location === undefined, 'ohne Standort');
  } finally { await ctx.close(); }
});

test('Mikrofon-Test startet mit echtem Audiostrom und endet sauber', async () => {
  const ctx = await launch();
  try {
    await ctx.page.locator('#start-mic').click();
    await ctx.page.locator('#live-media-status').getByText('Mikrofon-Pegel aktiv').waitFor({ timeout: 15000 });
    await ctx.page.locator('#stop-media').click();
    await ctx.page.locator('#live-media-status').getByText('ausgeschaltet').waitFor();
    equal(await ctx.page.locator('#mic-level').evaluate(el => el.value), 0, 'Pegelanzeige nach Stopp');
  } finally { await ctx.close(); }
});

test('Warnungen: Berechtigung erteilt, Test-Warnung sichtbar, Einstellungen bleiben nach Neuladen', async () => {
  const ctx = await launch();
  try {
    equal(await ctx.page.evaluate(() => Notification.permission), 'granted', 'Mitteilungsberechtigung der App');
    await ctx.page.locator('#alert-test').click();
    await ctx.page.locator('#alert-list li').first().getByText('TEST').waitFor();
    await ctx.page.locator('#alert-enabled').check();
    await ctx.page.locator('#alert-threshold').fill('90');
    await ctx.page.locator('#alert-threshold').dispatchEvent('change');
    await ctx.page.reload();
    await ctx.page.waitForFunction(() => window.BeekeeperAlerts);
    assert(await ctx.page.locator('#alert-enabled').isChecked(), 'Schalter bleibt an');
    equal(await ctx.page.locator('#alert-threshold').inputValue(), '90', 'Schwellwert');
  } finally { await ctx.close(); }
});

test('Warnungen: genau eine unbestätigte Warnung je Ereignis, Wiederholung bleibt still', async () => {
  const ctx = await launch();
  try {
    await ctx.page.locator('#alert-enabled').check();
    const counts = await ctx.page.evaluate(() => {
      const now = new Date().toISOString();
      const row = {
        event_id: 'e'.repeat(64), received_at: now,
        event: { kind: 'camera_detection', device_id: 'yard_cam_north', timestamp: now, source: 'hornet3000', schema_version: 1,
          payload: { label: 'unverified_candidate:vespa_velutina', confidence: 1, verification_status: 'unverified', origin_event_id: 'camera-123' } },
      };
      window.BeekeeperAlerts.process([row]);
      const first = document.querySelectorAll('#alert-list li').length;
      window.BeekeeperAlerts.process([row]);
      return { first, second: document.querySelectorAll('#alert-list li').length };
    });
    equal(counts, { first: 1, second: 1 }, 'Warnungen');
    const text = await ctx.page.locator('#alert-list li').first().textContent();
    assert(text.includes('unbestätigt') && text.includes('yard_cam_north'), 'Warnung nennt „unbestätigt“ und das Gerät');
  } finally { await ctx.close(); }
});

test('Standort: wird nicht durch die Schale verweigert; ohne Standort wird nichts halb gespeichert', async () => {
  const ctx = await launch();
  try {
    // Die Hülle erlaubt Standortzugriff für die eigene App. Ob das Betriebssystem eine Position liefert, hängt vom Gerät ab:
    // Linux ohne Ortungsdienst meldet „nicht verfügbar“ (Code 2), nie „verweigert“ (Code 1).
    const outcome = await ctx.page.evaluate(() => new Promise(resolve => {
      navigator.geolocation.getCurrentPosition(
        position => resolve({ ok: true, accuracy: typeof position.coords.accuracy }),
        error => resolve({ ok: false, code: error.code }), { timeout: 15000 });
    }));
    assert(outcome.ok || outcome.code !== 1, `Standort darf nicht von der Hülle verweigert werden (erhalten: ${JSON.stringify(outcome)})`);
    process.stdout.write(`    · Standort in dieser Testumgebung: ${JSON.stringify(outcome)}\n`);
    if (!outcome.ok) {
      await ctx.page.getByLabel('Eigene Beobachtung').fill('Nicht ohne Standort speichern');
      await ctx.page.locator('#location').check();
      await ctx.page.getByRole('button', { name: 'Auf diesem Gerät speichern' }).click();
      await ctx.page.locator('#status').getByText('Nicht gespeichert: Standort').waitFor({ timeout: 20000 });
      assert(!(await ctx.page.locator('#entries').textContent()).includes('Nicht ohne Standort speichern'), 'kein halber Eintrag');
    }
  } finally { await ctx.close(); }
});

test('Sicherheit: Berechtigungen nur für die eigene App, fremde Adressen und unbekannte Rechte werden verweigert', async () => {
  const ctx = await launch();
  try {
    const own = await ctx.page.evaluate(async () => ({
      notifications: Notification.permission,
      camera: (await navigator.permissions.query({ name: 'camera' })).state,
      geolocation: (await navigator.permissions.query({ name: 'geolocation' })).state,
      clipboardRead: await navigator.permissions.query({ name: 'clipboard-read' }).then(s => s.state, () => 'nicht abfragbar'),
      midi: await navigator.requestMIDIAccess ? await navigator.requestMIDIAccess().then(() => 'erteilt', () => 'verweigert') : 'nicht vorhanden',
      usb: navigator.usb ? await navigator.usb.requestDevice({ filters: [] }).then(() => 'erteilt', () => 'verweigert') : 'nicht vorhanden',
    }));
    assert(own.notifications === 'granted', 'Mitteilungen für die eigene App');
    assert(own.clipboardRead !== 'granted', `Zwischenablage-Lesen darf nicht erteilt sein (erhalten: ${own.clipboardRead})`);
    assert(own.midi !== 'erteilt', `MIDI darf nicht erteilt werden (erhalten: ${own.midi})`);
    assert(own.usb !== 'erteilt', `WebUSB darf nicht erteilt werden (erhalten: ${own.usb})`);
  } finally { await ctx.close(); }
});

test('Sicherheit: Inhaltsrichtlinie blockiert fremde Quellen und Inline-Skripte', async () => {
  const ctx = await launch();
  try {
    const header = await ctx.page.evaluate(async () => (await fetch('./index.html')).headers.get('content-security-policy'));
    assert(header && header.startsWith("default-src 'none'") && header.includes("script-src 'self'"), 'CSP-Kopfzeile wird ausgeliefert');
    const outcome = await ctx.page.evaluate(async () => {
      const result = {};
      try { await fetch('https://example.org/'); result.remote = 'erreicht'; } catch (_) { result.remote = 'blockiert'; }
      try { await fetch('http://127.0.0.1:8765/'); result.station = 'erreicht'; } catch (_) { result.station = 'blockiert'; }
      window.__inlineRan = false;
      const script = document.createElement('script');
      script.textContent = 'window.__inlineRan = true';
      document.head.appendChild(script);
      result.inline = window.__inlineRan ? 'ausgeführt' : 'blockiert';
      // Die Entwicklerwerkzeug-Schnittstelle von Playwright darf selbst eval ausführen; deshalb prüfen wir mit einer
      // zeitversetzten Zeichenkette (setTimeout), die erst NACH dem Test-Aufruf von der Seite selbst ausgewertet wird.
      window.__evalRan = false;
      setTimeout('window.__evalRan = true', 0);
      await new Promise(resolve => setTimeout(resolve, 300));
      result.eval = window.__evalRan ? 'erlaubt' : 'blockiert';
      const frame = document.createElement('iframe');
      frame.src = 'https://example.org/';
      document.body.appendChild(frame);
      await new Promise(resolve => setTimeout(resolve, 500));
      result.frame = frame.contentDocument === null ? 'nicht lesbar' : 'lesbar';
      frame.remove();
      return result;
    });
    equal(outcome.remote, 'blockiert', 'fetch zu fremder Adresse');
    equal(outcome.station, 'blockiert', 'fetch zur lokalen Station aus der App-Seite');
    equal(outcome.inline, 'blockiert', 'Inline-Skript');
    equal(outcome.eval, 'blockiert', 'eval');
    equal(outcome.frame, 'nicht lesbar', 'fremder Frame');
  } finally { await ctx.close(); }
});

test('Sicherheit: Navigation bleibt in der App, nur https wird extern (im Systembrowser) geöffnet', async () => {
  const ctx = await launch();
  try {
    await ctx.app.evaluate(({ shell }) => {
      globalThis.__opened = [];
      shell.openExternal = async url => { globalThis.__opened.push(url); };
    });
    await ctx.page.evaluate(() => {
      for (const url of ['https://example.org/a', 'http://example.org/b', 'file:///etc/passwd', 'javascript:void(0)', 'smb://host/share']) window.open(url);
    });
    await ctx.page.waitForTimeout(500);
    await ctx.page.evaluate(() => { location.href = 'https://example.org/navigation'; });
    await ctx.page.waitForTimeout(800);
    equal(ctx.page.url(), 'beekeeper://app/', 'Fenster bleibt auf der App');
    const opened = await ctx.app.evaluate(() => globalThis.__opened);
    equal(opened.sort(), ['https://example.org/a', 'https://example.org/navigation'], 'an den Systembrowser übergebene Adressen');
    equal(await ctx.app.evaluate(({ BrowserWindow }) => BrowserWindow.getAllWindows().length), 1, 'Fensteranzahl');
  } finally { await ctx.close(); }
});

test('Sicherheit: Pfadausbruch und unbekannte Dateien liefern 404, alle Seiten sind erreichbar', async () => {
  const ctx = await launch();
  try {
    const statuses = await ctx.page.evaluate(async () => {
      const out = {};
      for (const target of ['/../package.json', '/%2e%2e/package.json', '/..%2fmain.js', '/nicht-vorhanden.html', '/payload-manifest.json.bak']) {
        try { out[target] = (await fetch(`beekeeper://app${target}`)).status; } catch (_) { out[target] = 'Fehler'; }
      }
      return out;
    });
    for (const [target, status] of Object.entries(statuses)) assert(status === 404 || status === 'Fehler', `${target} → ${status}`);
    const pages = await ctx.page.evaluate(async () => {
      const out = {};
      for (const target of ['./', './varroa.html', './datenschutz.html', './impressum.html', './manifest.webmanifest', './sw.js', './icon.svg']) {
        const response = await fetch(target);
        out[target] = response.status;
      }
      return out;
    });
    for (const [target, status] of Object.entries(pages)) assert(status === 200, `${target} → ${status}`);
  } finally { await ctx.close(); }
});

test('Alle Wissens- und Unterseiten laden ohne Fehler und ohne externe Anfragen', async () => {
  const ctx = await launch();
  try {
    // Die Dateiliste kommt aus der Nutzlast, die die laufende App selbst ausliefert (also auch beim installierten Paket).
    const manifest = await ctx.page.evaluate(async () => (await fetch('./payload-manifest.json')).json());
    const pages = manifest.files.map(file => file.path).filter(file => file.endsWith('.html'));
    assert(pages.length >= 5, `genug Seiten in der Nutzlast (${pages.length})`);
    const external = [];
    await ctx.page.context().route('**/*', route => {
      const url = route.request().url();
      if (!url.startsWith('beekeeper://app/')) external.push(url);
      route.continue();
    });
    for (const file of pages) {
      await ctx.page.goto(`beekeeper://app/${file}`);
      await ctx.page.locator('body').waitFor();
      const heading = await ctx.page.locator('h1').first().textContent().catch(() => '');
      assert(heading && heading.trim().length > 0, `${file}: Überschrift vorhanden`);
    }
    equal(external, [], 'Anfragen an fremde Adressen');
    equal(ctx.problems.filter(line => !/favicon/i.test(line)), [], 'Konsolenmeldungen beim Durchblättern');
  } finally { await ctx.close(); }
});

test('Menü: Beobachtungsbuch, Datenschutz, Impressum, Über-Dialog und Station sind vorhanden und wirken', async () => {
  const ctx = await launch();
  try {
    const labels = await ctx.app.evaluate(({ Menu }) => {
      const collect = items => items.flatMap(item => [item.label, ...(item.submenu ? collect(item.submenu.items) : [])]);
      return collect(Menu.getApplicationMenu().items).filter(Boolean);
    });
    for (const wanted of ['Datei', 'Bearbeiten', 'Ansicht', 'Station', 'Hilfe', 'Datenschutz', 'Impressum', 'Über Beekeeper Monitor', 'Beobachtungsbuch']) {
      assert(labels.includes(wanted), `Menüpunkt fehlt: ${wanted}`);
    }
    assert(labels.some(label => label.startsWith('Lokale Station öffnen')), 'Menüpunkt „Lokale Station öffnen“');
    await ctx.app.evaluate(({ Menu }) => {
      const find = (items, label) => { for (const item of items) { if (item.label === label) return item; if (item.submenu) { const hit = find(item.submenu.items, label); if (hit) return hit; } } return null; };
      find(Menu.getApplicationMenu().items, 'Datenschutz').click();
    });
    await ctx.page.waitForURL('beekeeper://app/datenschutz.html');
    await ctx.page.locator('h1').first().waitFor();
    await ctx.app.evaluate(({ Menu }) => {
      const find = (items, label) => { for (const item of items) { if (item.label === label) return item; if (item.submenu) { const hit = find(item.submenu.items, label); if (hit) return hit; } } return null; };
      find(Menu.getApplicationMenu().items, 'Beobachtungsbuch').click();
    });
    await ctx.page.waitForURL('beekeeper://app/');
  } finally { await ctx.close(); }
});

test('Station (TESTSTAND): Menü öffnet 127.0.0.1:8765 in eigenem, abgeschottetem Fenster; Berechtigungen gelten dort', async () => {
  const server = http.createServer((request, response) => {
    response.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' });
    response.end('<!doctype html><title>TESTSTAND Station</title><h1>TESTSTAND Station</h1><p id="p">Teststand, keine echte Station.</p>');
  });
  await new Promise((resolve, reject) => { server.once('error', reject); server.listen(8765, '127.0.0.1', resolve); });
  const ctx = await launch();
  try {
    await ctx.app.evaluate(({ Menu }) => {
      const find = (items, test) => { for (const item of items) { if (item.label && test(item.label)) return item; if (item.submenu) { const hit = find(item.submenu.items, test); if (hit) return hit; } } return null; };
      find(Menu.getApplicationMenu().items, label => label.startsWith('Lokale Station öffnen')).click();
    });
    const station = await (async () => {
      for (let i = 0; i < 100; i += 1) {
        const hit = ctx.app.windows().find(win => win.url().startsWith('http://127.0.0.1:8765'));
        if (hit) return hit;
        await new Promise(resolve => setTimeout(resolve, 100));
      }
      throw new Error('Stationsfenster erschien nicht');
    })();
    await station.locator('#p').waitFor();
    const state = await station.evaluate(() => ({ require: typeof require, process: typeof process, title: document.title }));
    equal(state, { require: 'undefined', process: 'undefined', title: 'TESTSTAND Station' }, 'Stationsfenster abgeschottet');
    const mediaAllowed = await station.evaluate(async () => {
      try { const stream = await navigator.mediaDevices.getUserMedia({ audio: true }); stream.getTracks().forEach(t => t.stop()); return true; } catch (_) { return false; }
    });
    assert(mediaAllowed, 'Mikrofon-Freigabe im Stationsfenster (lokale Station ist vertrauenswürdig)');
    // Von der Station aus darf nicht auf andere Adressen navigiert werden.
    await station.evaluate(() => { location.href = 'http://127.0.0.1:9999/'; });
    await station.waitForTimeout(600);
    assert(station.url().startsWith('http://127.0.0.1:8765'), `Stationsfenster bleibt bei der Station (${station.url()})`);
  } finally { await ctx.close(); await new Promise(resolve => server.close(resolve)); }
});

test('Station nicht erreichbar: freundlicher Hinweis, kein hängendes Fenster', async () => {
  const ctx = await launch();
  try {
    await ctx.app.evaluate(({ Menu, dialog }) => {
      globalThis.__dialogs = [];
      dialog.showMessageBox = (...args) => { const options = args[args.length - 1]; globalThis.__dialogs.push(options.title); return Promise.resolve({ response: 0 }); };
      const find = (items, test) => { for (const item of items) { if (item.label && test(item.label)) return item; if (item.submenu) { const hit = find(item.submenu.items, test); if (hit) return hit; } } return null; };
      find(Menu.getApplicationMenu().items, label => label.startsWith('Lokale Station öffnen')).click();
    });
    for (let i = 0; i < 100; i += 1) {
      if ((await ctx.app.evaluate(() => globalThis.__dialogs)).length) break;
      await new Promise(resolve => setTimeout(resolve, 100));
    }
    equal(await ctx.app.evaluate(() => globalThis.__dialogs), ['Keine lokale Station erreichbar'], 'Dialog');
    for (let i = 0; i < 50 && (await ctx.app.evaluate(({ BrowserWindow }) => BrowserWindow.getAllWindows().length)) !== 1; i += 1) {
      await new Promise(resolve => setTimeout(resolve, 100));
    }
    equal(await ctx.app.evaluate(({ BrowserWindow }) => BrowserWindow.getAllWindows().length), 1, 'Fensteranzahl nach Hinweis');
  } finally { await ctx.close(); }
});

test('Zweite Instanz öffnet kein zweites Fenster', async () => {
  const ctx = await launch();
  try {
    const { spawnSync } = require('node:child_process');
    const electronBinary = EXECUTABLE || require('electron');
    const args = [...appArgs(), `--user-data-dir=${ctx.userData}`];
    if (NO_SANDBOX) args.push('--no-sandbox');
    const second = spawnSync(electronBinary, args, { env: { ...process.env, NODE_OPTIONS: '' }, timeout: 20000, encoding: 'utf8' });
    assert(second.status === 0 || second.status === null, `zweiter Start endet ohne Fehler (Status ${second.status})`);
    equal(await ctx.app.evaluate(({ BrowserWindow }) => BrowserWindow.getAllWindows().length), 1, 'Fensteranzahl');
  } finally { await ctx.close(); }
});

// ───────────────────────────── Ablauf ─────────────────────────────

(async () => {
  let failed = 0;
  for (const { name, fn } of results) {
    const started = Date.now();
    try {
      await fn();
      console.log(`  ✔ ${name} (${((Date.now() - started) / 1000).toFixed(1)} s)`);
    } catch (error) {
      failed += 1;
      console.log(`  ✘ ${name}\n      ${String(error && error.stack ? error.stack : error).split('\n').slice(0, 6).join('\n      ')}`);
    }
  }
  console.log(`\n${results.length - failed} von ${results.length} Ende-zu-Ende-Tests bestanden (Electron ${require('electron/package.json').version}, ${os.platform()}-${os.arch()}).`);
  process.exit(failed === 0 ? 0 : 1);
})();
