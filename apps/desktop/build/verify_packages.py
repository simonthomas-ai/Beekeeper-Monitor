#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Beekeeper3000-Mitwirkende
"""Strukturelle Prüfung der gebauten Desktop-Pakete (ohne sie auszuführen).

Prüft je Paket: Archiv ist heil, Programmdatei hat die richtige Prozessor-Architektur (ELF/PE/Mach-O-Kopf), die App-Nutzlast
im mitgelieferten app.asar stimmt Datei für Datei mit payload-manifest.json überein (SHA-256), build-info.json nennt den
richtigen Modus, die Laufzeit-Platzhalter von Electron (default_app.asar) sind entfernt, plattformspezifisch außerdem
Info.plist/ad-hoc-Signatur (macOS), Installer-Inhalt (NSIS), Paketfelder und setuid-Skript (.deb).

WICHTIG: Das ist keine Funktionsprüfung. Nur Linux x64 wird in diesem Projekt wirklich gestartet (apps/desktop/test/e2e.cjs).
Aufruf: python3 apps/desktop/build/verify_packages.py apps/dist
"""
import hashlib
import io
import json
import os
import plistlib
import re
import shutil
import struct
import subprocess
import sys
import tarfile
import tempfile
import zipfile
from pathlib import Path

DESKTOP = Path(__file__).resolve().parent.parent
ASAR = DESKTOP / "node_modules" / ".bin" / "asar"
PE_MACHINE = {"x64": 0x8664, "arm64": 0xAA64}
ELF_MACHINE = {"x64": 0x3E, "arm64": 0xB7}
MACHO_CPU = {"x64": 0x01000007, "arm64": 0x0100000C}
failures = []
passed = 0


def check(condition, message):
    global passed
    if condition:
        passed += 1
    else:
        failures.append(message)
        print(f"    ✘ {message}")


def pe_machine(data):
    if data[:2] != b"MZ" or len(data) < 0x40:
        return None
    offset = struct.unpack_from("<I", data, 0x3C)[0]
    if data[offset:offset + 4] != b"PE\0\0":
        return None
    return struct.unpack_from("<H", data, offset + 4)[0]


def elf_machine(data):
    return struct.unpack_from("<H", data, 18)[0] if data[:4] == b"\x7fELF" else None


def macho_cpu(data):
    if data[:4] != bytes.fromhex("cffaedfe"):
        return None
    return struct.unpack_from("<I", data, 4)[0]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def verify_asar(asar_bytes, label, expected_mode):
    """Entpackt app.asar und vergleicht die Nutzlast mit payload-manifest.json."""
    with tempfile.TemporaryDirectory(prefix="bm-verify-") as tmp:
        asar_file = Path(tmp) / "app.asar"
        asar_file.write_bytes(asar_bytes)
        out = Path(tmp) / "x"
        subprocess.run([str(ASAR), "extract", str(asar_file), str(out)], check=True, env={**os.environ, "NODE_OPTIONS": ""}, capture_output=True)
        manifest = json.loads((out / "payload" / "payload-manifest.json").read_text(encoding="utf-8"))
        check(len(manifest["files"]) >= 20, f"{label}: Nutzlast enthält {len(manifest['files'])} Dateien (erwartet ≥ 20)")
        bad = []
        for entry in manifest["files"]:
            file = out / "payload" / entry["path"]
            if not file.is_file() or sha(file.read_bytes()) != entry["sha256"] or file.stat().st_size != entry["size"]:
                bad.append(entry["path"])
        check(not bad, f"{label}: Nutzlast-Dateien weichen vom Manifest ab: {bad[:3]}")
        extra = [p.relative_to(out / "payload").as_posix() for p in (out / "payload").rglob("*")
                 if p.is_file() and p.relative_to(out / "payload").as_posix() not in {e["path"] for e in manifest["files"]}
                 and p.name != "payload-manifest.json"]
        check(not extra, f"{label}: Nutzlast enthält Dateien außerhalb des Manifests: {extra[:3]}")
        info = json.loads((out / "build-info.json").read_text(encoding="utf-8"))
        check(info["mode"] == expected_mode == manifest["mode"], f"{label}: Modus build-info={info['mode']} manifest={manifest['mode']}")
        pkg = json.loads((out / "package.json").read_text(encoding="utf-8"))
        check(pkg.get("main") == "main.js" and pkg.get("productName") == "Beekeeper Monitor", f"{label}: package.json")
        for must in ("main.js", "lib/security.js", "icon.png"):
            check((out / must).is_file(), f"{label}: {must} fehlt im app.asar")
        for forbidden in ("node_modules", "test", "android-signing", "passwort.txt"):
            check(not (out / forbidden).exists(), f"{label}: {forbidden} darf nicht im Paket sein")
        return manifest


