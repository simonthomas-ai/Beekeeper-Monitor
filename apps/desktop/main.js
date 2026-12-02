// SPDX-License-Identifier: GPL-3.0-or-later
// SPDX-FileCopyrightText: 2026 Beekeeper3000-Mitwirkende
'use strict';
// Desktop-Hülle (Windows, macOS, Linux) für die Beekeeper-Monitor-PWA.
// Die App liefert die geprüfte PWA-Nutzlast (payload/) über die eigene Adresse beekeeper://app/ aus – ohne Netzwerk.
// Sicherheitsgrundsätze: kein Node im Seiteninhalt, abgeschottet (sandbox), strenge Inhaltsrichtlinie, Berechtigungen nur
// für die eigene App und die lokale Station, externe Links nur https und nur im Systembrowser.
const { app, BrowserWindow, Menu, protocol, session, shell, dialog, systemPreferences } = require('electron');
const fs = require('node:fs');
const path = require('node:path');
const security = require('./lib/security');

const PAYLOAD = path.join(__dirname, 'payload');
const STATION_URL = `${security.STATION_ORIGIN}/`;
const ICON = path.join(__dirname, 'icon.png');

function readBuildInfo() {
  const fallback = { mode: 'entwicklung', version: app.getVersion(), commit: 'unbekannt' };
  try {
    return { ...fallback, ...JSON.parse(fs.readFileSync(path.join(__dirname, 'build-info.json'), 'utf8')) };
  } catch (_) {
    return fallback;
  }
}
const BUILD = readBuildInfo();
// Windows ordnet Systembenachrichtigungen über diese Kennung der App zu.
if (process.platform === 'win32') app.setAppUserModelId('app.beekeeper3000.monitor');
const DRAFT = BUILD.mode !== 'release';

protocol.registerSchemesAsPrivileged([{
  scheme: security.APP_SCHEME,
  privileges: { standard: true, secure: true, supportFetchAPI: true, stream: true },
}]);

const stationWindows = new Set();
let mainWindow = null;

function webPreferences() {
  return {
    contextIsolation: true,
    nodeIntegration: false,
    sandbox: true,
    webSecurity: true,
    allowRunningInsecureContent: false,
    spellcheck: false,
    webviewTag: false,
    devTools: !app.isPackaged,
  };
}

function title(base) {
  return DRAFT ? `${base} – ENTWURF (nicht weitergeben)` : base;
}

function guardWindow(win, kind) {
  const contents = win.webContents;
  contents.setWindowOpenHandler(({ url }) => {
    if (security.externalOpenAllowed(url)) shell.openExternal(url);
    return { action: 'deny' };
  });
  const block = (event, url) => {
    if (security.navigationAllowed(url, kind)) return;
    event.preventDefault();
    if (security.externalOpenAllowed(url)) shell.openExternal(url);
  };
  contents.on('will-navigate', block);
  contents.on('will-frame-navigate', block);
  contents.on('page-title-updated', (event, pageTitle) => {
    event.preventDefault();
    win.setTitle(title(pageTitle || 'Beekeeper Monitor'));
  });
  contents.on('render-process-gone', (_event, details) => {
    dialog.showErrorBox('Beekeeper Monitor', `Die Anzeige wurde beendet (${details.reason}). Bitte die App neu starten.`);
  });
}

function createMainWindow() {
  mainWindow = new BrowserWindow({
    width: 1100, height: 820, minWidth: 360, minHeight: 480,
    backgroundColor: '#f5f8f3', icon: ICON, title: title('Beekeeper Monitor'),
    webPreferences: webPreferences(),
  });
  guardWindow(mainWindow, 'app');
  mainWindow.on('closed', () => { mainWindow = null; });
  mainWindow.loadURL(`${security.APP_ORIGIN}/`);
}

function openStation() {
  const win = new BrowserWindow({
    width: 1100, height: 820, minWidth: 360, minHeight: 480,
    backgroundColor: '#f5f8f3', icon: ICON, title: title('Beekeeper Monitor – lokale Station'),
    webPreferences: webPreferences(),
  });
  stationWindows.add(win);
  win.on('closed', () => stationWindows.delete(win));
  guardWindow(win, 'station');
  win.webContents.on('did-fail-load', (_event, code, description, url, isMainFrame) => {
    if (!isMainFrame || code === -3) return; // -3 = abgebrochen (z. B. durch erneutes Laden)
    dialog.showMessageBox(win, {
      type: 'warning', title: 'Keine lokale Station erreichbar',
      message: `Unter ${STATION_URL} antwortet keine Station.`,
      detail: `Starte zuerst den lokalen BeeKeeper-Empfang auf diesem Computer (${description}).`,
    }).finally(() => { if (!win.isDestroyed()) win.close(); });
  });
  win.loadURL(STATION_URL);
}

