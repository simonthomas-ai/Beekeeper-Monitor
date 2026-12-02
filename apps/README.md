<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<!-- SPDX-FileCopyrightText: 2026 Beekeeper3000-Mitwirkende -->
# Beekeeper Monitor als App – iPhone, Android, Windows, macOS, Linux

Alle Apps zeigen **dieselbe geprüfte PWA** (Beobachtungsbuch mit Foto und Standort, Sicherung/Wiederherstellung, Kamera- und
Mikrofon-Test, Warnungen, Wissens- und Varroa-Seiten, Datenschutz/Impressum). Es gibt keine zweite Programmlogik: Die Apps
verpacken genau die Dateien, die auch GitHub Pages veröffentlichen würde (Liste in `.github/workflows/pages.yml`, abgeprüft durch
`apps/tools/stage_web.py`). Alle Daten bleiben auf dem Gerät; keine App lädt etwas aus dem Netz.

> **Stand: ENTWURF.** Solange Impressum/Datenschutzerklärung Platzhalter enthalten, tragen alle Pakete „ENTWURF“ im Namen, im Fenstertitel
> bzw. in einem roten Banner und sind **nicht zur Weitergabe** bestimmt (siehe `docs/DEPLOYMENT.md`). Die **KI-Erkennung ist nicht freigegeben**;
> Warnungen sind unbestätigte Verdachtsfälle. Ein Paket im Modus „release“ entsteht nur, wenn `stage_web.py --release` die Rechtstexte als vollständig akzeptiert.

## Plattformen und ehrlicher Teststatus

| System | Form | Wie geprüft |
|---|---|---|
| **iPhone / iPad** | installierbare Web-App (PWA) aus Safari | **Nicht geprüft.** Ein natives iOS-Programm kann ohne Mac/Xcode und Apple-Entwicklerkonto nicht gebaut werden; die WebKit-Engine ließ sich in der Testumgebung nicht installieren. Die PWA ist dafür vorbereitet (Touch-Symbol, Startbildschirm-Angaben); die Repo-Workflows `webkit.yml`/`playwright.iphone.config.cjs` testen sie in WebKit. Echter Geräte-Test steht aus (siehe `docs/IPHONE-HTTPS-KAMERATEST.md`). |
| **Android** 5.0+ | APK (Hülle um einen WebView) | Java-Kern 153 Prüfungen ✔, Brücke PWA↔Android 15 Browser-Tests ✔ (echtes Chromium + echter Auslieferungscode), APK 43 strukturelle Prüfungen ✔. **Nie auf einem Gerät oder Emulator gestartet** – die Klassen `MainActivity`, `Notifier`, `PhotoProvider` sind nur übersetzt, nicht ausgeführt. |
| **Windows** 10/11 (x64, arm64) | Installer `-Setup.exe` (pro Benutzer, ohne Administrator) und portables ZIP | Struktur geprüft (Prozessor-Architektur im Dateikopf, Nutzlast Byte für Byte, Installerinhalt). **Nicht auf Windows gestartet.** Dieselbe Electron-App läuft unter Linux 25/25 Ende-zu-Ende-Tests. |
| **macOS** 13+ (Intel x64, Apple Silicon arm64) | `.app` im ZIP, ad-hoc signiert | Struktur und Signatur geprüft. **Nicht auf einem Mac gestartet.** Nicht notarisiert (siehe „Erster Start“). |
| **Linux** x64 | `.deb` (Debian/Ubuntu/Mint) und `.tar.gz` mit `install.sh` | **Wirklich ausgeführt:** `.deb` installiert, 25/25 Ende-zu-Ende-Tests gegen das installierte Programm, auch als normaler Benutzer mit aktiver Chromium-Abschottung. |
| **Linux** arm64 | `.deb` und `.tar.gz` | Struktur geprüft (ELF-Architektur), nicht ausgeführt. |
| ChromeOS, andere | PWA im aktuellen Chrome/Edge/Firefox/Safari installieren; unter ChromeOS alternativ die Android-APK | nicht geprüft |

Die Zahlen stammen aus: `apps/desktop/test/e2e.cjs` (Desktop), `apps/android/test/run.sh` (Android-Kern + Brücke),
`apps/desktop/build/verify_packages.py` und `apps/android/verify_apk.py` (Struktur), `apps/tests/test_stage_web.py` (Nutzlast-Werkzeug).
Die Tests wurden mit absichtlich eingebauten Fehlern gegengeprüft (Sicherheitsregeln aufgeweicht → Tests schlagen fehl).

## Installation