def scan_for_secrets(names, label):
    bad = [n for n in names if re.search(r"(keystore|passwort|\.jks$|\.p12$|\.pfx$|\.env$|id_rsa|\.pem$)", n, re.I)]
    check(not bad, f"{label}: verdächtige Dateien im Paket: {bad[:3]}")


def verify_windows_zip(path, arch, mode):
    with zipfile.ZipFile(path) as zf:
        check(zf.testzip() is None, f"{path.name}: ZIP beschädigt")
        names = zf.namelist()
        scan_for_secrets(names, path.name)
        root = "Beekeeper Monitor/"
        exe = root + "Beekeeper Monitor.exe"
        check(exe in names, f"{path.name}: {exe} fehlt")
        check(root + "resources/app.asar" in names, f"{path.name}: app.asar fehlt")
        check(root + "resources/default_app.asar" not in names, f"{path.name}: default_app.asar noch vorhanden")
        check(root + "electron.exe" not in names, f"{path.name}: electron.exe nicht umbenannt")
        for needed in ("ffmpeg.dll", "vulkan-1.dll", "resources.pak", "icudtl.dat", "v8_context_snapshot.bin"):
            check(root + needed in names, f"{path.name}: {needed} fehlt")
        data = zf.read(exe)
        check(pe_machine(data[:4096]) == PE_MACHINE[arch], f"{path.name}: PE-Architektur {pe_machine(data[:4096])} ≠ {arch}")
        verify_asar(zf.read(root + "resources/app.asar"), path.name, mode)


def verify_windows_setup(path, arch, mode):
    head = path.read_bytes()[:4096]
    check(head[:2] == b"MZ", f"{path.name}: kein PE-Installer")
    with tempfile.TemporaryDirectory(prefix="bm-nsis-") as tmp:
        listing = subprocess.run(["7z", "l", "-slt", str(path)], capture_output=True, text=True, check=True).stdout
        names = re.findall(r"^Path = (.+)$", listing, re.M)
        check(any(n.endswith("Beekeeper Monitor.exe") for n in names), f"{path.name}: Programmdatei fehlt im Installer")
        check(any(n.replace("\\", "/").endswith("resources/app.asar") for n in names), f"{path.name}: app.asar fehlt im Installer")
        check(any(n.endswith("icon.ico") for n in names), f"{path.name}: icon.ico fehlt im Installer")
        scan_for_secrets(names, path.name)
        subprocess.run(["7z", "e", "-y", f"-o{tmp}", str(path), "Beekeeper Monitor.exe", "resources/app.asar"], capture_output=True, check=False)
        exe = Path(tmp) / "Beekeeper Monitor.exe"
        check(exe.is_file() and pe_machine(exe.read_bytes()[:4096]) == PE_MACHINE[arch], f"{path.name}: enthaltene Programmdatei hat falsche Architektur")
        asar = Path(tmp) / "app.asar"
        check(asar.is_file(), f"{path.name}: app.asar nicht extrahierbar")
        if asar.is_file():
            verify_asar(asar.read_bytes(), path.name, mode)


