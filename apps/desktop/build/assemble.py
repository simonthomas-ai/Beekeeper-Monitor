#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Beekeeper3000-Mitwirkende
"""Baut die Desktop-Pakete (Windows, macOS, Linux; x64 und arm64) aus der geprüften PWA-Nutzlast und der Electron-Laufzeit.

Ablauf je Ziel: Electron-Zip laden → SHA-256 gegen die mitgelieferte checksums.json prüfen → entpacken → App als app.asar
einsetzen (Nutzlast + Hülle + build-info.json) → umbenennen → verpacken. Alles ohne Anmeldung, nur mit freien Werkzeugen
(Python, makensis, dpkg-deb, rcodesign). Die Zeitstempel der Pakete sind fest (UTC, Zeit des Quell-Commits), es werden keine
Rechner- oder Benutzernamen eingetragen.

Aufruf:
  python3 apps/desktop/build/assemble.py --payload apps/desktop/payload --out apps/dist [--targets linux-x64,win-arm64 …]
Voraussetzung: `npm install` in apps/desktop (liefert electron/checksums.json und @electron/asar).
"""
import argparse
import gzip
import hashlib
import io
import json
import os
import plistlib
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
import urllib.request
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
DESKTOP = HERE.parent
REPO = DESKTOP.parent.parent
ASSETS = REPO / "apps" / "assets" / "desktop"

ELECTRON_VERSION = json.loads((DESKTOP / "node_modules" / "electron" / "package.json").read_text())["version"] \
    if (DESKTOP / "node_modules" / "electron" / "package.json").exists() else "45.5.0"
APP_NAME = "Beekeeper Monitor"
SLUG = "beekeeper-monitor"
BUNDLE_ID = "app.beekeeper3000.monitor"
PUBLISHER = "Beekeeper3000-Mitwirkende"
MAINTAINER = f"{PUBLISHER} <noreply@beekeeper3000.invalid>"
TARGETS = {
    "win-x64": ("win32", "x64"), "win-arm64": ("win32", "arm64"),
    "mac-x64": ("darwin", "x64"), "mac-arm64": ("darwin", "arm64"),
    "linux-x64": ("linux", "x64"), "linux-arm64": ("linux", "arm64"),
}
DEB_ARCH = {"x64": "amd64", "arm64": "arm64"}


class BuildError(RuntimeError):
    pass


def run(cmd, **kwargs):
    kwargs.setdefault("check", True)
    kwargs.setdefault("timeout", 1800)
    return subprocess.run([str(part) for part in cmd], **kwargs)


# ───────────────────────────── Eingaben ─────────────────────────────

def source_epoch():
    """Fester Zeitstempel (UTC): Zeit des Quell-Commits, sonst 2026-01-01."""
    try:
        out = subprocess.run(["git", "-C", str(REPO), "log", "-1", "--format=%ct"], capture_output=True, text=True, check=True)
        return int(out.stdout.strip())
    except Exception:
        return 1767225600


def load_payload_info(payload):
    manifest = json.loads((payload / "payload-manifest.json").read_text(encoding="utf-8"))
    return manifest


def download_electron(plat, arch, cache):
    name = f"electron-v{ELECTRON_VERSION}-{plat}-{arch}.zip"
    target = cache / name
    checksums = json.loads((DESKTOP / "node_modules" / "electron" / "checksums.json").read_text())
    if name not in checksums:
        raise BuildError(f"{name} steht nicht in checksums.json")
    expected = checksums[name]
    if not target.exists():
        url = f"https://github.com/electron/electron/releases/download/v{ELECTRON_VERSION}/{name}"
        cache.mkdir(parents=True, exist_ok=True)
        part = target.with_suffix(".part")
        print(f"  lade {name} …", flush=True)
        run(["curl", "-fsSL", "--retry", "3", "-o", part, url], timeout=900)
        part.rename(target)
    digest = hashlib.sha256(target.read_bytes()).hexdigest()
    if digest != expected:
        target.unlink()
        raise BuildError(f"Prüfsumme von {name} stimmt nicht: {digest} ≠ {expected}")
    return target