### iPhone / iPad
1. In **Safari** die HTTPS-Adresse der Web-App öffnen (nicht in einem anderen Browser-Fenster ohne Safari-Engine-Funktionen).
2. **Teilen** → **Zum Home-Bildschirm** → **Hinzufügen**. Die App startet danach im Vollbild und arbeitet offline.
3. Systembenachrichtigungen gibt es auf dem iPhone nur für die **installierte** Web-App (iOS ab 16.4) und nur, solange die App geöffnet ist;
   es gibt keine Hintergrund-Prüfung. Für Fotos in den iPhone-Einstellungen **Kamera → Formate → Maximale Kompatibilität** wählen; HEIC-Bilder werden nicht unterstützt (Details: `docs/IPHONE-HTTPS-KAMERATEST.md`).
4. Regelmäßig **Als JSON exportieren** (Sicherung) und die Datei in „Dateien“ ablegen – die Daten liegen nur im Browser-Speicher des Geräts.

> Die öffentliche Adresse https://simonthomas-ai.github.io/Beekeeper-Monitor/ zeigt zurzeit einen älteren Stand (Snapshot vom 21.11.).
> Laut `docs/DEPLOYMENT.md` bleibt GitHub Pages bis zur Fertigstellung der Rechtstexte unveröffentlicht; erst danach lohnt die Installation von dort.

### Android (APK)
1. `Beekeeper-Monitor-…-android.apk` auf das Gerät laden, in den Einstellungen „Unbekannte Apps installieren“ für den Dateimanager/Browser erlauben, APK öffnen.
2. Voraussetzung: Android 5.0 oder neuer mit aktuellem **Android System WebView** (Chromium ≥ 80, über Google Play oder die Systemeinstellungen aktualisierbar).
3. Beim ersten Foto/Kamera-/Mikrofon-Test/Standort fragt Android nach den Berechtigungen. Exporte öffnen den Android-Speichern-Dialog; Benachrichtigungen kommen vom System.
4. **Updates nur mit demselben Signaturschlüssel.** Wird später mit einem anderen Schlüssel signiert, verlangt Android das Deinstallieren – dabei gehen die lokalen Beobachtungen verloren (vorher exportieren!).

### Windows
`-Setup.exe` ausführen (installiert nach `%LOCALAPPDATA%\Programs\Beekeeper Monitor`, Startmenü- und Desktop-Verknüpfung, Deinstallation über „Apps & Features“). Oder das portable ZIP entpacken und `Beekeeper Monitor.exe` starten.
Das Installer-/Programm-Symbol in der Datei selbst bleibt das von Electron (kein Windows-Werkzeug zum Ändern verfügbar); Fenster, Verknüpfungen und Taskleiste zeigen das Bienensymbol.
Windows SmartScreen kann vor einer „unbekannten App“ warnen (nicht code-signiert).

### macOS
ZIP entpacken, `Beekeeper Monitor.app` nach „Programme“ ziehen. Die App ist **nur ad-hoc signiert, nicht notarisiert**: Beim ersten Start Rechtsklick → **Öffnen** (macOS 15+: Systemeinstellungen → Datenschutz & Sicherheit → „Trotzdem öffnen“) oder im Terminal `xattr -dr com.apple.quarantine "/Applications/Beekeeper Monitor.app"`.
Kamera/Mikrofon/Standort fragt macOS beim ersten Zugriff.

### Linux
* **Debian/Ubuntu/Mint:** `sudo apt install ./Beekeeper-Monitor-…-linux-x64.deb` (setzt die Abschottungs-Hilfsdatei selbst).
* **Andere Distributionen:** `.tar.gz` entpacken, `sh install.sh` (nur für dich) oder `sudo sh install.sh --system`; Entfernen mit `sh install.sh --uninstall`. Auf Systemen mit eingeschränkten Benutzer-Namensräumen (z. B. Ubuntu ab 24.04) einmalig `sudo chown root:root …/chrome-sandbox && sudo chmod 4755 …/chrome-sandbox` – die Abschottung wird nie stillschweigend abgeschaltet.
* Standort: Chromium nutzt unter Linux einen Ortungsdienst des Systems; ohne ihn meldet die App „Standort nicht verfügbar“ und speichert die Beobachtung dann bewusst **nicht** halb (in der Testumgebung getestet).

## Funktionsumfang je System