def verify_mac(path, arch, mode, rcodesign):
    with zipfile.ZipFile(path) as zf:
        check(zf.testzip() is None, f"{path.name}: ZIP beschädigt")
        names = zf.namelist()
        scan_for_secrets(names, path.name)
        app = "Beekeeper Monitor.app/Contents/"
        check(app + "MacOS/Beekeeper Monitor" in names, f"{path.name}: Programmdatei fehlt")
        check(app + "Resources/app.asar" in names, f"{path.name}: app.asar fehlt")
        check(app + "Resources/default_app.asar" not in names, f"{path.name}: default_app.asar noch vorhanden")
        check(app + "Resources/icon.icns" in names, f"{path.name}: icon.icns fehlt")
        check(app + "Resources/electron.icns" not in names, f"{path.name}: altes Electron-Symbol noch vorhanden")
        links = [i for i in zf.infolist() if ((i.external_attr >> 16) & 0o170000) == 0o120000]
        check(len(links) >= 5, f"{path.name}: Framework-Symlinks nicht erhalten ({len(links)})")
        exe_info = zf.getinfo(app + "MacOS/Beekeeper Monitor")
        check(((exe_info.external_attr >> 16) & 0o111) != 0, f"{path.name}: Programmdatei nicht ausführbar markiert")
        exe = zf.read(app + "MacOS/Beekeeper Monitor")
        check(macho_cpu(exe[:16]) == MACHO_CPU[arch], f"{path.name}: Mach-O-CPU {macho_cpu(exe[:16])} ≠ {arch}")
        plist = plistlib.loads(zf.read(app + "Info.plist"))
        for key, value in {"CFBundleIdentifier": "app.beekeeper3000.monitor", "CFBundleExecutable": "Beekeeper Monitor",
                           "CFBundleIconFile": "icon.icns"}.items():
            check(plist.get(key) == value, f"{path.name}: Info.plist {key} = {plist.get(key)!r}")
        for key in ("NSCameraUsageDescription", "NSMicrophoneUsageDescription", "NSLocationWhenInUseUsageDescription"):
            check(bool(plist.get(key)), f"{path.name}: Info.plist {key} fehlt (macOS würde den Zugriff ohne Begründung verweigern)")
        asar_bytes = zf.read(app + "Resources/app.asar")
        verify_asar(asar_bytes, path.name, mode)
        seal = plistlib.loads(zf.read(app + "_CodeSignature/CodeResources"))
        files = {**seal.get("files", {}), **seal.get("files2", {})}
        entry = files.get("Resources/app.asar")
        recorded = entry.get("hash2") if isinstance(entry, dict) else entry
        recorded = recorded.hex() if isinstance(recorded, bytes) else recorded
        check(recorded == sha(asar_bytes) or (isinstance(entry, dict) and entry.get("hash") and entry["hash"] == hashlib.sha1(asar_bytes).digest()),
              f"{path.name}: Siegel (CodeResources) passt nicht zu app.asar")
        icon = files.get("Resources/icon.icns")
        icon_hash = icon.get("hash2") if isinstance(icon, dict) else None
        check(icon_hash is not None and icon_hash.hex() == sha(zf.read(app + "Resources/icon.icns")), f"{path.name}: Siegel passt nicht zu icon.icns")
        if rcodesign:
            with tempfile.TemporaryDirectory(prefix="bm-mac-") as tmp:
                target = Path(tmp) / "exe"
                target.write_bytes(exe)
                out = subprocess.run([rcodesign, "print-signature-info", str(target)], capture_output=True, text=True).stdout
                check("ADHOC" in out and "app.beekeeper3000.monitor" in out, f"{path.name}: Hauptprogramm ist nicht ad-hoc signiert")
        helpers = [n for n in names if n.endswith(".app/Contents/Info.plist") and "Helper" in n]
        check(len(helpers) == 4, f"{path.name}: {len(helpers)} Hilfsprogramme (erwartet 4)")


def verify_linux_tar(path, arch, mode):
    with tarfile.open(path, "r:gz") as tf:
        members = tf.getmembers()
        names = [m.name for m in members]
        scan_for_secrets(names, path.name)
        prefix = names[0].split("/")[0]
        for needed in ("app/beekeeper-monitor", "app/resources/app.asar", "app/chrome-sandbox", "install.sh", "README-LINUX.txt",
                       "beekeeper-monitor.desktop", "icons/icon-256.png"):
            check(f"{prefix}/{needed}" in names, f"{path.name}: {needed} fehlt")
        check(f"{prefix}/app/resources/default_app.asar" not in names, f"{path.name}: default_app.asar noch vorhanden")
        check(all(m.uid == 0 and m.gid == 0 for m in members), f"{path.name}: Dateien haben nicht-neutrale Besitzer")
        exe = tf.extractfile(f"{prefix}/app/beekeeper-monitor").read(64)
        check(elf_machine(exe) == ELF_MACHINE[arch], f"{path.name}: ELF-Architektur {elf_machine(exe)} ≠ {arch}")
        sh = tf.extractfile(f"{prefix}/install.sh").read().decode()
        check(sh.startswith("#!/bin/sh") and "set -eu" in sh, f"{path.name}: install.sh")
        verify_asar(tf.extractfile(f"{prefix}/app/resources/app.asar").read(), path.name, mode)


