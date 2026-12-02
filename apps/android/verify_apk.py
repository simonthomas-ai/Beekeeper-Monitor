#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Beekeeper3000-Mitwirkende
"""Strukturelle Prüfung der gebauten Android-APK (ohne sie auf einem Gerät auszuführen).

Prüft: Signatur (v1+v2), Zertifikat ohne persönliche Angaben, Berechtigungen (genau die erwarteten), Manifest-Sicherheitsfelder
(nicht debuggable, keine Datensicherung, nur die Start-Aktivität exportiert, Foto-Anbieter nicht exportiert, kein Klartext-Verkehr),
Mindest-/Ziel-Android-Version, Nutzlast (jede Datei Byte für Byte wie in payload-manifest.json), Brücke identisch mit dem Quelltext,
Dex-Datei vorhanden und mit den erwarteten Klassen, keine Schlüssel-/Passwortdateien, keine Rechner-Pfade.

WICHTIG: Das ist keine Funktionsprüfung – die Android-Klassen wurden auf keinem Gerät und keinem Emulator ausgeführt.
Aufruf: python3 apps/android/verify_apk.py <APK> [Nutzlast-Ordner]
"""
import hashlib
import json
import re
import subprocess
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXPECTED_PERMISSIONS = {
    "android.permission.INTERNET", "android.permission.CAMERA", "android.permission.RECORD_AUDIO",
    "android.permission.MODIFY_AUDIO_SETTINGS", "android.permission.ACCESS_FINE_LOCATION", "android.permission.ACCESS_COARSE_LOCATION",
}
EXPECTED_CLASSES = ["MainActivity", "AssetServer", "ExportBuffer", "Notifier", "PhotoProvider", "PhotoPaths", "BuildInfo"]
failures = []
passed = 0


def check(condition, message):
    global passed
    if condition:
        passed += 1
    else:
        failures.append(message)
        print(f"  ✘ {message}")


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, check=False, env={"JAVA_TOOL_OPTIONS": "", "PATH": "/usr/bin:/bin:/usr/local/bin"})


def main():
    apk = Path(sys.argv[1])
    payload = Path(sys.argv[2] if len(sys.argv) > 2 else HERE.parent / "desktop" / "payload")
    manifest = json.loads((payload / "payload-manifest.json").read_text(encoding="utf-8"))

    verify = run(["apksigner", "verify", "--verbose", "--print-certs", "--min-sdk-version", "21", str(apk)]).stdout
    check("Verifies" in verify, "apksigner verify schlägt fehl")
    check("v1 scheme (JAR signing): true" in verify, "v1-Signatur (Android 5–6) fehlt")
    check("v2 scheme (APK Signature Scheme v2): true" in verify, "v2-Signatur (ab Android 7) fehlt")
    dn = re.search(r"certificate DN: (.+)", verify)
    check(bool(dn) and "Beekeeper3000-Mitwirkende" in dn.group(1) and "@" not in dn.group(1), f"Zertifikat enthält persönliche Angaben? {dn.group(1) if dn else '?'}")

    badging = run(["aapt", "dump", "badging", str(apk)]).stdout
    check("package: name='app.beekeeper3000.monitor'" in badging, "Paketname")
    check("sdkVersion:'21'" in badging and "targetSdkVersion:'28'" in badging, "minSdk 21 / targetSdk 28")
    permissions = set(re.findall(r"uses-permission: name='([^']+)'", badging))
    check(permissions == EXPECTED_PERMISSIONS, f"Berechtigungen weichen ab: zusätzlich {sorted(permissions - EXPECTED_PERMISSIONS)}, fehlend {sorted(EXPECTED_PERMISSIONS - permissions)}")
    check("launchable-activity: name='app.beekeeper3000.monitor.MainActivity'" in badging, "Start-Aktivität")

    tree = run(["aapt", "dump", "xmltree", str(apk), "AndroidManifest.xml"]).stdout
    check("android:debuggable" not in tree, "App ist als debuggable markiert")
    check(re.search(r"android:allowBackup\(0x[0-9a-f]+\)=\(type 0x12\)0x0", tree) is not None, "allowBackup ist nicht ausgeschaltet")
    check(re.search(r"android:usesCleartextTraffic\(0x[0-9a-f]+\)=\(type 0x12\)0x0", tree) is not None, "Klartext-Verkehr nicht ausgeschaltet")
    activities = re.findall(r"E: (activity|provider|service|receiver)[^\n]*\n(?:(?!\n\s*E: (?:activity|provider|service|receiver)).)*", tree, re.S)
    check(len(re.findall(r"E: activity ", tree)) == 1, "genau eine Aktivität erwartet")
    check(not re.search(r"E: (service|receiver) ", tree), "keine Dienste/Empfänger erwartet")
    provider = tree[tree.index("E: provider"):] if "E: provider" in tree else ""
    check(bool(provider) and re.search(r"android:exported\(0x[0-9a-f]+\)=\(type 0x12\)0x0", provider.split("E: ")[1] if "E: " in provider else provider) is not None
          or "android:exported(0x01010010)=(type 0x12)0x0" in provider, "Foto-Anbieter ist exportiert")
    check(len(re.findall(r"E: intent-filter", tree)) == 1, "genau ein Intent-Filter (Start) erwartet")
    del activities

    with zipfile.ZipFile(apk) as zf:
        check(zf.testzip() is None, "APK beschädigt")
        names = zf.namelist()
        bad = [n for n in names if re.search(r"(keystore|passwort|password|\.jks$|\.p12$|\.pfx$|\.env$|id_rsa|\.pem$)", n, re.I)]
        check(not bad, f"verdächtige Dateien in der APK: {bad}")
        assets = {n[len("assets/payload/"):]: n for n in names if n.startswith("assets/payload/") and not n.endswith("/")}
        expected = {entry["path"] for entry in manifest["files"]} | {"payload-manifest.json"}
        check(set(assets) == expected, f"Nutzlastdateien weichen ab: zusätzlich {sorted(set(assets) - expected)[:3]}, fehlend {sorted(expected - set(assets))[:3]}")
        wrong = [e["path"] for e in manifest["files"] if e["path"] in assets and hashlib.sha256(zf.read(assets[e["path"]])).hexdigest() != e["sha256"]]
        check(not wrong, f"Nutzlast-Dateien weichen vom Manifest ab: {wrong[:3]}")
        bridge = zf.read("assets/bridge/android-bridge.js")
        check(bridge == (HERE / "bridge" / "android-bridge.js").read_bytes(), "Brücke weicht vom Quelltext ab")
        dex = zf.read("classes.dex")
        check(dex[:4] == b"dex\n", "classes.dex ungültig")
        for cls in EXPECTED_CLASSES:
            check(f"Lapp/beekeeper3000/monitor/{cls};".encode() in dex, f"Klasse {cls} fehlt in classes.dex")
        everything = dex + b"".join(zf.read(n) for n in names if n.startswith("res/") or n == "AndroidManifest.xml")
        for forbidden in (b"/home/", b"/tmp/", b"/root/", b"claude"):
            check(forbidden not in everything, f"Rechner-Spur in Code/Ressourcen: {forbidden.decode()}")
        for icon in ("ic_launcher", "ic_stat"):
            for density in ("mdpi", "hdpi", "xhdpi", "xxhdpi", "xxxhdpi"):
                check(f"res/drawable-{density}-v4/{icon}.png" in names, f"Symbol {icon} {density} fehlt")
        check(zf.getinfo("classes.dex").compress_type in (0, 8), "classes.dex")
    print(f"\n{passed} Prüfungen bestanden, {len(failures)} fehlgeschlagen.")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