| Funktion | iPhone (PWA) | Android | Windows/macOS/Linux |
|---|---|---|---|
| Beobachtungen, Fotos, Export/Import (JSON, CSV, ZIP) | ✔ (Export über Safari-Teilen) | ✔ über Android-Speichern-Dialog | ✔ über Speichern-Dialog |
| Foto aufnehmen oder auswählen | ✔ | ✔ (Kamera-App oder Dateiauswahl) | ✔ (Dateiauswahl) |
| Standort (optional) | ✔ | ✔ | je nach Ortungsdienst des Systems |
| Kamera-Vorschau, Einzelbild, Mikrofon-Pegel | ✔ (HTTPS nötig) | ✔ | ✔ |
| Warnungen im Fenster + Ton | ✔ | ✔ | ✔ |
| System-Benachrichtigungen | nur installierte Web-App | ✔ | ✔ |
| Lokale Station (`127.0.0.1:8765`) | ✘ (nur am Stations-Rechner) | ✘ | ✔ Menü „Station“ |
| Offline | ✔ | ✔ (alles im Paket) | ✔ (alles im Paket) |

Die Stationsansicht ist in der PWA absichtlich nur über die lokale Adresse des Empfängers vorgesehen; ein Telefon erreicht `127.0.0.1` eines anderen Rechners nicht.

## Sicherheit und Datenschutz der Apps

* **Desktop:** eigene Adresse `beekeeper://app/`, strenge Inhaltsrichtlinie (nur eigene Skripte, keine fremden Verbindungen, kein `eval`), kein Node im Seiteninhalt, Chromium-Abschottung an, Berechtigungen nur für die App selbst (Kamera, Mikrofon, Standort, Mitteilungen), https-Links öffnen im Systembrowser, alles andere wird blockiert.
* **Android:** die Seite kommt von einer reinen App-Adresse (`https://app.beekeeper.invalid/`), jede andere Adresse wird mit 403 abgewiesen, dieselbe Inhaltsrichtlinie, keine Datensicherung durch Android (`allowBackup=false`), Brücke nur für die eigene Seite. Die Berechtigung `INTERNET` verlangt Android für jeden WebView; die App nutzt sie nicht für Inhalte.
* Fotos, Standort und Notizen verlassen das Gerät nur, wenn du sie ausdrücklich exportierst.

## Aus dem Quelltext bauen

```bash
python3 -I apps/tools/stage_web.py --src . --out apps/desktop/payload          # Nutzlast prüfen und bereitstellen (Entwurf)
python3 -I apps/tools/stage_web.py --src . --out apps/desktop/payload --release # nur wenn Rechtstexte vollständig sind
(cd apps/desktop && npm install && node test/security.test.js && xvfb-run -a node test/e2e.cjs)
python3 -I apps/desktop/build/assemble.py --payload apps/desktop/payload --out apps/dist   # alle 6 Desktop-Ziele
python3 -I apps/desktop/build/verify_packages.py apps/dist
(cd apps/android && ./build.sh --payload ../desktop/payload --out ../dist && ./test/run.sh)
python3 -I apps/android/verify_apk.py apps/dist/Beekeeper-Monitor-*-android.apk
```
Werkzeuge: Python 3, Node ≥ 20, `makensis`, `dpkg-deb`, `rcodesign` (macOS-Signatur), JDK, `aapt`, `apksigner`, `zipalign`, `dalvik-exchange`, `android-sdk-platform-23`. Die Electron-Pakete werden von GitHub geladen und gegen die mitgelieferte `checksums.json` geprüft.

## Bekannte Grenzen
* Die Ende-zu-Ende-Tests starten das Programm mehrfach hintereinander; in einem von drei Volldurchläufen gegen das installierte Paket ist einmal der Start eines Testfensters in ein Zeitlimit gelaufen (24/25). Derselbe Test bestand danach 4-mal einzeln und der Volllauf 25/25. Ursache nicht abschließend geklärt (vermutlich Start-/Anbindungs-Wettlauf des Testwerkzeugs, nicht Anwendungslogik).
* Kein App-Store-Eintrag (Apple App Store, Google Play, Microsoft Store): dafür sind Entwicklerkonten und Signaturen nötig, die hier nicht vorhanden sind.
* Windows: kein Authenticode-Zertifikat, Programmsymbol in der `.exe` bleibt das von Electron. macOS: nicht notarisiert. Linux/Windows/macOS/Android: Updates sind manuell (neue Version installieren).
* Android: Brücken-Code für Benachrichtigungskanäle, Foto-Anbieter und Berechtigungsdialoge ist ohne Gerät nicht prüfbar; auf Android 13+ erscheint die Benachrichtigungs-Abfrage des Systems erst beim Anlegen des Kanals. Stürzt der WebView-Prozess ab, startet man die App neu.
* iPhone: keine Hintergrund-Benachrichtigungen, kein Programm im App Store, Speicher kann vom System geräumt werden – regelmäßig sichern.
