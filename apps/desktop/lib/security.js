// SPDX-License-Identifier: GPL-3.0-or-later
// SPDX-FileCopyrightText: 2026 Beekeeper3000-Mitwirkende
'use strict';
// Reine Sicherheitsregeln der Desktop-Hülle – ohne Electron-Abhängigkeit, damit sie mit `node --test` geprüft werden können.
const path = require('node:path');

const APP_SCHEME = 'beekeeper';
const APP_HOST = 'app';
const APP_ORIGIN = `${APP_SCHEME}://${APP_HOST}`;
const STATION_ORIGIN = 'http://127.0.0.1:8765';

const MIME = new Map([
  ['.html', 'text/html; charset=utf-8'],
  ['.js', 'text/javascript; charset=utf-8'],
  ['.css', 'text/css; charset=utf-8'],
  ['.json', 'application/json; charset=utf-8'],
  ['.webmanifest', 'application/manifest+json; charset=utf-8'],
  ['.svg', 'image/svg+xml'],
  ['.png', 'image/png'],
  ['.jpg', 'image/jpeg'],
  ['.jpeg', 'image/jpeg'],
  ['.webp', 'image/webp'],
  ['.ico', 'image/x-icon'],
  ['.txt', 'text/plain; charset=utf-8'],
]);

// Strenge Inhaltsrichtlinie für alle Seiten der App. Es gibt keine eingebetteten Skripte, keine fremden Quellen,
// keine Netzwerkverbindungen außer zum eigenen Ursprung. Bilder dürfen aus der App, aus data:/blob: (Fotovorschau) kommen.
const CSP = [
  "default-src 'none'",
  "script-src 'self'",
  "style-src 'self' 'unsafe-inline'",
  "img-src 'self' data: blob:",
  "media-src 'self' blob:",
  "font-src 'self'",
  "connect-src 'self'",
  "manifest-src 'self'",
  "worker-src 'none'",
  "object-src 'none'",
  "base-uri 'none'",
  "form-action 'none'",
  "frame-ancestors 'none'",
].join('; ');

function mimeFor(file) {
  return MIME.get(path.extname(file).toLowerCase()) || 'application/octet-stream';
}

function securityHeaders(file) {
  return {
    'Content-Type': mimeFor(file),
    'Content-Security-Policy': CSP,
    'X-Content-Type-Options': 'nosniff',
    'Referrer-Policy': 'no-referrer',
    'Cross-Origin-Opener-Policy': 'same-origin',
    'Cache-Control': 'no-store',
  };
}

/**
 * Übersetzt den Pfad einer beekeeper://app/…-Adresse in eine Datei unterhalb von `root`.
 * Gibt `null` zurück bei allem, was nicht eindeutig innerhalb von `root` liegt.
 */
function resolvePayloadPath(root, urlPath) {
  if (typeof urlPath !== 'string' || urlPath.length === 0 || urlPath[0] !== '/') return null;
  let decoded;
  try {
    decoded = decodeURIComponent(urlPath);
  } catch (_) {
    return null;
  }
  if (decoded.includes('\0') || decoded.includes('\\')) return null;
  const segments = decoded.split('/').slice(1);
  if (segments.some(segment => segment === '..' || segment === '.')) return null;
  let relative = segments.join('/');
  if (relative === '' || relative.endsWith('/')) relative += 'index.html';
  const base = path.resolve(root);
  const target = path.resolve(base, relative);
  if (target !== base && !target.startsWith(base + path.sep)) return null;
  return target;
}

function parseUrl(url) {
  try {
    return new URL(String(url));
  } catch (_) {
    return null;
  }
}

function isAppUrl(url) {
  const parsed = parseUrl(url);
  // Node lässt den Host bei nicht-„speziellen“ Schemata in Großbuchstaben stehen; Chromium kanonisiert auf Kleinbuchstaben.
  return !!parsed && parsed.protocol === `${APP_SCHEME}:` && parsed.host.toLowerCase() === APP_HOST &&
    !parsed.username && !parsed.password;
}

function isStationUrl(url) {
  const parsed = parseUrl(url);
  return !!parsed && parsed.protocol === 'http:' && parsed.hostname === '127.0.0.1' && parsed.port === '8765' &&
    !parsed.username && !parsed.password;
}

function originOf(url) {
  const parsed = parseUrl(url);
  if (!parsed) return '';
  if (isAppUrl(url)) return APP_ORIGIN;
  return parsed.origin === 'null' ? '' : parsed.origin;
}

const PERMISSIONS = new Set(['media', 'geolocation', 'notifications']);

/** Berechtigungen gibt es nur für die eigene App und die lokale Station – nie für andere Adressen. */
function permissionAllowed(permission, requestingUrl, details) {
  if (!PERMISSIONS.has(permission)) return false;
  if (!(isAppUrl(requestingUrl) || isStationUrl(requestingUrl))) return false;
  if (permission === 'media') {
    const types = details && Array.isArray(details.mediaTypes) ? details.mediaTypes : [];
    if (types.some(type => type !== 'video' && type !== 'audio')) return false;
  }
  return true;
}

/** Nur https-Adressen ohne Zugangsdaten werden an den Systembrowser übergeben. */
function externalOpenAllowed(url) {
  const parsed = parseUrl(url);
  return !!parsed && parsed.protocol === 'https:' && !parsed.username && !parsed.password && parsed.hostname.length > 0;
}

/** Innerhalb eines App-Fensters sind nur die eigene App-Adresse bzw. (im Stationsfenster) die lokale Station erlaubt. */
function navigationAllowed(url, kind) {
  return kind === 'station' ? isStationUrl(url) : isAppUrl(url);
}

module.exports = {
  APP_SCHEME, APP_HOST, APP_ORIGIN, STATION_ORIGIN, CSP,
  mimeFor, securityHeaders, resolvePayloadPath, isAppUrl, isStationUrl, originOf,
  permissionAllowed, externalOpenAllowed, navigationAllowed,
};