function showAbout() {
  const modeText = { release: 'Release', vorschau: 'Vorschau (Rechtstexte vollständig, kein Release geprüft)',
                     entwurf: 'ENTWURF – Impressum/Datenschutz enthalten noch Platzhalter, nicht weitergeben',
                     entwicklung: 'Entwicklung' }[BUILD.mode] || BUILD.mode;
  dialog.showMessageBox({
    type: 'info', title: 'Über Beekeeper Monitor', message: `Beekeeper Monitor ${BUILD.version}`,
    detail: [
      'Offlinefähiges Beobachtungsprotokoll für Imker. Alle Daten bleiben auf diesem Gerät.',
      'Die KI-Erkennung ist in dieser Version NICHT freigegeben; Warnungen sind unbestätigte Verdachtsfälle.',
      '',
      `Build: ${modeText}`,
      `Quellstand: ${String(BUILD.commit).slice(0, 12)}`,
      `Electron ${process.versions.electron} · Chromium ${process.versions.chrome}`,
    ].join('\n'),
  });
}

function goTo(page) {
  if (!mainWindow) createMainWindow();
  else mainWindow.focus();
  mainWindow.loadURL(`${security.APP_ORIGIN}/${page}`);
}

function buildMenu() {
  const mac = process.platform === 'darwin';
  const template = [
    ...(mac ? [{ role: 'appMenu' }] : [{ label: 'Datei', submenu: [{ role: 'quit', label: 'Beenden' }] }]),
    { label: 'Bearbeiten', submenu: [{ role: 'undo', label: 'Rückgängig' }, { role: 'redo', label: 'Wiederholen' }, { type: 'separator' },
      { role: 'cut', label: 'Ausschneiden' }, { role: 'copy', label: 'Kopieren' }, { role: 'paste', label: 'Einfügen' },
      { role: 'selectAll', label: 'Alles auswählen' }] },
    { label: 'Ansicht', submenu: [{ role: 'reload', label: 'Neu laden' }, { role: 'togglefullscreen', label: 'Vollbild' }, { type: 'separator' },
      { role: 'zoomIn', label: 'Vergrößern' }, { role: 'zoomOut', label: 'Verkleinern' }, { role: 'resetZoom', label: 'Originalgröße' }] },
    { label: 'Station', submenu: [
      { label: `Lokale Station öffnen (${security.STATION_ORIGIN})`, click: openStation },
      { label: 'Beobachtungsbuch', click: () => goTo('') },
    ] },
    { label: 'Hilfe', submenu: [
      { label: 'Datenschutz', click: () => goTo('datenschutz.html') },
      { label: 'Impressum', click: () => goTo('impressum.html') },
      { type: 'separator' },
      { label: 'Über Beekeeper Monitor', click: showAbout },
    ] },
  ];
  Menu.setApplicationMenu(Menu.buildFromTemplate(template));
}

async function askMacMediaAccess(details) {
  if (process.platform !== 'darwin') return true;
  const wanted = Array.isArray(details && details.mediaTypes) ? details.mediaTypes : [];
  for (const type of wanted) {
    const kind = type === 'video' ? 'camera' : type === 'audio' ? 'microphone' : null;
    if (kind && !(await systemPreferences.askForMediaAccess(kind))) return false;
  }
  return true;
}

function configureSession() {
  const ses = session.defaultSession;
  ses.setPermissionRequestHandler((_contents, permission, callback, details) => {
    const url = (details && details.requestingUrl) || _contents.getURL();
    if (!security.permissionAllowed(permission, url, details)) { callback(false); return; }
    if (permission === 'media') askMacMediaAccess(details).then(callback, () => callback(false));
    else callback(true);
  });
  ses.setPermissionCheckHandler((_contents, permission, requestingOrigin, details) => {
    const url = (details && details.requestingUrl) || requestingOrigin;
    return security.permissionAllowed(permission, url, details);
  });
  ses.on('will-download', (_event, item) => {
    item.setSaveDialogOptions({
      title: 'Datei speichern',
      defaultPath: path.join(app.getPath('downloads'), path.basename(item.getFilename() || 'download')),
    });
  });
  protocol.handle(security.APP_SCHEME, async request => {
    const url = new URL(request.url);
    const file = security.isAppUrl(request.url) ? security.resolvePayloadPath(PAYLOAD, url.pathname) : null;
    const notFound = () => new Response('Nicht gefunden', { status: 404, headers: { 'Content-Type': 'text/plain; charset=utf-8',
      'X-Content-Type-Options': 'nosniff' } });
    if (!file || !['GET', 'HEAD'].includes(request.method)) return notFound();
    try {
      const body = await fs.promises.readFile(file);
      return new Response(request.method === 'HEAD' ? null : body, { status: 200, headers: security.securityHeaders(file) });
    } catch (_) {
      return notFound();
    }
  });
}

if (!app.requestSingleInstanceLock()) {
  app.quit();
} else {
  app.on('second-instance', () => {
    if (mainWindow) { if (mainWindow.isMinimized()) mainWindow.restore(); mainWindow.focus(); }
  });
  app.on('web-contents-created', (_event, contents) => {
    contents.on('will-attach-webview', event => event.preventDefault());
  });
  app.whenReady().then(() => {
    configureSession();
    buildMenu();
    createMainWindow();
    app.on('activate', () => { if (BrowserWindow.getAllWindows().length === 0) createMainWindow(); });
  });
  app.on('window-all-closed', () => { if (process.platform !== 'darwin') app.quit(); });
}
