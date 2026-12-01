# VespaGuard – Live-Status 01.12.2026, 04:40 MEZ

Der vorherige, längere Status-Snapshot wurde unverändert als [historisches Archiv](docs/STATUS-ARCHIVE-2026-11-30.md) erhalten. Seine Angaben sind überholt; maßgeblich ist nur dieser Bericht.

Dieser Status ersetzt den veralteten Snapshot vom 30.11.2026 14:41 CET. Er trennt belegte GitHub-/CI-Ergebnisse von nicht geprüfter Hardware, KI-Freigabe und administrativen Einstellungen.

## 1. Hauptzweige und Repository-Metadaten

| Repository | Main-Commit | Sichtbarkeit | Pages-Metadatum | GitHub-Lizenzmetadatum |
|---|---|---|---|---|
| Beekeeper-Monitor | `f03cfd97a0d09ecf43c999603dec7e6593d16409` | public | `has_pages=true` | null |
| BeeKeeper3000 | `d2ce1e6c7104cf4b2cca42a898d24ad4602f7fc2` | public | `has_pages=false` | null |

Beide Main-Branches melden `protected=false`; beide Ruleset-Abfragen lieferten eine leere Liste. Die Repository-Metadaten bestätigen Admin-/Push-Rechte der verbundenen Identität. Die verfügbaren GitHub-Aktionen in diesem Prüfpfad bieten jedoch nur lesenden Zugriff auf Branch-Protection/Rulesets; keine Schutzregel wurde geändert.

Die Datei `STATUS.md` war vor diesem Update veraltet: Sie nannte für Monitor-Main den Commit `2f5ce7b5` statt des aktuell abgefragten `f03cfd97` und ältere PR-Heads. Main wurde in diesem Prüflauf nicht verändert.

## 2. CI – Main und aktuelle Sicherheits-PRs

### Beekeeper-Monitor Main