def unzip_keep_modes(archive, dest):
    """Entpackt unter Erhalt von Rechten und Symlinks (macOS-Pakete bestehen daraus)."""
    with zipfile.ZipFile(archive) as zf:
        for info in zf.infolist():
            target = dest / info.filename
            mode = (info.external_attr >> 16) & 0xFFFF
            if info.is_dir():
                target.mkdir(parents=True, exist_ok=True)
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            if stat.S_ISLNK(mode):
                link = zf.read(info).decode("utf-8")
                if target.exists() or target.is_symlink():
                    target.unlink()
                os.symlink(link, target)
                continue
            with zf.open(info) as src, open(target, "wb") as out:
                shutil.copyfileobj(src, out)
            if mode:
                os.chmod(target, mode & 0o7777)


# ───────────────────────────── App-Archiv ─────────────────────────────

def build_asar(payload, info, version, workdir):
    """Packt Hülle + Nutzlast zu app.asar. Liefert den Pfad."""
    app = workdir / "app"
    shutil.copytree(DESKTOP / "lib", app / "lib")
    shutil.copy2(DESKTOP / "main.js", app / "main.js")
    shutil.copy2(DESKTOP / "icon.png", app / "icon.png")
    shutil.copytree(payload, app / "payload")
    pkg = {"name": SLUG, "productName": APP_NAME, "version": version, "main": "main.js", "license": "GPL-3.0-or-later",
           "description": "Offlinefähiges Beobachtungsprotokoll für Imker (Beekeeper Monitor)", "author": PUBLISHER}
    (app / "package.json").write_text(json.dumps(pkg, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    build_info = {"mode": info["mode"], "version": version, "commit": info.get("source_commit", "unbekannt"),
                  "electron": ELECTRON_VERSION, "legal_complete": info.get("legal_complete", False)}
    (app / "build-info.json").write_text(json.dumps(build_info, indent=2) + "\n", encoding="utf-8")
    for license_name in ("LICENSE", "COPYING"):
        if (REPO / license_name).exists():
            shutil.copy2(REPO / license_name, app / license_name)
            break
    epoch = source_epoch()
    for path in [app, *app.rglob("*")]:
        os.utime(path, (epoch, epoch))
    asar = workdir / "app.asar"
    run([DESKTOP / "node_modules" / ".bin" / "asar", "pack", app, asar], env={**os.environ, "NODE_OPTIONS": ""})
    return asar, build_info


def install_app(resources, asar):
    default = resources / "default_app.asar"
    if default.exists():
        default.unlink()
    shutil.copy2(asar, resources / "app.asar")


def notice_text(info):
    if info["mode"] == "release":
        return None
    return ("ENTWURF – NICHT WEITERGEBEN\n\nDieses Paket wurde aus einem Stand gebaut, dessen Impressum/Datenschutzerklärung noch\n"
            "Platzhalter enthalten. Es dient nur zum Ausprobieren durch die Projektbeteiligten. Vor einer Weitergabe müssen die\n"
            "Rechtstexte vollständig sein (siehe docs/DEPLOYMENT.md).\n")


# ───────────────────────────── Verpacken ─────────────────────────────

def all_entries(tree):
    """(relativer Pfad, absoluter Pfad) für Verzeichnisse, Dateien und Symlinks in stabiler Reihenfolge."""
    out = []
    for root, dirs, files in os.walk(tree):
        dirs.sort()
        for name in sorted(dirs + files):
            full = Path(root) / name
            out.append((full.relative_to(tree).as_posix(), full))
    return sorted(out, key=lambda item: item[0])


def make_zip(tree, out, prefix, epoch):
    stamp = max(epoch, 315532800)  # ZIP kann nichts vor 1980
    date_time = tuple(__import__("time").gmtime(stamp))[:6]
    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for rel, full in all_entries(tree):
            name = f"{prefix}/{rel}" if prefix else rel
            st = os.lstat(full)
            if stat.S_ISLNK(st.st_mode):
                info = zipfile.ZipInfo(name, date_time)
                info.create_system = 3
                info.external_attr = (stat.S_IFLNK | 0o755) << 16
                zf.writestr(info, os.readlink(full))
            elif stat.S_ISDIR(st.st_mode):
                info = zipfile.ZipInfo(name + "/", date_time)
                info.create_system = 3
                info.external_attr = ((stat.S_IFDIR | 0o755) << 16) | 0x10
                zf.writestr(info, b"")
            else:
                info = zipfile.ZipInfo(name, date_time)
                info.create_system = 3
                info.compress_type = zipfile.ZIP_DEFLATED
                executable = bool(st.st_mode & 0o111)
                info.external_attr = (stat.S_IFREG | (0o755 if executable else 0o644)) << 16
                with open(full, "rb") as handle:
                    zf.writestr(info, handle.read(), compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)


def make_tar_gz(tree, out, prefix, epoch, setuid=()):
    out.parent.mkdir(parents=True, exist_ok=True)

    def normalise(member):
        member.uid = member.gid = 0
        member.uname = member.gname = "root"
        member.mtime = epoch
        if member.isdir():
            member.mode = 0o755
        elif member.issym():
            member.mode = 0o777
        else:
            member.mode = 0o755 if member.mode & 0o111 else 0o644
        return member

    raw = io.BytesIO()
    with tarfile.open(fileobj=raw, mode="w", format=tarfile.PAX_FORMAT) as tf:
        top = tarfile.TarInfo(prefix)
        top.type = tarfile.DIRTYPE
        tf.addfile(normalise(top))
        for rel, full in all_entries(tree):
            member = tf.gettarinfo(str(full), arcname=f"{prefix}/{rel}")
            tf.addfile(normalise(member), open(full, "rb") if member.isreg() else None)
    with open(out, "wb") as handle, gzip.GzipFile(filename="", mode="wb", fileobj=handle, mtime=0, compresslevel=9) as gz:
        gz.write(raw.getvalue())


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def label(info):
    return "ENTWURF-" if info["mode"] != "release" else ""


# ───────────────────────────── Linux ─────────────────────────────

DESKTOP_FILE = f"""[Desktop Entry]
Type=Application
Name={APP_NAME}
GenericName=Beobachtungsprotokoll für Imker
Comment=Offlinefähiges Beobachtungsprotokoll zur Asiatischen Hornisse – alle Daten bleiben auf diesem Gerät
Exec=@EXEC@ %U
Icon=@ICON@
Terminal=false
Categories=Utility;Science;
StartupWMClass={APP_NAME}
Keywords=Imker;Hornisse;Vespa velutina;Beobachtung;
"""

INSTALL_SH = r"""#!/bin/sh
# Installiert Beekeeper Monitor für den aktuellen Benutzer (oder mit --system für alle, dann als root).
# Ohne Administratorrechte kann der Abschottungsmechanismus von Chromium je nach Distribution fehlen (siehe README-LINUX.txt).
set -eu
HERE=$(cd "$(dirname "$0")" && pwd)
MODE=user
case "${1:-}" in
  --system) MODE=system ;;
  --uninstall) MODE=uninstall ;;
  "" ) ;;
  *) echo "Aufruf: $0 [--system|--uninstall]"; exit 2 ;;
esac
if [ "$MODE" = system ]; then
  PREFIX=/opt/beekeeper-monitor; APPS=/usr/share/applications; ICONS=/usr/share/icons/hicolor; BIN=/usr/local/bin
else
  PREFIX="${XDG_DATA_HOME:-$HOME/.local/share}/beekeeper-monitor"; APPS="${XDG_DATA_HOME:-$HOME/.local/share}/applications"
  ICONS="${XDG_DATA_HOME:-$HOME/.local/share}/icons/hicolor"; BIN="$HOME/.local/bin"
fi
if [ "$MODE" = uninstall ]; then
  DATA="${XDG_DATA_HOME:-$HOME/.local/share}"
  rm -rf "$DATA/beekeeper-monitor" "$DATA/applications/beekeeper-monitor.desktop" "$HOME/.local/bin/beekeeper-monitor"
  for size in 16 24 32 48 64 128 256 512; do rm -f "$DATA/icons/hicolor/${size}x${size}/apps/beekeeper-monitor.png"; done
  echo "Entfernt. Deine Beobachtungen bleiben unter ~/.config/Beekeeper Monitor erhalten (Ordner bei Bedarf selbst löschen)."
  exit 0
fi
mkdir -p "$PREFIX" "$APPS" "$BIN"
cp -a "$HERE/app/." "$PREFIX/"
for size in 16 24 32 48 64 128 256 512; do
  mkdir -p "$ICONS/${size}x${size}/apps"
  cp "$HERE/icons/icon-$size.png" "$ICONS/${size}x${size}/apps/beekeeper-monitor.png"
done
sed -e "s#@EXEC@#$PREFIX/beekeeper-monitor#" -e "s#@ICON@#beekeeper-monitor#" "$HERE/beekeeper-monitor.desktop" > "$APPS/beekeeper-monitor.desktop"
ln -sf "$PREFIX/beekeeper-monitor" "$BIN/beekeeper-monitor"
if [ "$MODE" = system ]; then chown root:root "$PREFIX/chrome-sandbox"; chmod 4755 "$PREFIX/chrome-sandbox"; fi
echo "Installiert nach $PREFIX"
if [ "$MODE" = user ]; then
  echo "Falls der Start mit „The SUID sandbox helper binary was found, but is not configured correctly“ abbricht, einmalig ausführen:"
  echo "  sudo chown root:root '$PREFIX/chrome-sandbox' && sudo chmod 4755 '$PREFIX/chrome-sandbox'"
fi
"""

README_LINUX = """Beekeeper Monitor – Linux (allgemeines Archiv)
================================================

Installation für den eigenen Benutzer:   sh install.sh
Installation für alle (als root):        sudo sh install.sh --system
Entfernen:                               sh install.sh --uninstall

Ohne Installation: app/beekeeper-monitor direkt starten.

Abschottung (Sandbox): Chromium schottet Webinhalte ab. Das funktioniert entweder über „unprivilegierte Benutzer-Namensräume“
(auf vielen Distributionen vorhanden) oder über die Hilfsdatei chrome-sandbox mit Root-Besitz und Rechten 4755. Auf Ubuntu ab 24.04
sind Benutzer-Namensräume eingeschränkt – dann einmalig:
    sudo chown root:root app/chrome-sandbox && sudo chmod 4755 app/chrome-sandbox
Die Abschottung wird NICHT stillschweigend abgeschaltet.

Für Debian/Ubuntu/Mint gibt es zusätzlich ein .deb-Paket (setzt die Rechte selbst).
"""


def build_linux(target, arch, info, version, asar, out_dir, work, epoch):
    tree = work / "tree"
    unzip_keep_modes(download_electron("linux", arch, CACHE), tree)
    install_app(tree / "resources", asar)
    exe = tree / SLUG
    (tree / "electron").rename(exe)
    for junk in ("LICENSE", "version"):
        pass
    notice = notice_text(info)
    produced = []
    base = f"Beekeeper-Monitor-{label(info)}{version}-linux-{arch}"
    # --- .deb
    pkgroot = work / "deb"
    (pkgroot / "opt").mkdir(parents=True)
    shutil.copytree(tree, pkgroot / "opt" / SLUG, symlinks=True)
    (pkgroot / "usr" / "bin").mkdir(parents=True)
    os.symlink(f"/opt/{SLUG}/{SLUG}", pkgroot / "usr" / "bin" / SLUG)
    apps = pkgroot / "usr" / "share" / "applications"
    apps.mkdir(parents=True)
    (apps / f"{SLUG}.desktop").write_text(DESKTOP_FILE.replace("@EXEC@", f"/opt/{SLUG}/{SLUG}").replace("@ICON@", SLUG), encoding="utf-8")
    for size in (16, 24, 32, 48, 64, 128, 256, 512):
        icon_dir = pkgroot / "usr" / "share" / "icons" / "hicolor" / f"{size}x{size}" / "apps"
        icon_dir.mkdir(parents=True)
        shutil.copy2(ASSETS / f"icon-{size}.png", icon_dir / f"{SLUG}.png")
    doc = pkgroot / "usr" / "share" / "doc" / SLUG
    doc.mkdir(parents=True)
    (doc / "copyright").write_text(
        "Format: https://www.debian.org/doc/packaging-manuals/copyright-format/1.0/\n"
        f"Upstream-Name: {APP_NAME}\nSource: https://github.com/simonthomas-ai/Beekeeper-Monitor\n\n"
        f"Files: opt/{SLUG}/resources/app.asar\nCopyright: 2026 {PUBLISHER}\nLicense: GPL-3+\n\n"
        "Files: *\nCopyright: Electron-Mitwirkende, Chromium-Autoren und weitere (siehe LICENSES.chromium.html und LICENSE)\n"
        "License: MIT and others\n\n"
        "License: GPL-3+\n Die vollständige Lizenz steht in /usr/share/common-licenses/GPL-3.\n", encoding="utf-8")
    if notice:
        (doc / "ENTWURF-NICHT-WEITERGEBEN.txt").write_text(notice, encoding="utf-8")
    debian = pkgroot / "DEBIAN"
    debian.mkdir()
    size_kb = sum(f.stat().st_size for f in pkgroot.rglob("*") if f.is_file() and not f.is_symlink()) // 1024
    deb_version = version + ("~entwurf" if info["mode"] != "release" else "")
    (debian / "control").write_text(
        f"Package: {SLUG}\nVersion: {deb_version}\nSection: utils\nPriority: optional\nArchitecture: {DEB_ARCH[arch]}\n"
        f"Installed-Size: {size_kb}\nMaintainer: {MAINTAINER}\n"
        "Depends: libgtk-3-0 | libgtk-3-0t64, libnotify4, libnss3, libxss1, libxtst6, xdg-utils, "
        "libatspi2.0-0 | libatspi2.0-0t64, libuuid1, libsecret-1-0 | libsecret-1-0t64, libasound2 | libasound2t64\n"
        "Homepage: https://github.com/simonthomas-ai/Beekeeper-Monitor\n"
        "Description: Offlinefähiges Beobachtungsprotokoll für Imker (Asiatische Hornisse)\n"
        " Beekeeper Monitor führt ein lokales Beobachtungsbuch mit Fotos und Standort, Sicherung/Wiederherstellung,\n"
        " Kamera- und Mikrofon-Test sowie Warnungen. Alle Daten bleiben auf diesem Gerät. Die KI-Erkennung ist in dieser\n"
        " Version nicht freigegeben; Warnungen sind unbestätigte Verdachtsfälle.\n", encoding="utf-8")
    postinst = debian / "postinst"
    postinst.write_text(
        "#!/bin/sh\nset -e\n"
        f"chown root:root /opt/{SLUG}/chrome-sandbox\nchmod 4755 /opt/{SLUG}/chrome-sandbox\n"
        "if command -v update-desktop-database >/dev/null 2>&1; then update-desktop-database -q /usr/share/applications || true; fi\n"
        "if command -v gtk-update-icon-cache >/dev/null 2>&1; then gtk-update-icon-cache -q -t -f /usr/share/icons/hicolor || true; fi\n"
        "exit 0\n", encoding="utf-8")
    os.chmod(postinst, 0o755)
    for path in [pkgroot, *pkgroot.rglob("*")]:
        if not path.is_symlink():
            os.utime(path, (epoch, epoch))
    deb = out_dir / f"{base}.deb"
    run(["dpkg-deb", "--root-owner-group", "-Zxz", "--build", pkgroot, deb], env={**os.environ, "SOURCE_DATE_EPOCH": str(epoch)})
    produced.append(deb)
    # --- tar.gz
    tgz_root = work / "tgz"
    shutil.copytree(tree, tgz_root / "app", symlinks=True)
    (tgz_root / "icons").mkdir()
    for size in (16, 24, 32, 48, 64, 128, 256, 512):
        shutil.copy2(ASSETS / f"icon-{size}.png", tgz_root / "icons" / f"icon-{size}.png")
    (tgz_root / "beekeeper-monitor.desktop").write_text(DESKTOP_FILE, encoding="utf-8")
    (tgz_root / "install.sh").write_text(INSTALL_SH, encoding="utf-8")
    os.chmod(tgz_root / "install.sh", 0o755)
    (tgz_root / "README-LINUX.txt").write_text(README_LINUX, encoding="utf-8")
    if notice:
        (tgz_root / "ENTWURF-NICHT-WEITERGEBEN.txt").write_text(notice, encoding="utf-8")
    tgz = out_dir / f"{base}.tar.gz"
    make_tar_gz(tgz_root, tgz, base, epoch)
    produced.append(tgz)
    return produced


# ───────────────────────────── Windows ─────────────────────────────

NSIS = r"""Unicode true
SetCompressor /SOLID lzma
!include "MUI2.nsh"
!define APPNAME "{app}"
!define APPVERSION "{version}"
!define EXE "{exe}"
Name "${{APPNAME}} ${{APPVERSION}}{draft}"
OutFile "{out}"
InstallDir "$LOCALAPPDATA\Programs\${{APPNAME}}"
RequestExecutionLevel user
VIProductVersion "{numeric}"
VIAddVersionKey /LANG=1031 "ProductName" "${{APPNAME}}"
VIAddVersionKey /LANG=1031 "FileDescription" "${{APPNAME}} Installer"
VIAddVersionKey /LANG=1031 "FileVersion" "${{APPVERSION}}"
VIAddVersionKey /LANG=1031 "CompanyName" "{publisher}"
VIAddVersionKey /LANG=1031 "LegalCopyright" "GPL-3.0-or-later"
!define MUI_ICON "{icon}"
!define MUI_UNICON "{icon}"
!define MUI_FINISHPAGE_RUN "$INSTDIR\${{EXE}}"
!define MUI_FINISHPAGE_RUN_TEXT "${{APPNAME}} jetzt starten"
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "German"

Section "Install"
  SetOutPath "$INSTDIR"
  File /r "{tree}\*.*"
  File "{icon}"
  WriteUninstaller "$INSTDIR\Uninstall.exe"
  CreateShortCut "$SMPROGRAMS\${{APPNAME}}.lnk" "$INSTDIR\${{EXE}}" "" "$INSTDIR\icon.ico"
  CreateShortCut "$DESKTOP\${{APPNAME}}.lnk" "$INSTDIR\${{EXE}}" "" "$INSTDIR\icon.ico"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\BeekeeperMonitor" "DisplayName" "${{APPNAME}}"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\BeekeeperMonitor" "DisplayVersion" "${{APPVERSION}}"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\BeekeeperMonitor" "Publisher" "{publisher}"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\BeekeeperMonitor" "DisplayIcon" "$INSTDIR\icon.ico"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\BeekeeperMonitor" "InstallLocation" "$INSTDIR"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\BeekeeperMonitor" "UninstallString" '"$INSTDIR\Uninstall.exe"'
  WriteRegDWORD HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\BeekeeperMonitor" "NoModify" 1
  WriteRegDWORD HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\BeekeeperMonitor" "NoRepair" 1
SectionEnd

Section "Uninstall"
  ; Nur löschen, wenn es wirklich unsere Installation ist (kein Löschen fremder Ordner).
  IfFileExists "$INSTDIR\${{EXE}}" 0 skip
  IfFileExists "$INSTDIR\resources\app.asar" 0 skip
    RMDir /r "$INSTDIR"
  skip:
  Delete "$SMPROGRAMS\${{APPNAME}}.lnk"
  Delete "$DESKTOP\${{APPNAME}}.lnk"
  DeleteRegKey HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\BeekeeperMonitor"
SectionEnd
"""


def numeric_version(version):
    parts = [int(p) for p in version.split(".")[:3]]
    while len(parts) < 3:
        parts.append(0)
    return ".".join(map(str, parts)) + ".0"


def build_windows(target, arch, info, version, asar, out_dir, work, epoch):
    tree = work / "tree"
    unzip_keep_modes(download_electron("win32", arch, CACHE), tree)
    install_app(tree / "resources", asar)
    exe_name = f"{APP_NAME}.exe"
    (tree / "electron.exe").rename(tree / exe_name)
    notice = notice_text(info)
    if notice:
        (tree / "ENTWURF-NICHT-WEITERGEBEN.txt").write_text(notice, encoding="utf-8")
    for path in [tree, *tree.rglob("*")]:
        os.utime(path, (epoch, epoch))
    base = f"Beekeeper-Monitor-{label(info)}{version}-windows-{arch}"
    produced = []
    portable = out_dir / f"{base}-portabel.zip"
    make_zip(tree, portable, f"{APP_NAME}", epoch)
    produced.append(portable)
    setup = out_dir / f"{base}-Setup.exe"
    script = NSIS.format(app=APP_NAME, version=version, exe=exe_name, out=setup, publisher=PUBLISHER, numeric=numeric_version(version),
                         icon=ASSETS / "icon.ico", tree=tree, draft=" – ENTWURF" if info["mode"] != "release" else "")
    script_path = work / "installer.nsi"
    script_path.write_text(script, encoding="utf-8")
    run(["makensis", "-V2", script_path], env={**os.environ, "SOURCE_DATE_EPOCH": str(epoch)})
    produced.append(setup)
    return produced


# ───────────────────────────── macOS ─────────────────────────────

MAC_USAGE = {
    "NSCameraUsageDescription": "Beekeeper Monitor nutzt die Kamera nur für die Vorschau und einzelne, von dir ausgelöste Testbilder.",
    "NSMicrophoneUsageDescription": "Beekeeper Monitor nutzt das Mikrofon nur für den lokalen Pegeltest; es wird nichts aufgezeichnet.",
    "NSLocationWhenInUseUsageDescription": "Beekeeper Monitor fragt den Standort nur, wenn du ihn für eine Beobachtung ausdrücklich auswählst.",
    "NSLocationUsageDescription": "Beekeeper Monitor fragt den Standort nur, wenn du ihn für eine Beobachtung ausdrücklich auswählst.",
}


def build_mac(target, arch, info, version, asar, out_dir, work, epoch):
    tree = work / "tree"
    unzip_keep_modes(download_electron("darwin", arch, CACHE), tree)
    app = tree / "Electron.app"
    new_app = tree / f"{APP_NAME}.app"
    app.rename(new_app)
    contents = new_app / "Contents"
    install_app(contents / "Resources", asar)
    (contents / "MacOS" / "Electron").rename(contents / "MacOS" / APP_NAME)
    plist_path = contents / "Info.plist"
    plist = plistlib.loads(plist_path.read_bytes())
    old_icon = contents / "Resources" / plist.get("CFBundleIconFile", "electron.icns")
    if old_icon.exists():
        old_icon.unlink()
    shutil.copy2(ASSETS / "icon.icns", contents / "Resources" / "icon.icns")
    plist.update({
        "CFBundleName": APP_NAME, "CFBundleDisplayName": APP_NAME, "CFBundleExecutable": APP_NAME,
        "CFBundleIdentifier": BUNDLE_ID, "CFBundleIconFile": "icon.icns", "CFBundleShortVersionString": version,
        "CFBundleVersion": version, "LSApplicationCategoryType": "public.app-category.utilities",
        "NSHumanReadableCopyright": f"GPL-3.0-or-later – {PUBLISHER}", "NSHighResolutionCapable": True,
        **MAC_USAGE,
    })
    plist.pop("ElectronAsarIntegrity", None)
    plist_path.write_bytes(plistlib.dumps(plist, fmt=plistlib.FMT_XML, sort_keys=True))
    notice = notice_text(info)
    if notice:
        (tree / "ENTWURF-NICHT-WEITERGEBEN.txt").write_text(notice, encoding="utf-8")
    (tree / "ERSTER-START-macOS.txt").write_text(
        "Beekeeper Monitor – erster Start unter macOS\n\n"
        "Die App ist nicht mit einem Apple-Entwicklerzertifikat signiert und nicht von Apple geprüft (nur ad-hoc signiert).\n"
        "Deshalb blockiert macOS den ersten Start:\n"
        "  1. Beekeeper Monitor.app in den Ordner „Programme“ ziehen.\n"
        "  2. Mit Rechtsklick → „Öffnen“ starten und die Rückfrage bestätigen\n"
        "     (macOS 15 und neuer: Systemeinstellungen → Datenschutz & Sicherheit → „Trotzdem öffnen“).\n"
        "  Alternativ im Terminal:  xattr -dr com.apple.quarantine \"/Applications/Beekeeper Monitor.app\"\n", encoding="utf-8")
    sign_mac(new_app)
    for path in [tree, *tree.rglob("*")]:
        if not path.is_symlink():
            os.utime(path, (epoch, epoch))
    out = out_dir / f"Beekeeper-Monitor-{label(info)}{version}-macos-{arch}.zip"
    make_zip(tree, out, "", epoch)
    return [out]


def sign_mac(app):
    tool = shutil.which("rcodesign") or os.environ.get("RCODESIGN")
    if not tool:
        raise BuildError("rcodesign fehlt (freies Werkzeug für ad-hoc-Signaturen, https://github.com/indygreg/apple-platform-rs)")
    run([tool, "sign", app], timeout=900)


# ───────────────────────────── Ablauf ─────────────────────────────

CACHE = Path(os.environ.get("ELECTRON_CACHE", Path(tempfile.gettempdir()) / "beekeeper-electron-cache"))


def main():
    global CACHE
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--payload", type=Path, default=DESKTOP / "payload")
    parser.add_argument("--out", type=Path, default=REPO / "apps" / "dist")
    parser.add_argument("--targets", default=",".join(TARGETS))
    parser.add_argument("--version", default=json.loads((DESKTOP / "package.json").read_text())["version"])
    parser.add_argument("--cache", type=Path, default=CACHE)
    args = parser.parse_args()
    CACHE = args.cache
    wanted = [t.strip() for t in args.targets.split(",") if t.strip()]
    unknown = [t for t in wanted if t not in TARGETS]
    if unknown:
        raise SystemExit(f"Unbekanntes Ziel: {', '.join(unknown)} (gültig: {', '.join(TARGETS)})")
    info = load_payload_info(args.payload)
    epoch = source_epoch()
    args.out = args.out.resolve()
    args.payload = args.payload.resolve()
    args.out.mkdir(parents=True, exist_ok=True)
    builders = {"win32": build_windows, "darwin": build_mac, "linux": build_linux}
    produced = []
    with tempfile.TemporaryDirectory(prefix="bm-asar-") as asar_work:
        asar, build_info = build_asar(args.payload, info, args.version, Path(asar_work))
        print(f"app.asar: {asar.stat().st_size // 1024} KiB, Modus {build_info['mode']}, Quelle {str(build_info['commit'])[:12]}")
        for name in wanted:
            plat, arch = TARGETS[name]
            print(f"→ {name}", flush=True)
            with tempfile.TemporaryDirectory(prefix=f"bm-{name}-") as work_dir:
                produced += builders[plat](name, arch, info, args.version, asar, args.out, Path(work_dir), epoch)
    for path in produced:
        print(f"  {sha256_file(path)}  {path.name}  ({path.stat().st_size // 1024 // 1024} MiB)")


if __name__ == "__main__":
    try:
        main()
    except BuildError as error:
        sys.exit(f"Abbruch: {error}")