def verify_deb(path, arch, mode):
    control = subprocess.run(["dpkg-deb", "-f", str(path)], capture_output=True, text=True, check=True).stdout
    deb_arch = {"x64": "amd64", "arm64": "arm64"}[arch]
    check(f"Architecture: {deb_arch}" in control, f"{path.name}: Architecture ≠ {deb_arch}")
    check("Package: beekeeper-monitor" in control and "Depends:" in control, f"{path.name}: Paketfelder")
    check("noreply@beekeeper3000.invalid" in control, f"{path.name}: neutrale Betreuerangabe")
    scripts = subprocess.run(["dpkg-deb", "-I", str(path), "postinst"], capture_output=True, text=True, check=True).stdout
    check("chmod 4755 /opt/beekeeper-monitor/chrome-sandbox" in scripts, f"{path.name}: postinst setzt chrome-sandbox nicht auf 4755")
    proc = subprocess.Popen(["dpkg-deb", "--fsys-tarfile", str(path)], stdout=subprocess.PIPE)
    seen = {}
    names = []
    with tarfile.open(fileobj=proc.stdout, mode="r|") as tf:
        for member in tf:
            names.append(member.name)
            if member.name in ("./opt/beekeeper-monitor/beekeeper-monitor", "./opt/beekeeper-monitor/resources/app.asar"):
                seen[member.name] = tf.extractfile(member).read()
            check(member.uid == 0 and member.gid == 0, f"{path.name}: {member.name} gehört nicht root") if member.name.endswith("beekeeper-monitor") else None
    proc.wait()
    scan_for_secrets(names, path.name)
    for needed in ("./usr/bin/beekeeper-monitor", "./usr/share/applications/beekeeper-monitor.desktop",
                   "./usr/share/icons/hicolor/256x256/apps/beekeeper-monitor.png", "./usr/share/doc/beekeeper-monitor/copyright"):
        check(needed in names, f"{path.name}: {needed} fehlt")
    check("./opt/beekeeper-monitor/resources/default_app.asar" not in names, f"{path.name}: default_app.asar noch vorhanden")
    exe = seen.get("./opt/beekeeper-monitor/beekeeper-monitor", b"")
    check(elf_machine(exe[:64]) == ELF_MACHINE[arch], f"{path.name}: ELF-Architektur ≠ {arch}")
    verify_asar(seen["./opt/beekeeper-monitor/resources/app.asar"], path.name, mode)


def main():
    dist = Path(sys.argv[1] if len(sys.argv) > 1 else DESKTOP.parent / "dist")
    rcodesign = os.environ.get("RCODESIGN") or shutil.which("rcodesign")
    payload_manifest = json.loads((DESKTOP / "payload" / "payload-manifest.json").read_text(encoding="utf-8"))
    mode = payload_manifest["mode"]
    packages = sorted(p for p in dist.iterdir() if p.is_file())
    expected = {f"{o}-{a}" for o in ("windows", "macos", "linux") for a in ("x64", "arm64")}
    found = set()
    for path in packages:
        match = re.search(r"-(windows|macos|linux)-(x64|arm64)", path.name)
        if not match:
            continue
        osname, arch = match.groups()
        found.add(f"{osname}-{arch}")
        before = len(failures)
        print(f"  {path.name}")
        if osname == "windows" and path.name.endswith("-portabel.zip"):
            verify_windows_zip(path, arch, mode)
        elif osname == "windows" and path.name.endswith("-Setup.exe"):
            verify_windows_setup(path, arch, mode)
        elif osname == "macos":
            verify_mac(path, arch, mode, rcodesign)
        elif path.name.endswith(".deb"):
            verify_deb(path, arch, mode)
        elif path.name.endswith(".tar.gz"):
            verify_linux_tar(path, arch, mode)
        else:
            check(False, f"{path.name}: unbekannte Paketart")
        print("    " + ("✔ in Ordnung" if len(failures) == before else "✘ Fehler"))
    check(found == expected, f"Es fehlen Pakete für: {sorted(expected - found)}")
    for path in packages:
        if mode != "release":
            check(path.name.startswith("Beekeeper-Monitor-ENTWURF-") or not path.name.startswith("Beekeeper-Monitor-"),
                  f"{path.name}: Entwurf-Stand muss im Dateinamen als ENTWURF stehen")
    print(f"\n{passed} Prüfungen bestanden, {len(failures)} fehlgeschlagen.")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
