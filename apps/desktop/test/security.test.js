// SPDX-License-Identifier: GPL-3.0-or-later
// SPDX-FileCopyrightText: 2026 Beekeeper3000-Mitwirkende
'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const path = require('node:path');
const fs = require('node:fs');
const os = require('node:os');
const s = require('../lib/security');

const ROOT = path.join(os.tmpdir(), 'bm-root-test');

test('resolvePayloadPath: normale Pfade', () => {
  assert.equal(s.resolvePayloadPath(ROOT, '/'), path.join(ROOT, 'index.html'));
  assert.equal(s.resolvePayloadPath(ROOT, '/app.js'), path.join(ROOT, 'app.js'));
  assert.equal(s.resolvePayloadPath(ROOT, '/wissen/'), path.join(ROOT, 'wissen', 'index.html'));
  assert.equal(s.resolvePayloadPath(ROOT, '/models/candidates.json'), path.join(ROOT, 'models', 'candidates.json'));
  assert.equal(s.resolvePayloadPath(ROOT, '/gr%C3%BC%C3%9Fe.html'), path.join(ROOT, 'grüße.html'));
});

test('resolvePayloadPath: Ausbruchsversuche werden abgelehnt', () => {
  const bad = [
    '/../etc/passwd', '/a/../../etc/passwd', '/%2e%2e/etc/passwd', '/%2E%2E%2Fetc%2Fpasswd', '/..%2f..%2fetc/passwd',
    '/a/%2e%2e/%2e%2e/x', '//etc/passwd', '/\\windows\\win.ini', '/a\\..\\b', '/x%00.html', '/%00', '/./app.js', '/a/./b',
    '/%5c..%5c..%5cwindows', '/%E0%A4%A', 'app.js', '', null, undefined, 42,
  ];
  for (const input of bad) assert.equal(s.resolvePayloadPath(ROOT, input), null, `sollte abgelehnt werden: ${String(input)}`);
});

test('resolvePayloadPath: Symlink-Prüfung liegt beim Aufrufer, Pfad selbst bleibt innerhalb der Wurzel', () => {
  for (const input of ['/a', '/a/b/c.js', '/%61/%62']) {
    const resolved = s.resolvePayloadPath(ROOT, input);
    assert.ok(resolved.startsWith(ROOT + path.sep), input);
  }
});

test('isAppUrl / isStationUrl', () => {
  assert.ok(s.isAppUrl('beekeeper://app/'));
  assert.ok(s.isAppUrl('beekeeper://app/index.html?x=1#y'));
  assert.ok(s.isAppUrl('BEEKEEPER://APP/'));
  for (const url of ['beekeeper://app.evil.com/', 'beekeeper://evil/', 'beekeeper://user@app/', 'beekeeper://user:pw@app/',
    'https://app/', 'http://beekeeper/', 'file:///etc/passwd', 'javascript:alert(1)', 'data:text/html,x', '', 'nicht-url', null]) {
    assert.equal(s.isAppUrl(url), false, String(url));
  }
  assert.ok(s.isStationUrl('http://127.0.0.1:8765/'));
  assert.ok(s.isStationUrl('http://127.0.0.1:8765/api/v1/events?limit=1'));
  for (const url of ['http://127.0.0.1:8766/', 'http://localhost:8765/', 'https://127.0.0.1:8765/', 'http://127.0.0.1/',
    'http://127.0.0.1:8765@evil.com/', 'http://user@127.0.0.1:8765/', 'http://192.168.1.5:8765/', 'http://[::1]:8765/']) {
    assert.equal(s.isStationUrl(url), false, url);
  }
});