- [Gesamttest #46455414212](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46455414212): 3/3 Jobs erfolgreich (Gesamttest, Bridge-Integration, Field-Dataset-Export).
- Im Bridge-Log: 37 Bridge-Tests bestanden; der repo-übergreifende Vertrag trennt Kamera-, manuelle und lokale Medienkandidaten. Der Test verwendet synthetische Ereignisse, keine physische Kamera.
- Im Field-Dataset-Export-Job: 13 Browser-/Exporttests bestanden.
- [CodeQL #46470138851](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46470138851): erfolgreich.
- [Quellen-Audit #46503742256](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46503742256): erfolgreich.
- [Wissenschafts-/Website-Prüfung #46493896705](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46493896705): Workflow erfolgreich. Der Log bestätigt eine öffentliche Wissensseite mit HTTP 200 und mehrere Quellenabrufe; er bestätigt weder die ausgelieferte Main-Revision noch den Inhalt der Impressums-/Datenschutzseiten.

### Monitor PR #415 – SQLite-Pfadschutz

[PR #415](https://github.com/simonthomas-ai/Beekeeper-Monitor/pull/415), Draft, Head `79198ef20d944d1523c5dbadde4764d425944260`.

Vier aktuelle Workflow-Läufe auf diesem Head sind erfolgreich:
- [Gesamttest #46563221169](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46563221169)
- [Repository-Integration #46563221072](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46563221072)
- [Integrationsverträge #46563221064](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46563221064)
- [CodeQL #46563221220](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46563221220)

Logauszug Gesamttest: Browser 48 bestanden; WebKit 47 bestanden/1 übersprungen; iPhone-WebKit-Emulation 47 bestanden/1 übersprungen. Der Modell-/Trainings-/Annotationsstatus bleibt separat blockiert (siehe Abschnitt 5).

### BeeKeeper3000 Main

- [Quality Gates #46415744030](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46415744030): vier Jobs erfolgreich.
- [CodeQL #46470596231](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46470596231): Python und JavaScript/TypeScript erfolgreich.
- [LLM Council #46466830911](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46466830911): zum Zeitpunkt der Abfrage noch queued; kein Ergebnis behauptet.

### BeeKeeper3000 Sicherheits-PRs

| PR | Head | aktuelle CI-Prüfung |
|---|---|---|
| [#181 Source-Journal-Pfade](https://github.com/simonthomas-ai/BeeKeeper3000/pull/181) | `2011acf9fb891ca9677e1e6f2c2bdcc724cee9e2` | frühere CI erfolgreich; Stationsabnahme offen |
| [#182 Kamera-Outbox](https://github.com/simonthomas-ai/BeeKeeper3000/pull/182) | `1dbdef14ce971485291223eda3d03de6e04f0b4b` | frühere CI erfolgreich; Stationsabnahme offen |
| [#184 SQLite-Backup-/MeshCore-Pfade](https://github.com/simonthomas-ai/BeeKeeper3000/pull/184) | `361b413fbca360b1655cf54e184b676900f82b8f` | fünf aktuelle Workflows erfolgreich; Elternrechte werden vor DB-Erstellung geprüft |
| [#185 Read-only Station Doctor](https://github.com/simonthomas-ai/BeeKeeper3000/pull/185) | `bba9bfa7bb031ab8785f8a81664fa5f526a82842` | fünf aktuelle Workflows erfolgreich |

Für #184 sind Network, Quality Gates, Windows, Supply Chain und CodeQL erfolgreich. Für #185 sind Network, Quality Gates, Windows, Supply Chain und CodeQL erfolgreich. Windows-Tests dokumentieren plattformabhängige übersprungene Regressionen; diese sind kein Hardware-Nachweis.

Alle genannten Sicherheits-PRs bleiben offen und sind nicht Bestandteil von BeeKeeper-Main. Die Pfadprüfungen reduzieren Link-/Aliasrisiken, behaupten aber keine vollständige race-freie `openat/O_NOFOLLOW`-Garantie gegen einen gleichzeitig schreibenden lokalen Prozess.

Zusätzliche Review-Korrektur in BeeKeeper PR #184 am 01.12.2026: Die Prüfung des POSIX-Elternverzeichnisses wurde vor `prepare_sqlite_storage` verschoben, damit ein abgewiesenes gruppen-/weltzugängliches Verzeichnis keine neue leere SQLite-Datei erhält. Regressionstest `test_rejects_insecure_parent_before_creating_database` bestanden. Finaler Head `361b413f`; Network [#46570858104](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46570858104), Quality [#46570858075](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46570858075), Windows [#46570857982](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46570857982), Supply Chain [#46570858125](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46570858125) und CodeQL [#46570858099](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46570858099) sind auf diesem Head erfolgreich.

### Offene repo-übergreifende Integration

[Monitor PR #414](https://github.com/simonthomas-ai/Beekeeper-Monitor/pull/414) aktualisiert die Cross-Repository-Prüfung auf BeeKeeper-Main `d2ce1e6c`. Der aktuelle Monitor-Main-E2E-Lauf hat noch den BeeKeeper-Runtime-Pin `255cf16551692fc2052b6235d4a654e262eefdc3` ausgecheckt. PR #414 ist nicht gemergt. Vor Main-Merges muss die Pages-Quelle geklärt sein (Abschnitt 4).

Weitere offene, vom aktuellen BeeKeeper-Main abweichende PRs:
- [BeeKeeper PR #165](https://github.com/simonthomas-ai/BeeKeeper3000/pull/165): Vergleich gegen Main `d2ce1e6c` ergibt `diverged`, 22 Commits voraus / 2 zurück. Die Änderungen betreffen unter anderem Kamera-Outbox, lokalen Medienadapter und Source-Client. Vor einer Integration ist ein Rebase und eine erneute vollständige Prüfung erforderlich; nicht automatisch gemergt.
- [BeeKeeper PR #139](https://github.com/simonthomas-ai/BeeKeeper3000/pull/139): OpenCV-Dependabot-PR, Vergleich gegen Main `d2ce1e6c` ergibt `diverged`, 2 Commits voraus / 40 zurück. Der PR ist nicht aktuell genug für eine Merge-Entscheidung; kein automatischer Merge.


## 3. Sicherheit und Softwaregrenzen

- Monitor PR #415 ergänzt eine gemeinsame SQLite-Pfadprüfung gegen Parent-Traversal, Symlinks/Junctions, Sonderdateien, Hardlinks und verwaiste WAL-/SHM-/Journal-Sidecars.
- BeeKeeper PR #184 ergänzt entsprechenden Schutz für Event-Store-/Backup-Pfade und MeshCore-Speicher.
- BeeKeeper PR #185 ergänzt eine read-only Stationspfadprüfung. Sie liest Dateisystem-Metadaten, öffnet keine Datenbank und ändert keine Berechtigungen.
- Die Prüfungen ersetzen keine reale Prüfung des Servicekontos, der POSIX-Verzeichnisrechte oder der NTFS-ACLs. Die tatsächlichen Stationspfade wurden in diesem Lauf nicht geöffnet.
- CodeQL-Erfolg ist kein Beleg dafür, dass sämtliche offenen Code-Scanning-Alerts geschlossen sind; eine vollständige Alert-Inventur liegt hier nicht vor.

## 4. Deployment und Datenschutz

- Monitor meldet `has_pages=true`; BeeKeeper meldet `has_pages=false`.
- Monitor `.github/workflows/pages.yml` ist manuell und führt lokales Staging/Validierung ohne Pages-Upload oder Deploy-Aktion aus.
- Die Pages-Quelle und die tatsächlich ausgelieferte Revision sind über die verfügbare Verbindung nicht lesbar. Ein fehlender Deploy-Schritt schaltet eine bereits bestehende Pages-Veröffentlichung nicht ab.
- Der jüngste verfügbare Website-/Wissenschafts-Workflow #46493896705 bestätigt nur eine Wissensseite und Quellenabrufe; eine direkte Web-Abrufprüfung der Startseite sowie der Rechtstextseiten war in diesem Prüflauf nicht möglich. Daher wird weder aktuelle Nichterreichbarkeit noch Übereinstimmung mit Main behauptet.
- `impressum.html` und `datenschutz.html` enthalten im Main weiterhin Platzhalter für Verantwortliche/Kontakt und unvollständige Angaben. Keine Feld-, Nutzer-, Foto- oder GPS-Daten auf einer öffentlichen Seite erfassen oder hochladen, solange Betreiberrolle, Rechtsgrundlagen und Hosting-Verträge nicht geklärt sind.
- Browser-IndexedDB und lokale Daten sind nicht zusätzlich durch die Anwendung verschlüsselt. JSON-Exporte können Fotos, Freitext und genaue GPS-Daten enthalten; Exporte vor Weitergabe prüfen und lokal schützen.
- Eine historische Inventur vom 30.11. dokumentierte sechs PWA- und acht Review-/CC0-Artefakte, die damals nicht abgelaufen waren (Issues [#318](https://github.com/simonthomas-ai/Beekeeper-Monitor/issues/318) und [#312](https://github.com/simonthomas-ai/Beekeeper-Monitor/issues/312)). Diese Artefaktlisten wurden in diesem Lauf nicht erneut vollständig paginiert; keine Inhalte heruntergeladen oder gelöscht.

## 5. Modell-, Datensatz- und Lizenzstatus

- Beide Repository-Metadaten melden `license=null`; die Root-Datei `LICENSE` liefert in beiden Repositories HTTP 404.
- BeeKeeper `PROVENANCE.md`, `LICENSES.md`, `THIRD_PARTY_NOTICES.md` und `SUPPLY_CHAIN.md` dokumentieren eine geerbte Hornet3000-Quelle und offene Lizenz-/Quellbaumgrenzen. Die vollständige ursprüngliche C++/CMake-Quelle und ein vollständiger Repository-Lizenznachweis fehlen. Daraus wird keine pauschale Lizenz für das Gesamtprojekt abgeleitet.
- Monitor `models/candidates.json` enthält sechs Kandidaten; alle stehen auf `rights_and_runtime_pending`. Es wurden keine Gewichte heruntergeladen oder ausgeführt.
- BeeKeeper `camera/model-capabilities.json` enthält acht Fähigkeiten, alle `enabled=false`, `status=not_validated`, `model=null`. Die zwei aufgeführten Kandidaten bleiben rechtlich/technisch gesperrt.
- Der Monitor-Gesamttest vom 01.12. meldet `MODEL_STATUS=failure`, `TRAINING_STATUS=failure`, `ANNOTATIONS_STATUS=failure`. Der Log nennt das fehlende `datasets/beekeeper/` und fehlende `training/reviewed-annotations.json`. Software-CI bleibt davon getrennt erfolgreich; der KI-Freigabestatus bleibt blockiert.
- Repository-Lizenzdateien oder Git-Blob-IDs beweisen nicht die Rechte an einzelnen Gewichten, Bildern, Annotationen oder die Erlaubnis zur Weiterverteilung. Keine ungeprüften Fremdmodelle oder Trainingsdaten übernehmen.
- 99-%-Erkennungsqualität, unabhängiger Holdout und Feldgenauigkeit sind nicht nachgewiesen.

## 6. Echte Einsatzbereitschaft

Die getestete repo-übergreifende Strecke ist eine Software-/Loopback-Integration mit synthetischen Ereignissen und Metadaten. Sie belegt keine physischen Kamera-Frames, keinen realen Kamera-Producer, keine KI-Inferenz, keinen Funk-Hardwarebetrieb, keine SMS-Zustellung und keinen Dauerbetrieb einer Station.

BeeKeeper beschreibt die Kamera-/ONNX-Pipeline als experimentell: expliziter Shadow-Modus, Vorhersagen werden verworfen; produktive Inferenz ist gesperrt. Die Station wurde nicht mit ihrem tatsächlichen Servicekonto, ihren realen Speicherpfaden und ihren NTFS-/POSIX-Rechten abgenommen.

## 7. Nächste sichere Schritte

1. Administrator prüft Settings → Pages, bestätigt die Quelle oder deaktiviert eine nicht gewünschte Veröffentlichung; danach Live-URL und Revision separat verifizieren.
2. Administrator aktiviert Branch Protection/Rulesets mit erforderlichen Checks für beide Main-Branches. Die verfügbaren Aktionen dieses Prüfpfads bieten dafür keine Schreiboperation.
3. Reale Station geordnet stoppen und konsistente Sicherung einschließlich SQLite-WAL-/Checkpoint-Zustand erstellen; nur eine Kopie read-only mit Station Doctor prüfen.
4. Servicekonto, Pfade, POSIX-Rechte/NTFS-ACLs und Backup-Restore auf echter Hardware abnehmen.
5. Sicherheits-PRs nach Code-/Stationsprüfung integrieren; PR #414 erst nach Pages-Klärung.
6. Kamera-Datenfluss zunächst ohne KI und ohne automatische Alarmierung Ende-zu-Ende mit realer Hardware testen.
7. Modell-/Datensatzfreigabe erst nach vollständiger Rechtekette, geprüften Annotationen und unabhängiger Evaluation.

**Dieser Statusbericht ist kein Feldtest-, Datenschutz-, Rechts- oder KI-Freigabezertifikat. Kein Main-Merge und kein öffentliches Deployment wurden durch diesen Prüflauf ausgelöst.**