test('permissionAllowed: nur Kamera/Mikrofon/Standort/Mitteilungen und nur für App und lokale Station', () => {
  const app = 'beekeeper://app/index.html';
  const station = 'http://127.0.0.1:8765/';
  for (const permission of ['media', 'geolocation', 'notifications']) {
    assert.equal(s.permissionAllowed(permission, app, { mediaTypes: ['video'] }), true, permission);
    assert.equal(s.permissionAllowed(permission, station, { mediaTypes: ['audio'] }), true, permission);
    assert.equal(s.permissionAllowed(permission, 'https://example.org/', {}), false, permission);
    assert.equal(s.permissionAllowed(permission, 'http://127.0.0.1:9999/', {}), false, permission);
    assert.equal(s.permissionAllowed(permission, '', {}), false, permission);
  }
  for (const permission of ['openExternal', 'clipboard-read', 'fullscreen', 'midi', 'usb', 'hid', 'serial', 'display-capture',
    'window-management', 'persistent-storage', 'idle-detection', 'unknown', '']) {
    assert.equal(s.permissionAllowed(permission, app, {}), false, permission);
  }
  assert.equal(s.permissionAllowed('media', app, { mediaTypes: ['video', 'audio'] }), true);
  assert.equal(s.permissionAllowed('media', app, { mediaTypes: ['video', 'screen'] }), false);
  assert.equal(s.permissionAllowed('media', app, { mediaTypes: ['unknown'] }), false);
});

test('externalOpenAllowed: nur https ohne Zugangsdaten', () => {
  assert.ok(s.externalOpenAllowed('https://doi.org/10.1000/xyz'));
  for (const url of ['http://example.org/', 'file:///etc/passwd', 'javascript:alert(1)', 'mailto:a@b.de', 'smb://x/y', 'ssh://h',
    'https://user:pw@example.org/', 'https://user@example.org/', 'ms-msdt:/id', 'beekeeper://app/', '', 'x', null]) {
    assert.equal(s.externalOpenAllowed(url), false, String(url));
  }
});

test('navigationAllowed', () => {
  assert.ok(s.navigationAllowed('beekeeper://app/varroa.html', 'app'));
  assert.equal(s.navigationAllowed('http://127.0.0.1:8765/', 'app'), false);
  assert.ok(s.navigationAllowed('http://127.0.0.1:8765/x', 'station'));
  assert.equal(s.navigationAllowed('beekeeper://app/', 'station'), false);
  assert.equal(s.navigationAllowed('https://example.org/', 'app'), false);
});

test('Sicherheits-Kopfzeilen und Inhaltsrichtlinie', () => {
  const h = s.securityHeaders('/x/index.html');
  assert.equal(h['Content-Type'], 'text/html; charset=utf-8');
  assert.equal(h['X-Content-Type-Options'], 'nosniff');
  assert.equal(h['Referrer-Policy'], 'no-referrer');
  assert.ok(h['Content-Security-Policy'].startsWith("default-src 'none'"));
  for (const must of ["script-src 'self'", "connect-src 'self'", "object-src 'none'", "base-uri 'none'", "frame-ancestors 'none'",
    "form-action 'none'", "worker-src 'none'"]) assert.ok(s.CSP.includes(must), must);
  for (const mustNot of ['unsafe-eval', "script-src 'unsafe-inline'", 'http:', 'https:', '*']) {
    assert.equal(s.CSP.includes(mustNot), false, mustNot);
  }
  assert.equal(s.mimeFor('x.webmanifest'), 'application/manifest+json; charset=utf-8');
  assert.equal(s.mimeFor('x.bin'), 'application/octet-stream');
  assert.equal(s.mimeFor('X.PNG'), 'image/png');
});

test('Nutzlast-Dateien haben bekannte Typen (gegen echte Nutzlast, falls vorhanden)', t => {
  const payload = path.join(__dirname, '..', 'payload');
  if (!fs.existsSync(payload)) { t.skip('keine Nutzlast gebaut'); return; }
  const walk = dir => fs.readdirSync(dir, { withFileTypes: true }).flatMap(e => e.isDirectory() ? walk(path.join(dir, e.name)) : [path.join(dir, e.name)]);
  for (const file of walk(payload)) {
    if (file.endsWith('payload-manifest.json')) continue;
    assert.notEqual(s.mimeFor(file), 'application/octet-stream', file);
  }
});
