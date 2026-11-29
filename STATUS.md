## Nachtrag – BeeKeeper-Testhärtung gemergt (29.11.2026)

- BeeKeeper PR [#169](https://github.com/simonthomas-ai/BeeKeeper3000/pull/169) wurde als reiner Test-Commit `4bd7c7f176f4266063b984f0a0081825f0184738` in main integriert. Einzige geänderte Datei: `camera/test_onnx_detector.py`; keine Runtime-, Manifest-, Modell- oder Trainingsdatenänderung.
- Neuer Regressionstest `test_matrix6_rejects_raw_yolov8_tensor_shape` weist den Monitor-Hornet3000-Rohtensor `[1,9,8400]` ausdrücklich zurück, wenn er als BeeKeeper-Post-NMS-`matrix6` deklariert wird. Der Test bestand auf Linux und Windows vor und nach dem Merge.
- Post-Merge-CI auf `4bd7c7f`: Quality Gates [#46259830930](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46259830930), Network [#46259830888](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46259830888), CodeQL [#46259830898](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46259830898) und Supply Chain [#46259830937](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46259830937) vollständig erfolgreich. Quality Gates: alle vier Jobs erfolgreich; Linux 114 Runtime-Tests, Windows 114 Runtime-Tests mit zwei plattformbedingten Skips; Local-Media-Suite 25 Tests mit einem POSIX-bedingten Skip. Die neue Matrix6-Regression bestand auf beiden Plattformen.
- Der Post-Merge-Supply-Chain-Lauf erzeugte sechs erwartete öffentliche SBOM-/Audit-Metadatenartefakte (vier CycloneDX-SBOMs und zwei Vulnerability-Audit-Berichte), Ablauf 06.12.2026. Die drei anderen Post-Merge-Run-Artefaktlisten waren leer.
- BeeKeeper PR [#165](https://github.com/simonthomas-ai/BeeKeeper3000/pull/165) bleibt Draft auf Head `d16332d`; Compare zum neuen main: 8 ahead / 1 behind, GitHub meldet derzeit nicht mergebar. Der einzige neue Main-Commit seit seiner Basis ist der oben genannte Test in `camera/test_onnx_detector.py`; vor einem späteren Merge muss der Draft nicht-destruktiv synchronisiert und neu getestet werden. Die reale Stationssicherung und Altclientprüfung fehlen weiterhin.
- Monitor PR [#395](https://github.com/simonthomas-ai/Beekeeper-Monitor/pull/395) bleibt Draft und pinnt weiterhin exakt den BeeKeeper-PR-#165-Head `d16332d`. Nach endgültiger Integration der Herkunftsquarantäne muss der Partner-Pin auf den finalen BeeKeeper-main-Commit aktualisiert werden.

Keine Modellgewichte, Trainingsdaten, Stationsdaten, privaten Fotos oder GPS-Daten geändert. Kein Deployment und keine Produktionsmigration.

---

## Nachtrag – zusätzliche Verifikation 29.11.2026

- **Audit-PR #393:** letzter Dokumentationscommit `581bce428a5ac8b1a4b448de87166816728d9c85`; Ein-Klick-Gesamttest [#46258976331](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46258976331) 3/3 Jobs erfolgreich, CodeQL [#46258976238](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46258976238) erfolgreich; beide Artefaktlisten leer. PR bleibt Draft, 6 ahead / 1 behind, nur `STATUS.md` geändert.
- **Modell-Ausgabevertrag:** Monitor-Hornet3000-ONNX liefert `output0` FLOAT `[1,9,8400]` ohne NMS-Operatoren. BeeKeeper `camera/onnx_detector.py` unterstützt nur drei getrennte Ausgaben oder Post-NMS-`matrix6` `[N,6]`. Der rohe Tensor ist nicht direkt kompatibel. `scripts/hornet3000_decode.py` ist research-only; kein freigegebener Adapter. Vor einer späteren Integration wären ein separat deaktivierter Adapter, bestätigte Vorverarbeitung (Letterbox/Stretch), Klassen-/Koordinatenprüfung, Gewicht-SHA-256 sowie Modell-/Trainingsbildrechte erforderlich. Die ONNX-Metadaten nennen AGPL-3.0; das ist keine vollständige Rechtefreigabe für Gewichte und Trainingsbilder.
- **Historische PWA-Artefakte / Issue [#318](https://github.com/simonthomas-ai/Beekeeper-Monitor/issues/318):** Die aktuelle `.github/workflows/private-pwa.yml` enthält keinen Artifact-Upload und keinen Deployment-Schritt; die Vorschau bleibt lokal auf dem Runner. Sechs bekannte historische Artefakte (fünf `vespaguard-private-pwa`, ein `vespaguard-pwa-preview`) wurden am 29.11. erneut nur über Metadaten geprüft; alle sechs sind `expired=false` und laufen am 03.12.2026 ab. Die letzte vollständige Inventur meldete 164 Artefakte am 28.11.; diese Zahl wurde nicht vollständig neu enumeriert. Keine ZIPs heruntergeladen. Die verbundene GitHub-Schnittstelle bietet keine Artifact-Delete-Aktion; manuelle read-only Inventur und administrative Bereinigung bleiben offen.
- **Weitere offene PRs:** Monitor [#385](https://github.com/simonthomas-ai/Beekeeper-Monitor/pull/385) ist Draft, 8 ahead / 1 behind, nicht mergebar; nur `integrations/HORNET3000-CONNECTION.md` geändert. BeeKeeper [#139](https://github.com/simonthomas-ai/BeeKeeper3000/pull/139) ist ein OpenCV-5.1.0.95-Dependabot-PR, Compare 2 ahead / 32 behind; vor Merge sind Rebase und aktuelle Linux-/Windows-Kompatibilitätstests nötig.
- Die Befunde zu Modellformat, PWA-Artefakten und alten PRs wurden zusätzlich in Monitor Issues [#210](https://github.com/simonthomas-ai/Beekeeper-Monitor/issues/210) und [#318](https://github.com/simonthomas-ai/Beekeeper-Monitor/issues/318) dokumentiert.

---

## Live-Audit-Snapshot – 29.11.2026, 12:39 CET (direkt über GitHub und Actions verifiziert)

> Dieser Abschnitt ist der neueste Prüfstand. Ältere Snapshot-Abschnitte weiter unten sind Historie und dürfen nicht als aktueller Freigabestatus gelesen werden.

### Hauptzweige und Post-Merge-CI

- **Beekeeper-Monitor main:** `0e5d15b96762630a4814819b0b94142471198904` – PR [#394](https://github.com/simonthomas-ai/Beekeeper-Monitor/pull/394) gemergt. Alle sechs Push-Workflows auf exakt diesem Merge-Commit sind abgeschlossen/erfolgreich:
  - Gesamttest [#46249517080](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46249517080): 3/3 Jobs erfolgreich; Browserprotokoll: Chromium 48 bestanden, WebKit 47 bestanden/1 übersprungen, iPhone-WebKit-Emulation 47 bestanden/1 übersprungen; Field-Dataset-Export-Job erfolgreich.
  - CodeQL [#46249517101](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46249517101) erfolgreich.
  - CC0-Publication-Policy [#46249517076](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46249517076) erfolgreich.
  - Taxonomieaudit [#46249517108](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46249517108) erfolgreich.
  - KiCad DRC [#46249517073](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46249517073) und ERC [#46249517081](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46249517081) erfolgreich.
- Monitor-Main-Artefakte sind **nicht alle leer**: Taxonomieaudit erzeugte `european-apiary-taxon-audit`, KiCad DRC `sensoradapter-kicad-drc`, KiCad ERC `sensoradapter-kicad-erc`; alle drei laufen nach 14 Tagen am 13.12.2026 ab. Die übrigen drei Monitor-Main-Läufe erzeugten keine Artefakte. Es handelt sich laut Workflow/Policy um Taxonomie- bzw. Engineering-Berichte, nicht um private Feldbilder/GPS/Stationsdaten.
- **BeeKeeper3000 main:** `0e6517f78fab754e0fabdb050abfcfdcb39a600f` – PR [#168](https://github.com/simonthomas-ai/BeeKeeper3000/pull/168) gemergt. Alle vier Push-Workflows auf dem Merge-Commit erfolgreich: Quality Gates, Network 3/3, Supply Chain 5/5, CodeQL 2/2.
- BeeKeeper-Main-Supply-Chain-Lauf [#46239517975](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46239517975) erzeugte sechs öffentliche CI-Artefakte: vier CycloneDX-SBOMs und zwei Vulnerability-Audit-Berichte (`training-declared-requirements-cyclonedx-sbom`, `nmea-serial-cyclonedx-sbom`, `camera-runtime-vulnerability-audit`, `python-vulnerability-audit`, `meshcore-runtime-cyclonedx-sbom`, `camera-runtime-cyclonedx-sbom` – insgesamt sechs Einträge). Sie laufen nach sieben Tagen am 06.12.2026 ab. Die drei anderen BeeKeeper-Main-Run-Artefaktlisten waren leer. Diese SBOM-/Audit-Metadaten sind beabsichtigte Lieferkettenberichte; sie sind öffentlich abrufbar, aber keine privaten Stationsdaten.

### Aktuelle Integrations-PRs und CI auf den exakten Heads

- **BeeKeeper PR [#165](https://github.com/simonthomas-ai/BeeKeeper3000/pull/165):** Head `d16332d9fc4f7b2d88d7b6a3c68c25f82a0dc29f`; Compare gegen main `0e6517f`: 8 ahead / 0 behind; GitHub meldet mergebar, PR bleibt Draft. Alle sechs Workflows auf diesem Head abgeschlossen/erfolgreich: Quality Gates [#46240081554](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46240081554), Network [#46240081568](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46240081568), Bridge Security [#46240081545](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46240081545), Windows Launcher [#46240081530](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46240081530), Supply Chain [#46240081540](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46240081540), CodeQL [#46240081573](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46240081573). Quality-Gates-Logs zeigen 120 Kamera-/Outbox-Tests auf Linux und Windows; Windows weist zwei plattformbedingte Skips aus. Zusätzliche Windows-Local-Media-Suite: 26 Tests, ein POSIX-bedingter Skip. Die Tests bestätigen den read-only Origin-Preflight, explizite Herkunft, Quarantäne und Symlink-/WAL-/Rollback-Journal-Sperren.
- **Monitor PR [#395](https://github.com/simonthomas-ai/Beekeeper-Monitor/pull/395):** Head `7e3c2931b2fdabe43ffe2ce444516016225fdcd0`; Compare gegen main `0e5d15b`: 4 ahead / 0 behind; mergebar, weiterhin Draft. Vier Workflows auf exakt diesem Head abgeschlossen/erfolgreich: Repository-Integration [#46249985243](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46249985243), Integration Contracts [#46249985270](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46249985270), CodeQL [#46249985311](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46249985311), Ein-Klick-Gesamttest [#46249985249](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46249985249). Der Gesamttest hatte 3/3 erfolgreiche Jobs; Field-Dataset-Export gegen BeeKeeper-Validator erfolgreich.
- Die **zehn** abgefragten PR-Run-Artefaktlisten für BeeKeeper #165 (sechs Läufe) und Monitor #395 (vier Läufe) waren leer. Das sagt nichts über ältere, bereits vorhandene Actions-Artefakte aus.

### KI-Readiness – bewusst nicht freigegeben

- Sowohl der aktuelle Monitor-Main-Gesamttest [#46249517080](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46249517080) als auch der PR-Gesamttest #395 melden `MODEL_STATUS=failure`, `TRAINING_STATUS=failure`, `ANNOTATIONS_STATUS=failure`, `TAXONOMY_STATUS=success` und 23 offene Freigabepunkte.
- Der Trainingscheck meldet konkret, dass `datasets/beekeeper/` fehlt; außerdem fehlt `training/reviewed-annotations.json`. Gefordert werden Bildprovenienz, Lizenz-/SHA-256-Nachweis je Bild, fachlich geprüfte Art-/Boxlabels und split-sichere Trennung.
- `models/candidates.json` enthält sechs externe Modellkandidaten; alle stehen auf `rights_and_runtime_pending`, Gesamtstatus `candidates_only_no_execution`. Keine Gewichte oder Trainingsdaten in Runtime übernommen. Keine 99-%-Erkennungsleistung nachgewiesen.

### Kritische Herkunfts- und Integrationsgrenze

- BeeKeeper-main `network/source_events.py` enthält weiterhin `origin = value.get("origin", "camera")`. Ein Client ohne Herkunft kann damit weiterhin als Kameraquelle behandelt werden.
- PR #165 ersetzt dies im Draft durch `legacy_unverified` und Quarantäne; fehlende Herkunft wird nicht automatisch als Kamera klassifiziert.
- Monitor PR #395 pinnt den BeeKeeper-PR-#165-Head exakt und prüft explizite Kamera-Herkunft, getrennte manuelle Beobachtungen und die Zurückweisung von `local_media_unverified`.
- `origin` ist clientgeliefertes Routing-Metadatum, keine kryptografische Producer-Attestierung. Alle Cross-Repository-E2E-Daten sind synthetisch/Loopback; keine physische Station, Kamera, Funkstrecke oder KI-Inferenz wurde abgenommen.
- PR #165 und PR #395 bleiben Draft. Vor Merge/Migration fehlen eine geordnet gestoppte, konsistente Stationssicherung einschließlich SQLite-Checkpoint/Sidecars und die kontrollierte Altclient-Kompatibilitätsprüfung. Der Preflight ist ausschließlich read-only; ein nichtleeres WAL/Rollback-Journal oder mehrdeutige Legacy-Zeilen müssen blockieren.

### Deployment, Sicherheit, Datenschutz und Rechte

- `.github/workflows/pages.yml` ist Verify-only: lokale PWA-Prüfung/Staging, keine Pages-Upload- oder Deployment-Aktion. Die tatsächliche Pages-Quelle/-Einstellung konnte über die erlaubte GitHub-API-Abfrage nicht verifiziert werden. Kein Deployment ausgelöst.
- Branch-Protection-Endpunkte lieferten für beide Repositories HTTP 403 (`Resource not accessible by integration`); sichtbare Repository-Rulesets: `[]`. Damit ist Branch-Schutz nicht bestätigt.
- Beide Repositories sind öffentlich. Root-`LICENSE` lieferte in beiden Repositories 404. BeeKeeper `LICENSES.md` nennt sich ausdrücklich vorläufig; `THIRD_PARTY_NOTICES.md` bestätigt, dass vollständige ursprüngliche Hornet3000-Quelle und maßgebliche Copyright-/Lizenznotices im veröffentlichten Baum fehlen. Keine pauschale Weitergabefreigabe.
- `datenschutz.html` und `impressum.html` enthalten Betreiber-/Kontaktplatzhalter. Die Datenschutzhinweise beschreiben lokale IndexedDB-/Exportdaten einschließlich möglicher Fotos/GPS und weisen darauf hin, dass die App keine zusätzliche Verschlüsselung bereitstellt. Keine öffentliche rechtliche Freigabe.
- Die Repository-Metadaten bestätigen Admin-Berechtigung des verbundenen Kontos, aber die Branch-Protection-API bleibt für die Integration gesperrt. Keine Schutzregeln geändert.

### Nächster sicherer Schritt

Eine reale Station geordnet stoppen, eine konsistente und lokal geschützte Sicherung einschließlich SQLite-Checkpoint/Sidecars erstellen und ausschließlich die Kopie mit dem read-only Outbox-Origin-Preflight prüfen. Bei `BLOCKED_REQUIRES_MANUAL_REVIEW`, WAL-/Journal-Resten oder Fehlern keine Migration starten. Danach Altclients kontrolliert testen. Erst anschließend PR #165 menschlich freigeben; danach Monitor PR #395 auf den endgültigen BeeKeeper-main-Commit umstellen und die CI erneut ausführen.

In dieser Runde wurden nur Prüfungen und Audit-Dokumentation vorgenommen. Keine Produktionsdatenbank, privaten Fotos, GPS-Daten, Secrets, Modellgewichte oder Trainingsdaten übertragen/geändert. Kein Deployment und keine Produktionsmigration.

---

## Live-Audit-Snapshot – 29.11.2026, 10:42 UTC (erneut direkt verifiziert)

### Hauptzweige und CI

- **Beekeeper-Monitor main:** `0e5d15b96762630a4814819b0b94142471198904`, Merge von PR [#394](https://github.com/simonthomas-ai/Beekeeper-Monitor/pull/394). Der PR-Head war `dd58a6bca5d556b62628da2fab7738e2eee6dfd0`. Auf genau diesem Head: Gesamttest [#46243985710](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46243985710) 3/3 Jobs, CodeQL [#46243985713](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46243985713) 2/2, CC0-Publication-Policy [#46243985708](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46243985708), KiCad ERC [#46243985792](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46243985792) und KiCad DRC [#46243985707](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46243985707) erfolgreich. Der erste DRC-Versuch scheiterte vor dem DRC-Schritt an einem temporären HTTP-503 beim Ubuntu-Paketdownload; der fehlgeschlagene Job wurde erneut gestartet und der DRC-Lauf meldete anschließend `Found 0 violations`. ERC-/DRC-Berichte sind auf 14 Tage begrenzt; DRC lädt nur `drc-report.txt` hoch. Diese PR-Head-Läufe sind kein separater Post-Merge-Nachweis: Die verbundene Abfrage für Main-Commit `0e5d15b` lieferte keine PR-getriggerten Runs und keine kombinierten Status-Einträge.
- **BeeKeeper3000 main:** `0e6517f78fab754e0fabdb050abfcfdcb39a600f`, Merge von PR [#168](https://github.com/simonthomas-ai/BeeKeeper3000/pull/168). Die Outbox weist Symlink-/Junction-Pfade vor SQLite-Zugriff zurück und prüft nach dem Anlegen von Elternverzeichnissen erneut. Post-Merge-Prüfungen auf genau diesem Main-Commit: Quality Gates [#46239517959](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46239517959) 4/4, Network Tests [#46239518027](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46239518027) 3/3, Supply Chain/SBOM [#46239517975](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46239517975) 5/5 und CodeQL [#46239517976](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46239517976) 2/2 erfolgreich. Der Supply-Chain-Lauf erzeugte sechs als SBOM-/Audit-Berichte benannte Artefakte, die am 06.12.2026 ablaufen; ihre Inhalte wurden in dieser Runde nicht heruntergeladen oder inhaltlich geprüft.

### Aktuelle Integrations-PRs – exakte Heads

- **BeeKeeper PR #165:** Basis Main `0e6517f78fab754e0fabdb050abfcfdcb39a600f`; Head `d16332d9fc4f7b2d88d7b6a3c68c25f82a0dc29f`; Compare 8 Commits ahead / 0 behind. GitHub meldet mergebar, PR bleibt Draft. Auf exakt diesem Head erfolgreich: Quality Gates [#46240081554](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46240081554) (4 Jobs), Network [#46240081568](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46240081568) (3), Bridge Security [#46240081545](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46240081545) (2), Windows Launcher [#46240081530](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46240081530) (1), Supply Chain [#46240081540](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46240081540) (5) und CodeQL [#46240081573](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46240081573) (2). Alle Jobs erfolgreich; alle sechs Run-Artefaktlisten leer. Main enthält weiterhin den Legacy-Default `origin = value.get("origin", "camera")`. Der PR setzt fehlende Herkunft auf `legacy_unverified` und quarantänisiert mehrdeutige Alt-Ereignisse. `origin` bleibt clientgeliefertes Routing-Metadatum, keine kryptografische Producer-Attestierung. Draft bis geordnet gestoppte, konsistente Stationssicherung und kontrollierte Altclientprüfung abgeschlossen sind.
- **Monitor PR #395:** Basis Main `0e5d15b96762630a4814819b0b94142471198904`; Head `7e3c2931b2fdabe43ffe2ce444516016225fdcd0`; Compare 4 Commits ahead / 0 behind. GitHub meldet mergebar, PR bleibt Draft. Der Branch pinnt beide Partner-Checkouts exakt auf BeeKeeper PR #165 Head `d16332d`. Auf exakt diesem Monitor-Head erfolgreich: Repository-Integration [#46249985243](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46249985243) (1 Job), Integration Contracts [#46249985270](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46249985270) (2), CodeQL [#46249985311](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46249985311) (2) und Ein-Klick-Gesamttest [#46249985249](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46249985249) (3). Alle Jobs erfolgreich; alle vier Run-Artefaktlisten leer. Die Tests verwenden synthetische/Loopback-Ereignisse, keine physische Station. Nicht mergen, bevor #165 nach Stationsprüfung in BeeKeeper-main übernommen wurde; danach Partner-Pins auf den endgültigen BeeKeeper-main-Commit umstellen und CI wiederholen.

### Sicherheit, Deployment, Lizenz und Feldfreigabe

- **Deployment:** Die aktuelle `.github/workflows/pages.yml` ist Verify-only und enthält keine Pages-Upload-/Deploy-Aktion. Repository-Metadaten melden `has_pages=true`; die tatsächliche Pages-Quelle und ausgelieferte Version konnten über die verbundene Schnittstelle nicht gelesen werden. Kein Deployment ausgelöst. Die Rechtsplatzhalter-Prüfung in `pages.yml` ist fail-closed.
- **Öffentliche Artefakte:** Neue Monitor-Engineering-Uploads sind explizit auf höchstens 14 Tage begrenzt; DRC-Upload ist auf den einzelnen Report begrenzt. Das entfernt keine historischen Artefakte. Die manuelle read-only Inventur aus PR #386 wurde in dieser Runde nicht dispatcht; keine historischen Artefakte gelöscht oder heruntergeladen. Die sechs BeeKeeper-SBOM-/Audit-Artefakte des Main-Laufs sind öffentlich und laufen am 06.12.2026 ab.
- **Branch-Schutz:** Letzter dokumentierter Befund: beide Main-Branches `protected=false`, Rulesets-Abfragen leer; Branch-Protection-Detailabfrage HTTP 403. Keine Admin-Änderung möglich, kein Umgehungsversuch.
- **Lizenzen:** Root-`LICENSE` fehlt in beiden Repositories (GitHub Contents API 404). BeeKeeper `LICENSES.md` bezeichnet sich selbst als vorläufiges Engineering-Inventar. Sechs Monitor-Modellkandidaten stehen auf `rights_and_runtime_pending`; `models/candidates.json` nennt `candidates_only_no_execution`. Keine Modellgewichte oder Trainingsdaten aktiviert oder geladen. Quellcode-, Modellgewichts-, Bild- und Datensatzrechte bleiben getrennt zu prüfen.
- **Datenschutz:** `impressum.html` und `datenschutz.html` enthalten weiterhin Betreiber-/Anschrift-/Kontakt-/Rechtsgrundlagen-Platzhalter. Die Datenschutzhinweise beschreiben GitHub Pages als Hosting, obwohl die tatsächliche Pages-Quelle nicht verifiziert ist. IndexedDB-/SQLite-Daten und JSON-Exporte können Fotos, Notizen und GPS enthalten; zusätzliche anwendungsseitige Verschlüsselung ist nicht dokumentiert.
- **KI-/Feldreife:** PR #395 Gesamttest meldet weiterhin `MODEL_STATUS=failure`, `TRAINING_STATUS=failure`, `ANNOTATIONS_STATUS=failure`, `TAXONOMY_STATUS=success`, Freigabestatus `GESPERRT`, 23 offene Freigabepunkte. Es fehlen freigegebene Provenienz und geprüfte Annotationen. Alle E2E-Daten sind synthetisch/Loopback; keine reale Kamera-, Funk-, Raspberry-Pi- oder Dauerbetriebsabnahme. 99-%-Erkennungsleistung nicht nachgewiesen.

### Nächster sicherer Schritt

1. Eigentümer startet die manuelle read-only Artefaktinventur auf Main und prüft IDs, bevor einzelne historische Artefakte administrativ entfernt werden.
2. Admin kontrolliert Branch-Schutz/Required Checks und die tatsächliche Pages-Quelle in GitHub Settings.
3. Station geordnet stoppen, konsistente Backup-Kopie inklusive SQLite-Checkpoint erstellen und ausschließlich diese Kopie mit `python -m camera.audit_outbox_origins --database "<backup>"` read-only prüfen. Bei `BLOCKED_REQUIRES_MANUAL_REVIEW` oder Fehler keine Migration starten.
4. Danach alte Stationsclients kontrolliert testen; erst dann PR #165 menschlich freigeben. Anschließend PR #395 auf den endgültigen BeeKeeper-main-Commit umstellen und erneut testen.
5. KI bleibt gesperrt, bis Rechtekette, geprüfte Annotationen, unabhängiger Feld-Holdout und reale Zielhardware-Validierung belegt sind.

---

## Live-Audit-Snapshot – 29.11.2026, 08:07 UTC

### Verifizierte Hauptzweige
- **Beekeeper-Monitor main:** `3edc47ea6fad466c84aeb943f55d1b246297dadf` – Squash-Merge PR [#392](https://github.com/simonthomas-ai/Beekeeper-Monitor/pull/392): CodeQL `init` und `analyze` sind gemeinsam auf denselben unveränderlichen Upstream-Commit `915412ff23e8b7659517e607487dbeae018f2934` (v4.39.5) gepinnt. Dependabot gruppiert künftige `github/codeql-action/*`-Updates.
- **BeeKeeper3000 main:** `0e6517f78fab754e0fabdb050abfcfdcb39a600f` – Merge PR [#168](https://github.com/simonthomas-ai/BeeKeeper3000/pull/168): Die Kamera-Outbox weist Symlink-/Junction-Pfade vor SQLite-Zugriff zurück und prüft nach dem Anlegen von Elternverzeichnissen erneut.

### CI – genaue Revisionen und Grenzen
- **BeeKeeper Main `0e6517f` nach Merge #168:** Quality Gates [#46239517959](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46239517959) 4/4 Jobs, Network Tests [#46239518027](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46239518027) 3/3, Supply Chain/SBOM [#46239517975](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46239517975) 5/5 und CodeQL [#46239517976](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46239517976) 2/2 erfolgreich. Linux-Kamera-Runtime: 113 Tests `OK`; Symlink-Datei-/Elternpfad-Regressionen erfolgreich. Die Supply-Chain-Ausführung erzeugte sechs öffentliche SBOM-/Audit-Artefakte, keine Benutzerfotos oder Stationsdaten.
- **Monitor Main vor PR #392, `949775a`:** Gesamttest [#46230801678](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46230801678) 3/3, CodeQL [#46230801745](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46230801745) 2/2 und CC0-Publication-Policy [#46230801709](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46230801709) erfolgreich.
- **Monitor PR #392, vor Merge auf Head `7e9b5dd`:** Gesamttest [#46240926065](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46240926065) 3/3, CodeQL [#46240925994](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46240925994) Python/JavaScript erfolgreich, CC0-Policy [#46240926071](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46240926071) erfolgreich. Nach Merge auf Main `3edc47e` laufen die Post-Merge-Prüfungen noch: Gesamttest [#46241632829](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46241632829) war beim Snapshot queued, CodeQL [#46241632852](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46241632852) in progress; CC0-Policy [#46241632900](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46241632900) erfolgreich. PR-CI nicht als Post-Merge-CI ausgeben.
- **BeeKeeper PR #165, Head `d16332d9fc4f7b2d88d7b6a3c68c25f82a0dc29f`:** Basis Main `0e6517f`, 8 Commits ahead / 0 behind, GitHub mergeable, weiterhin Draft. Quality Gates [#46240081554](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46240081554), Network [#46240081568](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46240081568), Bridge Security [#46240081545](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46240081545), Windows Launcher [#46240081530](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46240081530), Supply Chain [#46240081540](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46240081540) und CodeQL [#46240081573](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46240081573) erfolgreich. Kamera-Runtime-Log: 120 Tests `OK`; explizite Herkunfts- und Symlink-Regressionsprüfungen erfolgreich.
- **Monitor PR #379:** Partner-Pin ist unveränderlich auf BeeKeeper PR #165 `d16332d` gesetzt. Nach dem Monitor-CodeQL-Merge wurde der Branch nicht-destruktiv auf Main `3edc47e` synchronisiert: neuer Head `8dad9902f2e70a84c31992be20783a1d23f8ad26`, 16 Commits ahead / 0 behind, weiterhin Draft. Die neuen Läufe wurden ausgelöst; Repository-Integration [#46241776720](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46241776720) war beim Snapshot queued. Die vorherigen grünen Läufe auf Head `48072dcb` gelten nicht als Nachweis für den neuen Head.

### Konkrete Integrationslücken
- BeeKeeper Main `network/source_events.py` verwendet weiterhin `value.get("origin", "camera")`. PR #165 ändert fehlende Herkunft in `legacy_unverified`, quarantänisiert mehrdeutige Alt-Ereignisse und verhindert ihre Weiterleitung. Der PR ist nicht in Main.
- PR #165 bleibt Draft, bis eine geordnet gestoppte, konsistente Stationssicherung und die Kompatibilität alter Stationsclients geprüft sind. Der vorhandene `camera/audit_outbox_origins.py`-Prüfer arbeitet read-only, gibt nur aggregierte Zähler aus und verlangt eine saubere Backup-Kopie ohne nichtleere WAL-/Journal-Sidecars.
- PR #379 ist die Cross-Repository-Prüfung gegen exakt den Draft-Head von #165. Neue CI auf `8dad990` muss vollständig erfolgreich sein, bevor eine Integration erwogen wird.
- Monitor PRs #390/#391 (separate CodeQL-Updates mit gemischten Versionen) wurden nach Merge des synchronisierten Fixes #392 als redundant geschlossen.

### Sicherheit, Datenschutz, Deployment
- **Branch-Schutz:** Beide Branch-Objekte melden `protected=false`; die Rulesets-Abfragen liefern jeweils `[]`. Die Branch-Protection-Detailabfrage liefert HTTP 403; die verbundene GitHub-App kann die Admin-Einstellung nicht ändern. Kein Umgehungsversuch.
- **Pages:** Repository-Metadaten melden Monitor `has_pages=true`, BeeKeeper `has_pages=false`. Monitor `.github/workflows/pages.yml` ist Verify-only ohne Upload-/Deploy-Aktion und enthält einen fail-closed Rechtsplatzhalter-Check. Die Pages-Quelle/aktuell ausgelieferte Version war über die verbundene Schnittstelle nicht lesbar; ein bereits bestehendes branchbasiertes Hosting kann daher nicht ausgeschlossen werden. Kein Deployment ausgelöst.
- **Öffentliche Actions-Artefakte:** Die geprüften Monitor-Gesamttest-/CC0-Läufe und BeeKeeper-Quality-Gates erzeugten keine Artefakte. Andere Monitor-Workflows laden weiterhin Taxonomie-CSV, KiCad-ERC/DRC-Berichte und Upstream-Lizenzprüfmanifest hoch; BeeKeeper Supply Chain veröffentlicht sechs SBOM-/Audit-Berichte. Die geprüften Pfade enthalten keine privaten Imkerbilder/GPS, bleiben aber öffentlich abrufbare Build-Ausgaben. Historische Artefakte wurden nicht inventarisiert/gelöscht; der manuelle Read-only-Inventurworkflow ist noch nicht dispatcht.
- **Lizenzen:** Root-`LICENSE` fehlt in beiden Repositories (404). BeeKeeper `LICENSES.md` ist ausdrücklich vorläufig; keine pauschale Lizenz für alle geerbten Dateien, Modellgewichte oder Trainingsbilder. Sechs Monitor-Modellkandidaten stehen auf `rights_and_runtime_pending`; Status `candidates_only_no_execution`. Keine Gewichte oder Datensätze aktiviert.
- **Datenschutz:** `datenschutz.html` und `impressum.html` enthalten Betreiber-/Kontakt-/Rechtsgrundlagen-Platzhalter. Lokale IndexedDB-/SQLite-Daten und JSON-Exporte können Fotos, Notizen und GPS enthalten; keine zusätzliche anwendungsseitige Verschlüsselung dokumentiert.

### KI- und Feldfreigabe
- Der Monitor-Gesamttest berichtet weiterhin `MODEL_STATUS=failure`, `TRAINING_STATUS=failure` und `ANNOTATIONS_STATUS=failure`; die Freigabe bleibt gesperrt, weil `datasets/beekeeper` und `training/reviewed-annotations.json` fehlen.
- Keine unabhängigen Feld-Holdouts, fachlich geprüften Annotationen, reale Raspberry-Pi-/Kamera-Dauerabnahme oder 99-%-Erkennungsleistung nachgewiesen. Browser-/Bridge-Fixtures sind synthetisch; CI-Grün ist keine KI- oder Feldfreigabe.

### Nächster sicherer Schritt
1. Eigentümer startet die manuelle Read-only-Artefaktinventur auf Monitor Main und prüft IDs/Metadaten; keine automatische Löschung.
2. Admin kontrolliert die Pages-Quelle und richtet Branch-Schutz/Required Checks für beide Main-Zweige ein.
3. Eine Station geordnet stoppen, konsistente lokale Sicherung erstellen und nur diese Kopie mit `python -m camera.audit_outbox_origins --database "<backup>"` prüfen. Bei `BLOCKED_REQUIRES_MANUAL_REVIEW` oder Fehler keine Migration starten.
4. Erst nach Stations-/Altclientprüfung PR #165 menschlich freigeben; danach PR #379 mit dem finalen BeeKeeper-Main-Pin synchronisieren und E2E wiederholen.
5. Keine Modellgewichte oder Trainingsdaten übernehmen, bevor Rechtekette, technische Ausgabeverträge und unabhängige Feldvalidierung dokumentiert sind.

---

## Historischer Audit-Snapshot – 29.11.2026, 05:45 CET

### Verifizierte Hauptzweige
- **Beekeeper-Monitor main:** `623eaaa8ec888abcf9a0a918114bb98eb55e0595` – Merge von PR [#386](https://github.com/simonthomas-ai/Beekeeper-Monitor/pull/386). Der Commit ergänzt ausschließlich eine manuelle, owner-beschränkte, read-only Inventur für Actions-Artefaktmetadaten; keine Runtime-, Modell- oder Deploymentänderung.
- **BeeKeeper3000 main:** `2f4c3972e5d20c6bd91a8caddf0c99b9a4b9350a` – Dokumentationscommit. Runtime-Basis bleibt `93873249e4175dcf0e8ab507658def59f7cabfb4`.

### Verifizierte CI – genaue Revisionen beachten
- **Monitor PR #386, Head `ea2c7282b79fffb29d557755dd102aaa3f81d539`:** Gesamttest [#46218208933](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46218208933), 3/3 Jobs erfolgreich; CodeQL [#46218208921](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46218208921), Python und JavaScript/TypeScript erfolgreich. Die drei Jobs des Gesamttests (Dataset-Export, Bridge-Integration, Gesamttest) sind abgeschlossen. Das sind PR-Head-Prüfungen; ein separater Post-Merge-Lauf auf `623eaaa8` wurde nicht verifiziert.
- **BeeKeeper Runtime-Basis `93873249`:** Post-Merge Quality Gates [#46188361963](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46188361963) 4/4, Network Tests [#46188361883](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46188361883) 3/3, CodeQL [#46188361891](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46188361891) 2/2 und Supply Chain [#46188361866](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46188361866) 5/5 Jobs erfolgreich. Diese Läufe beziehen sich auf den Runtime-Elterncommit; der aktuelle Main-Commit `2f4c397` ist Dokumentation.
- **BeeKeeper PR #165, Head `657e5a611de8aa34e9b07408a873580438342f08`:** Quality Gates [#46188400278](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46188400278), Network [#46188400318](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46188400318), Bridge Security [#46188400231](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46188400231), Windows Launcher [#46188400241](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46188400241), Supply Chain [#46188400289](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46188400289) und CodeQL [#46188400243](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46188400243) erfolgreich. Der Compare gegen Main `2f4c397` ist inzwischen **6 ahead / 1 behind**, Status `diverged`; PR-Metadaten melden `mergeable=false`. Der zurückliegende Main-Commit ist die neue Feldtest-Dokumentation. Draft bleibt bis zur Stations-/Altclientprüfung.
- **Monitor PR #379, Head `5e5b5621ba21fce2c8285534d314710f5e34854d`:** Gesamttest [#46188415354](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46188415354), Repository-Integration [#46188415338](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46188415338), Integration Contracts [#46188415419](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46188415419) und CodeQL [#46188415423](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46188415423) erfolgreich. Gegen aktuellen Main `623eaaa8` inzwischen **13 ahead / 4 behind**, `diverged`, `mergeable=false`. Die grünen Läufe sind auf dem älteren PR-Head und müssen nach Synchronisierung erneut ausgeführt werden.

### Aktuelle technische und fachliche Sperren
- BeeKeeper Main `network/source_events.py` verwendet weiterhin `origin = value.get("origin", "camera")`. Fehlende Herkunft wird also noch als Kamera normalisiert. Die Quarantäneänderung liegt in PR #165, nicht in Main.
- PR #165 ändert 21 Dateien einschließlich Source API, Bridge, Outbox und Migration. Die Tests verwenden synthetische Fixtures. Es fehlt eine geordnet gestoppte, konsistente Stationssicherung sowie die kontrollierte Prüfung alter Stationsclients. Keine Produktionsdatenbank umetikettieren.
- Monitor-Gesamttestlog aus PR #386 meldet `MODEL_STATUS=failure`, `TRAINING_STATUS=failure`, `ANNOTATIONS_STATUS=failure`; Freigabestatus **GESPERRT**, 23 offene Freigabepunkte. Die Software-CI ist erfolgreich, weil diese fachlichen Sperren sichtbar bleiben.
- Sechs Monitor-Modellkandidaten stehen auf `rights_and_runtime_pending`. Keine Gewichte, kein freigegebener Realbild-Datensatz, keine geprüften Annotationen und kein unabhängiger Feld-Holdout. Keine 99-%-Erkennungsleistung nachgewiesen.

### Sicherheit, Datenschutz, Lizenz und Deployment
- PR #386 stellt einen manuellen, owner-only Workflow mit `actions: read` und `contents: read` bereit. Er ist **read-only** und wurde in dieser Runde nicht dispatcht; deshalb liegt noch keine neue vollständige Artefaktinventur vor. Keine Artefakte gelöscht oder heruntergeladen.
- Beide Main-Branches wurden zuletzt mit `protected=false` und ohne Rulesets dokumentiert. Die verbundene GitHub-Schnittstelle bietet hier keine administrative Schreibaktion; keine Umgehung.
- Monitor `pages.yml` ist Verify-only und enthält keinen Pages-Upload/Deploy-Schritt. Repository-Metadaten meldeten `has_pages=true`; die tatsächliche Pages-Quelle/Erreichbarkeit ist nicht abschließend verifiziert. Kein Deployment ausgelöst.
- Beide Repositories sind öffentlich; GitHub-Lizenzmetadaten sind `null`, Root-`LICENSE` fehlt. BeeKeeper `THIRD_PARTY_NOTICES.md` hält fest, dass die vollständige ursprüngliche Hornet3000-Quelle und maßgebliche Lizenz-/Copyright-Notices nicht im veröffentlichten Baum liegen. Keine pauschale Weitergabefreigabe.
- `datenschutz.html` und `impressum.html` enthalten Betreiber-/Kontakt-/Rechtsgrundlagen-Platzhalter. IndexedDB und lokale SQLite-Daten sind nicht zusätzlich anwendungsseitig verschlüsselt; JSON-Exporte können Fotos und GPS enthalten.
- Kein physischer Stations-/Raspberry-Pi-Dauerbetrieb, keine unabhängige Feldvalidierung und keine produktive KI-Inferenz nachgewiesen.

### Nächster sicherer Schritt
1. Eigentümer startet den read-only Inventur-Workflow manuell auf Main und prüft die ausgegebenen IDs/Metadaten; keine automatische Löschung.
2. Admin prüft und setzt Branch-Schutz/Required Checks sowie kontrolliert die tatsächliche Pages-Quelle in GitHub Settings.
3. Station geordnet stoppen, konsistente Sicherung erstellen und ausschließlich die Kopie mit `python -m camera.audit_outbox_origins --database "<backup>"` read-only prüfen.
4. Erst danach PR #165 aktualisieren, erneut alle sechs CI-Gruppen ausführen und PR #379 gegen die endgültige BeeKeeper-Revision synchronisieren.

---

## Historischer Audit-Snapshot – 28.11.2026, 22:40 CET

### Geprüfte Hauptzweige und Main-CI

- Beekeeper-Monitor `main`: `195ae7f01ecdf9b52b0f1985eb6cc500b44bf0a4`. Post-Merge-Push-Gesamttest [#46183043744](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46183043744) erfolgreich (3 Jobs); CodeQL [#46183043814](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46183043814) erfolgreich (2 Analysen).
- BeeKeeper3000 `main`: `93873249e4175dcf0e8ab507658def59f7cabfb4`. Post-Merge-Quality-Gates [#46188361963](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46188361963) 4/4 Jobs, Network Tests [#46188361883](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46188361883) 3/3, CodeQL [#46188361891](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46188361891) 2/2 Analysen und Supply Chain [#46188361866](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46188361866) 5/5 Jobs erfolgreich. Diese Ergebnisse betreffen die genannten Software-/Abhängigkeitsprüfungen, nicht KI- oder Hardwarefreigabe.

### Offene Herkunftsänderung – BeeKeeper PR #165

- Aktueller Draft-Head: `657e5a611de8aa34e9b07408a873580438342f08`; Basis ist BeeKeeper-Main `93873249`. GitHub-Compare bestätigt 6 Commits ahead / 0 behind; PR-Metadaten melden `mergeable=true`, der PR bleibt bewusst Draft.
- Aktuelle PR-Läufe auf genau diesem Head: Quality Gates [#46188400278](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46188400278) 4/4 Jobs; Network Tests [#46188400318](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46188400318) 3/3; Bridge Security [#46188400231](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46188400231) Linux/Windows erfolgreich; Windows Station Launcher [#46188400241](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46188400241), Supply Chain [#46188400289](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46188400289) und CodeQL [#46188400243](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46188400243) erfolgreich.
- Die aktuelle Quality-Gate-Logs enthalten 118 Kamera-/Outbox-Tests unter Linux und 118 unter Windows; Windows meldet 2 plattformbedingte Skips. Bridge Security ist auf beiden Plattformen erfolgreich.
- Main enthält weiterhin in `network/source_events.py` die Rückwärtskompatibilitätsvoreinstellung `origin = value.get("origin", "camera")`. PR #165 ändert fehlendes `origin` zu `legacy_unverified`, trennt lokale Medien und quarantänisiert mehrdeutige Legacy-Ereignisse. `origin` bleibt clientgeliefertes Routing-Metadatum, keine kryptografische Producer-Attestierung.
- **Nicht mergen:** Es fehlt weiterhin die Prüfung einer gestoppten, konsistenten Stationssicherung und kontrollierter Altstationsclients. Die geänderte Outbox-Initialisierung kann mehrdeutige alte Zeilen fail-closed blockieren; ohne reale Kompatibilitätsprüfung wäre ein Main-Merge ein Betriebsrisiko. Keine Produktionsdatenbank geändert.

### Cross-Repository-Prüfung – Monitor PR #379

- Aktueller Draft-Head: `5e5b5621ba21fce2c8285534d314710f5e34854d`; Basis Monitor-Main `195ae7f`. GitHub-Compare bestätigt 13 Commits ahead / 0 behind (die ältere PR-Beschreibung mit 7 ahead ist überholt); PR-Metadaten melden `mergeable=true`.
- Aktuelle Läufe auf diesem Head: Gesamttest [#46188415354](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46188415354) 3/3 Jobs, Repository-Integration [#46188415338](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46188415338), Integration Contracts [#46188415419](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46188415419) und CodeQL [#46188415423](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46188415423) erfolgreich.
- Aktuelle Browserlogs: Chromium 48 bestanden, WebKit 47 bestanden, iPhone-WebKit-Emulation 47 bestanden. Die Tests verwenden synthetische Metadaten/Loopback-Fixtures, keine physische Station, Kamera oder KI-Inferenz.
- Ein älterer Gesamttest [#46188411319](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46188411319) auf dem vorherigen Head `250b0c1` schlug wegen abweichender BeeKeeper-Partner-Pins fehl (`657e5a6` gegenüber erwartetem `45f576e`; in einem Workflow fehlten Pins). Der nachfolgende Head `5e5b562` aktualisierte Pins und besteht die aktuellen vier Workflow-Gruppen. Der ältere Fehler bleibt als historischer, behobener Zwischenstand dokumentiert.

### KI, Rechte, Datenschutz und Deployment

- Der aktuelle Monitor-Gesamttest meldet `STATIC_STATUS=success`, aber `MODEL_STATUS=failure`, `TRAINING_STATUS=failure` und `ANNOTATIONS_STATUS=failure`; der Bericht endet mit **„Freigabestatus: GESPERRT – keine automatische Freigabe.“** Die Gesamttest-Jobausführung ist erfolgreich, weil diese fachlichen Sperren korrekt als nicht freigegebene Bereiche berichtet werden.
- Sechs Modellkandidaten bleiben `rights_and_runtime_pending`; keine freigegebenen Gewichte, kein freigegebener Realbild-Datensatz, keine geprüften Annotationen und kein unabhängiger Feld-Holdout. Keine 99-%-Erkennungsleistung nachgewiesen.
- Beide Repositories sind öffentlich; GitHub-Lizenzmetadaten sind `null`, Root-`LICENSE` fehlt (Dateiabruf 404). BeeKeeper `LICENSES.md` bezeichnet sich als vorläufiges Inventar. Keine ungeprüften Gewichte oder Trainingsbilder übernommen.
- Monitor meldet `has_pages=true`; `.github/workflows/pages.yml` ist Verify-only und enthält keinen Pages-Upload/Deploy-Schritt. Die tatsächliche Pages-Quelle ist über die verbundene GitHub-Schnittstelle nicht lesbar; ein bereits bestehendes branchbasiertes Deployment kann daher nicht ausgeschlossen werden. Kein Deployment ausgelöst.
- Impressum und Datenschutzhinweise enthalten Betreiber-/Kontakt-/Rechtsgrundlagen-Platzhalter. Beobachtungen liegen lokal in IndexedDB bzw. SQLite; JSON-Exporte können Fotos/GPS enthalten. Keine zusätzliche anwendungsseitige Verschlüsselung dokumentiert.

### Nächster sicherer Schritt

Eine Station geordnet stoppen, eine konsistente und geschützte Sicherung erstellen und ausschließlich diese Kopie mit `python -m camera.audit_outbox_origins --database <backup>` read-only prüfen. Danach alte Stationsclients kontrolliert testen. Erst dann PR #165 reviewen/integrieren und PR #379 auf den endgültigen BeeKeeper-Main-Stand umstellen. Keine Produktionsdatenbank manuell umetikettieren; keine privaten Fotos, GPS-Daten oder Secrets übertragen; keine öffentliche Veröffentlichung aktivieren.

---

## Historischer Audit-Snapshot – 28.11.2026, 20:40 CET (Prüfstand vor Dokumentations-PR)

- **Main-Revisionen vor diesem Dokumentations-PR:** Beekeeper-Monitor `10eac8a138d93d4d4d88f1d66e97f22a5e9259ec`; BeeKeeper3000 `c84a8fa029ca4c19521307cdcf8887df6d2468ae`. Der Monitor-Commit ist der tatsächliche aktuelle `main`-Stand; die vorherige Kopfzeile mit `5948c88` war nach dem Dokumentationscommit veraltet. Für Monitor `10eac8a` liefert die verfügbare Abfrage keine PR-getriggerten Runs und der kombinierte Status keine Checks; daraus wird **kein** grüner Post-Merge-/Push-CI-Status abgeleitet.
- **BeeKeeper3000 Main – verifizierte Post-Merge-CI:** Quality Gates [#46167572785](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46167572785) 4/4 Jobs, Network Tests [#46167572792](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46167572792) 3/3, CodeQL [#46167572805](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46167572805) 2/2 und Supply Chain [#46167572788](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46167572788) 5/5 erfolgreich. Die sechs Supply-Chain-Artefakte sind SBOM-/Vulnerability-Berichte und laufen am 05.12.2026 ab; keine Modelle, Trainingsbilder oder Feldaufnahmen. Die aktuelle Main-Revision `c84a8fa` enthält die integrierten Outbox-Pfad-/Symlink-/Sidecar- und exakten SQLite-Schemachecks aus PRs [#163](https://github.com/simonthomas-ai/BeeKeeper3000/pull/163) und [#164](https://github.com/simonthomas-ai/BeeKeeper3000/pull/164).
- **BeeKeeper PR #165 – Herkunftsquarantäne, weiterhin Draft:** Head `da642367fbfdd4a2ad96f252491451936e2b916e`, Basis `c84a8fa`; Vergleich bestätigt 4 Commits ahead / 0 behind. Fehlendes API-`origin` wird serverseitig `legacy_unverified`; Clients dürfen diesen reservierten Wert nicht setzen. Nur explizite Kamera-/manuelle Ereignisse werden weitergeleitet; lokale Medien bleiben `local_media_unverified`. Die Bridge überspringt nur schema-valide Legacy-Ereignisse mit exakt sieben erlaubten Feldern; Zusatzfelder wie Pfade/GPS, ungültige IDs oder falsche Typen stoppen den Cursor fail-closed. Die Outbox-Migration verweigert mehrdeutige Altzeilen und rollt atomar zurück. CI auf genau diesem Head: Quality Gates [#46175290267](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46175290267) 4/4, Network [#46175290278](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46175290278) 3/3, Bridge Security [#46175290315](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46175290315) Linux/Windows erfolgreich, Windows Launcher [#46175290276](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46175290276), Supply Chain [#46175290296](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46175290296) und CodeQL [#46175290300](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46175290300) erfolgreich. Die Bridge-Logs zeigen Linux 37/37 und Windows 37/37; alle sechs Artefaktlisten leer. `origin` bleibt clientgeliefertes Routing-Metadatum, keine kryptografische Producer-Attestierung. Draft bleibt bis zur realen Altstations-/Clientprüfung.
- **Monitor PR #379 – Cross-Repository-Prüfung, weiterhin Draft:** aktueller Head `2e549c0749252631605174dad98ee907dc567f01`, Basis Monitor-Main `10eac8a`; Vergleich bestätigt 6 Commits ahead / 0 behind. Der Partner ist unveränderlich auf BeeKeeper PR #165 `da642367` gepinnt. Gesamttest [#46178425220](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46178425220) 3/3 Jobs, Repository-Integration [#46178425180](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46178425180), Integration Contracts [#46178425201](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46178425201) (Python 3.12/3.13) und CodeQL [#46178425217](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46178425217) erfolgreich. Der E2E-Log enthält 14 Python-Tests und 37/37 Bridge-Tests; alle vier Artefaktlisten leer. Das sind synthetische Metadaten-/Loopback-Fixtures, keine physische Kamera, Station oder KI-Inferenz.
- **KI-/Trainingsfreigabe bleibt ausdrücklich gesperrt:** Der Monitor-E2E-Bericht meldet `SITE_STATUS=success` und `TAXONOMY_STATUS=success`, aber `MODEL_STATUS=failure`, `TRAINING_STATUS=failure`, `ANNOTATIONS_STATUS=failure`; der Bericht endet mit **„Freigabestatus: GESPERRT – keine automatische Freigabe.“** `models/candidates.json` enthält sechs externe Kandidaten mit `rights_and_runtime_pending`; keine Gewichte und kein freigegebener Realbild-Datensatz. Code-Level-Gates blockieren externe Modell-/Datensatz-Byte-Downloads. Keine 99-%-Erkennungsleistung nachgewiesen.
- **Deployment/Administration:** Monitor `.github/workflows/pages.yml` ist Verify-only und enthält keine Pages-Upload-/Deploy-Aktion. Die zuletzt verfügbare Repository-Metadatenprüfung meldete `has_pages=true`; die tatsächliche Pages-Quelle ist über die Verbindung nicht lesbar. Eine branchbasierte Veröffentlichung kann daher nicht ausgeschlossen werden. BeeKeeper Pages war zuletzt deaktiviert. Zuletzt dokumentiert: beide Main-Branches ohne Branch-Protection/Rulesets; Detailabfrage lieferte HTTP 403. Kein Deployment ausgelöst und keine Admin-Einstellung umgangen.
- **Lizenz/Datenschutz:** Beide Root-Dateien `LICENSE` liefern HTTP 404; BeeKeeper `LICENSES.md` bezeichnet sich als vorläufiges Inventar und hält die Gesamt-Rechtekette ausdrücklich offen. Repository-Lizenz/Quellcode-Lizenz allein klärt keine Rechte an konkreten Modellgewichten, Trainingsbildern oder Annotationen. Impressum und Datenschutzhinweise enthalten noch Betreiber-/Kontakt-/Rechtsgrundlagen-Platzhalter. Beobachtungen liegen lokal in IndexedDB bzw. SQLite; JSON-Exporte können Fotos/GPS enthalten. Keine zusätzliche App-Verschlüsselung dokumentiert; Geräte-/Volume-Verschlüsselung und getrennte Aufbewahrung/Löschung bleiben erforderlich.
- **Echte Einsatzbereitschaft:** Automatisierte Software-, Browser-, Bridge- und synthetische E2E-Prüfungen sind auf den genannten PR-Heads erfolgreich. Keine gestoppte reale Stationskopie, keine physische Raspberry-Pi-/Kameraabnahme, kein Dauer-/Wärme-/Stromtest und kein unabhängiger Feld-Holdout durchgeführt. KI, automatische Warnfreigabe und 99-%-Ziel bleiben nicht validiert.
- **Nächster sicherer Schritt:** Eine Station geordnet stoppen, eine konsistente und geschützte SQLite-Sicherung erstellen und ausschließlich diese Kopie mit `python -m camera.audit_outbox_origins --database <backup>` read-only prüfen. Danach alte Stationsclients kontrolliert testen. Erst dann PR #165 reviewen/integrieren und PR #379 auf den endgültigen BeeKeeper-Main-Stand umstellen. Keine Produktionsdatenbank manuell umetikettieren, keine privaten Bilder/GPS/Secrets übertragen, keine Modellgewichte herunterladen.


---

## Aktueller Audit-Snapshot – 28.11.2026 (nach Merge des read-only Outbox-Preflights)

- **Main-Stände:** Beekeeper-Monitor `48926a32198133f85b84810930625a8148f9cab2`; BeeKeeper3000 `7008025e96d65a4330ad699e96a0327ceee6ab48`. Monitor-Main: Gesamttest [#46136496997](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46136496997) 3/3 Jobs erfolgreich, CodeQL [#46136497039](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46136497039) und Download-Policy-Guard [#46136497052](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46136497052) erfolgreich. BeeKeeper-Main nach PR #162: Quality Gates [#46157417753](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46157417753) 4/4 Jobs, Network Tests [#46157417775](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46157417775) 3/3 Jobs, Supply Chain [#46157417741](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46157417741) 5/5 Jobs und CodeQL [#46157417742](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46157417742) 2/2 Analysen erfolgreich. Post-Merge-Quality-, Network- und CodeQL-Artefaktlisten leer.
- **BeeKeeper PR #162 – gemergt:** [PR #162](https://github.com/simonthomas-ai/BeeKeeper3000/pull/162) wurde nach vier vollständig erfolgreichen PR-Workflows per Squash als `7008025e96d65a4330ad699e96a0327ceee6ab48` in BeeKeeper-Main übernommen. Enthalten sind `camera/audit_outbox_origins.py`, Der Camera-Runtime-Job prüfte insgesamt 103 Tests; die Symlink-Regression `test_symlink_database_path_is_rejected` ist ausdrücklich `ok`. Der Auditor liest nur eine gestoppte, konsistente SQLite-Kopie mit `mode=ro&immutable=1`, weist nichtleere WAL-/Rollback-Journal-Sidecars und symbolische Linkpfade ab und gibt nur aggregierte Zähler aus. Keine IDs, Stationsnamen, Payloads oder Pfade; keine Migration, Reparatur oder Änderung der DB.
- **Post-Merge-Artefakte BeeKeeper:** Der Supply-Chain-Workflow erzeugte sechs erwartete SBOM-/Vulnerability-Report-Artefakte (u. a. Camera Runtime, NMEA, MeshCore und deklarierte Training-Requirements), mit Ablauf am 05.12.2026. `SUPPLY_CHAIN.md` beschreibt diese als Report-JSON, ohne Modelle, Datensätze, Bilder, Audio oder Standortdaten. Die anderen drei Post-Merge-Workflows erzeugten keine Artefakte. Das ist kein Deployment.
- **BeeKeeper PR #158 – Herkunftsquarantäne:** Draft-Head `22a3bf464f1c566acfae78899afcab2272323f5c`. Neue Kameraereignisse und Kamera-Outbox verlangen explizit `origin: "camera"`; lokale Medien erhalten `local_media_unverified`; fehlendes API-`origin` wird serverseitig zu `legacy_unverified`. Nur strukturell gültige Legacy-Ereignisse werden von der Bridge quarantänisiert und cursor-sicher übersprungen; beschädigte Legacy-Ereignisse stoppen den Cursor fail-closed. Mehrdeutige alte Outbox-Zeilen blockieren den Start, ohne den gespeicherten Payload zu ändern. Alle sechs PR-Workflows [Quality Gates #46152453955](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46152453955), [Network #46152454071](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46152454071), [Bridge Security #46152454006](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46152454006), [Windows Launcher #46152453964](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46152453964), [Supply Chain #46152454005](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46152454005) und [CodeQL #46152453875](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46152453875) sind erfolgreich; alle sechs Artefaktlisten leer. `origin` bleibt clientgeliefertes Routing-Metadatum, keine kryptografische Producer-Attestierung. PR #158 bleibt Draft bis zur Prüfung installierter Altstationen und externer Clients.
- **Monitor PR #378 – Cross-Repository-Vertrag:** Draft-Head `f00f86e5818acfebefd3834f3f201540a3a838a4`, pinnt BeeKeeper PR #158 exakt auf `22a3bf4`. Der Integrationstest prüft zusätzlich: gültiges `legacy_unverified` bleibt nicht weiterleitbar und wird als Quarantänefall erkannt; ein beschädigter Legacy-Eintrag wird nicht akzeptiert. Gesamttest [#46156716845](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46156716845), CodeQL [#46156716829](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46156716829), Integration Contracts [#46156716822](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46156716822) und Repository-Integration [#46156716828](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46156716828) alle erfolgreich; alle vier Artefaktlisten leer.
- **Monitor PR #377 – Audit-Dokumentation:** aktueller Head `9a15804d5a31e9844c7e63af11c0ec93e9c29ddd`. Gesamttest [#46157594311](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46157594311) und CodeQL [#46157594365](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46157594365) beide erfolgreich; alle drei Gesamttest-Jobs und beide CodeQL-Analysen erfolgreich, beide Artefaktlisten leer. PR bleibt Draft.
- **Offene Integration:** BeeKeeper PR #158 bleibt nicht gemergt, bis eine lokale, gestoppte und gesicherte Stationskopie mit dem neuen Preflight geprüft und Altstationen/Clients praktisch getestet wurden. Vor Upgrade auf dem Backup ausführen: `python -m camera.audit_outbox_origins --database /pfad/zur/sicherung/outbox.sqlite3`. Exitcode 2 bedeutet manuelle Prüfung/Upgrade-Stopp; Exitcode 3 bedeutet keine Aussage zur Upgradefähigkeit. `STRUCTURALLY_COMPATIBLE_NOT_AUTHENTICATED` ist keine Geräte- oder Herkunftsbestätigung.
- **Deployment/Administration:** GitHub-Metadaten bestätigen Monitor `has_pages=true`, BeeKeeper `has_pages=false`; beide Ruleset-Abfragen liefern `[]`. Die Branch-Protection-Detail-API liefert HTTP 403; keine Schutzregeländerung und kein Umgehen der Berechtigungsgrenze. Die Pages-Quellkonfiguration ist über die Verbindung nicht lesbar. Monitor `.github/workflows/pages.yml` ist Verify-only; `private-pwa.yml` staged nur auf einem ephemeren Runner. BeeKeeper hat Pages deaktiviert. Kein Deployment ausgelöst.
- **Historische Artefakte:** Zehn zuvor identifizierte öffentliche Monitor-Artefakte wurden in dieser Runde nicht vollständig erneut auf Existenz/Löschung geprüft; der historische Artefakt-Listenendpunkt war nicht verfügbar. Die abgefragten aktuellen PR-Läufe erzeugten keine Artefakte. Manuelle Bereinigung bleibt offen.
- **Lizenz/Modelle:** Beide Repository-Metadaten melden `license=null`; beide Root-`LICENSE`-Abrufe liefern HTTP 404. BeeKeeper `PROVENANCE.md` dokumentiert geerbten GPL-3.0-or-later-Code, während `SUPPLY_CHAIN.md` auf unvollständigen übernommenen Quellbestand und fehlende Gesamt-Rechteklärung hinweist; daraus folgt keine pauschale Lizenzfreigabe. Monitor `models/candidates.json`: sechs externe Kandidaten, alle `rights_and_runtime_pending`; keine Gewichte und kein freigegebener Realbild-Datensatz. BeeKeeper-Klassifikatorvertrag `[1,7]` (Multi-Label-Logits) und Monitor-Forschungsdecoder `[1,9,8400]` (Detektionsausgabe mit fünf Klassen) sind unterschiedliche Aufgaben; ein produktiv validierter Adapter fehlt. Keine Modellaktivierung.
- **Datenschutz/Recht:** `datenschutz.html` und `impressum.html` enthalten Betreiber-/Kontakt-/Rechtsgrundlagen-Platzhalter. Browser-IndexedDB und lokale SQLite-Daten sind nicht zusätzlich durch die App verschlüsselt; JSON-Exporte können Fotos und GPS enthalten. Hosting-Protokolle, Aufbewahrung und tatsächliche Pages-Quelle sind nicht abschließend verifiziert. Keine privaten Kamera-/Audiodaten, GPS-Koordinaten oder Secrets übertragen.
- **Einsatzbereitschaft:** Automatisierte Software-/Browser-/Bridge-Prüfungen sind grün; physische Raspberry-Pi-/Kameraabnahme, Dauerbetrieb, Wärme-/Strommessung und unabhängiger Feld-Holdout wurden nicht durchgeführt. Trainingsbasis, geprüfte Annotationen und unabhängige Erkennungsmetriken fehlen; 99-%-Erkennung und Feldreife sind nicht nachgewiesen. Nur beaufsichtigter No-AI-Pilot bleibt als begrenzter Testpfad vorgesehen.


---

## Aktueller Audit-Snapshot – 28.11.2026, 13:17 CET (nach Outbox-Validierung und erneuter Cross-Repo-Prüfung)

- **Beekeeper-Monitor main:** \`48926a32198133f85b84810930625a8148f9cab2\`; **BeeKeeper3000 main:** \`928e3262a15d3d70a69cc893dbc04280455fa16b\`. In dieser Runde kein Main-Merge und keine Deployment-Änderung.
- **BeeKeeper PR #158 Draft-Head:** \`e8c02b8d1b4a29b7659b179648a64bd7e42d42cf\`. Die Kamera-Outbox validiert jetzt vor Enqueue und Legacy-Migration vollständige Metadaten: Event-ID, Stations-ID, ISO-8601-Zeitstempel mit Zeitzone, Artlabel, Konfidenz 0..1 und boolesches Beuteflag. Ungültige Legacy-Zeilen werden fail-closed abgewiesen; der Test bestätigt, dass der gespeicherte Datensatz unverändert bleibt.
- **BeeKeeper PR #158 CI:** Quality Gates [#46143340786](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46143340786) – alle 4 Jobs erfolgreich; Linux und Windows je 97 Kamera-/Sicherheitstests. Network Tests [#46143340795](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46143340795) – alle 3 Jobs erfolgreich, 123 Python-Tests. Bridge Security [#46143340869](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46143340869) – Linux/Windows erfolgreich. Supply Chain/SBOM [#46143340844](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46143340844) – 5 Jobs erfolgreich. CodeQL [#46143340787](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46143340787) – Python und JavaScript/TypeScript erfolgreich. Alle fünf Artefaktlisten sind leer.
- **Monitor PR #373 Draft-Head:** \`893c56ca8e306ca856815f68c51837921382dab4\`; alle Partner-Pins in den drei betroffenen Dateien zeigen jetzt exakt auf BeeKeeper PR #158 Head \`e8c02b8\`. Ein-Klick-Gesamttest [#46143540484](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46143540484) – 3 Jobs erfolgreich; CodeQL [#46143540453](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46143540453), Integration Contracts [#46143540496](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46143540496) und Repository-Integration [#46143540517](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46143540517) erfolgreich. Alle vier Artefaktlisten sind leer.
- **Monitor Main nach PR #376:** Post-Merge-Gesamttest [#46136496997](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46136496997) – alle 3 Jobs erfolgreich; CodeQL [#46136497039](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46136497039) und Download-Policy-Guard [#46136497052](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46136497052) erfolgreich. Die Artefaktlisten dieser drei Läufe sind leer.
- **KI-/Trainingsfreigabe:** Der Main-Gesamttestlog bestätigt \`STATIC\`, \`BROWSER\`, \`WEBKIT\`, \`IPHONE\`, \`IMPORTTESTS\` und \`SITE\` als erfolgreich, aber \`MODEL_STATUS\`, \`TRAINING_STATUS\` und \`ANNOTATIONS_STATUS\` als \`failure\`. Es fehlen \`datasets/beekeeper/\` und \`training/reviewed-annotations.json\`; Freigabestatus bleibt gesperrt. Keine Gewichte oder Trainingsbilder übernommen.
- **BeeKeeper PR #139:** Dependabot-Update OpenCV 5.1.0.95 bleibt offen. Alle fünf Workflows auf Head \`c8e527350399fe99dd85be04e779df4deb4eceee\` sind erfolgreich, einschließlich ARM64-Runner [#46142610659](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46142610659). Der ARM64-Lauf installiert ausschließlich veröffentlichte Binär-Wheels und führt 25 Kamera-/Adaptertests aus; er zertifiziert keine Raspberry-Pi-Treiber, CSI/USB-Hardware, Thermik, Stromverbrauch oder Feldzuverlässigkeit. Deshalb kein Merge ohne Hardwareabnahme.
- **Origin-Grenze:** \`origin\` ist weiterhin ein clientgeliefertes Routing-Metadatum, keine kryptografische Producer-Attestierung. Der PR bleibt Draft, bis Altstationen/externe Clients kontrolliert und physisch kompatibel geprüft wurden.
- **Deployment/Administration:** Repository-Metadaten vom 28.11.2026 bestätigen Monitor \`has_pages=true\` und BeeKeeper3000 \`has_pages=false\`. Die Pages-Quelle und der live ausgelieferte Inhalt sind nicht verfügbar; \`pages.yml\` ist Verify-only und \`private-pwa.yml\` staged nur auf einem ephemeren Runner. Kein Deployment ausgelöst. Die Branch-Abfragen für beide \`main\`-Zweige melden \`protected=false\`, \`required_status_checks.enforcement_level=off\` und keine erforderlichen Checks. Der Branch-Protection-Unterpfad liefert HTTP 403; die verbundene GitHub-Schnittstelle bietet keine Schreibaktion. Nicht umgangen.
- **Historische Artefakte:** Die aktuellen Läufe oben erzeugten keine Artefakte. Die zehn früher identifizierten historischen öffentlichen Artefakte wurden in dieser Runde nicht vollständig erneut auf Existenz oder Löschung geprüft; manuelle Kontrolle bleibt offen.
- **Lizenz/Datenschutz:** Beide Repository-Metadaten melden \`license=null\`; Root-\`LICENSE\` liefert in beiden Repositories HTTP 404. Modell-/Datensatzrechte bleiben artefakt- und per-Bild-seitig unvollständig. IndexedDB/SQLite haben keine zusätzliche anwendungsseitige Verschlüsselung; Betreiber-/Impressums-/Datenschutzangaben sind noch zu bestätigen.
- Keine privaten Kamera-/Audiodaten, GPS-Koordinaten oder Secrets übertragen; keine ungeprüften Modelle/Daten übernommen; kein Modell aktiviert und keine öffentliche Veröffentlichung ausgelöst.

---

## Aktueller Audit-Snapshot – 28.11.2026, 12:36 CET (nach Merge PR #376)

- **Beekeeper-Monitor main:** `48926a32198133f85b84810930625a8148f9cab2` (PR [#376](https://github.com/simonthomas-ai/Beekeeper-Monitor/pull/376) gemergt). Die externen Hornet3000- und Zenodo-Dataset-Downloads sind im Code standardmäßig gesperrt; der zugehörige Workflow führt nur synthetische Policy-Tests aus. Der Varroa-Gewichtsdownload bleibt ebenfalls code-seitig deaktiviert.
- **Post-Merge-CI Monitor:** Gesamttest [#46136496997](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46136496997) – alle 3 Jobs erfolgreich; CodeQL [#46136497039](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46136497039) – Python und JavaScript/TypeScript erfolgreich; Download-Policy-Guard [#46136497052](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46136497052) erfolgreich. Die Artefaktliste des Gesamttestlaufs ist leer.
- **Log-Befund desselben Gesamttests:** Software-/Browser-/Import-/PWA-Gates `STATIC`, `ALERTTESTS`, `BROWSER`, `WEBKIT`, `IPHONE`, `IMPORTTESTS` und `SITE` stehen auf `success`. KI-Inventur, Training und Annotationen stehen ausdrücklich auf `failure`. Das Log nennt fehlendes `datasets/beekeeper/` und fehlendes `training/reviewed-annotations.json`; der Bericht lautet `Freigabestatus: GESPERRT`. Der grüne Workflow ist damit kein KI- oder Feldfreigabenachweis.
- **BeeKeeper3000 main:** `928e3262a15d3d70a69cc893dbc04280455fa16b`. Quality Gates [#46119238140](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46119238140) und CodeQL [#46119238110](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46119238110) erfolgreich.
- **Offene Integrationen:** BeeKeeper PR [#158](https://github.com/simonthomas-ai/BeeKeeper3000/pull/158) bleibt Draft (aktueller Head `001e9e12622b0633df6c77063872b7bc4e87e838`). Zusätzlich prüft `adapters/test_local_media.py`, dass lokale Bild-/Videoereignisse `origin=camera` tragen. Auf diesem Head sind alle fünf PR-Workflows erfolgreich: Quality Gates [#46141821984](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46141821984), CodeQL [#46141821954](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46141821954), Supply Chain/SBOM [#46141822004](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46141822004), Network Tests [#46141821968](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46141821968) und Bridge Security [#46141822035](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46141822035). Neue Kamera-Producer erhalten explizit `origin=camera`, manuelle Mobile-Exporte `origin=manual_observation`; alte Events ohne Herkunft werden als `legacy_unverified` gespeichert und von der Bridge nicht als Kameraereignisse weitergeleitet. Die in den Repositories vorhandenen Producerpfade sind durch Code-/Tests abgedeckt; installierte Altstationen und externe Clients sind nicht physisch geprüft. Deshalb kein Merge. Monitor PR [#373](https://github.com/simonthomas-ai/Beekeeper-Monitor/pull/373) bleibt Draft und pinnt genau diesen BeeKeeper-Head. Seine vier Prüfungen auf Head `16d3fd660b08506c05d5aa8e627a4a943ab22352` sind erfolgreich: Gesamttest [#46141938114](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46141938114), CodeQL [#46141938113](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46141938113), Integration Contracts [#46141938152](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46141938152), Repository-Integration [#46141938186](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46141938186). Monitor PR [#374](https://github.com/simonthomas-ai/Beekeeper-Monitor/pull/374) ist gemergt.
- **Branch-Schutz:** Die aktuellen `main`-Branch-Antworten melden in beiden Repositories `protected=false`. Die verbundene GitHub-Identität hat laut Repository-Metadaten Admin-Berechtigung; die verfügbare Connector-Schnittstelle bietet hier jedoch nur den Lesezugriff, keine Branch-Protection-Schreibaktion. In BeeKeeper3000 existiert `scripts/Set-VespaGuardBranchProtection.ps1` mit Dry-Run und explizitem `-Apply`; es wurde nicht ausgeführt.
- **Pages/Deployment:** Der letzte bekannte Repository-Metadatenbefund für Monitor war `has_pages=true`. Die tatsächliche Pages-Quelle und der live ausgelieferte Inhalt sind mit der verfügbaren Verbindung nicht verifizierbar. `.github/workflows/pages.yml` ist Verify-only ohne Deploy-Schritt. Kein Deployment wurde ausgelöst; Pages darf nicht als deaktiviert angenommen werden.
- **Actions-Artefakte:** Der aktuelle Gesamttestlauf erzeugte keine Artefakte. Zehn historische öffentliche Artefakte wurden in früheren Audits identifiziert; ihre aktuelle vollständige Existenz bzw. Löschung konnte in dieser Runde nicht erneut nachgewiesen werden. Manuelle Kontrolle/Bereinigung bleibt offen.
- **Lizenz/Daten:** In beiden Repositories fehlt eine Root-`LICENSE`; Repository-Metadaten melden `license=null`. Die externen Modellkandidaten bleiben rechtlich/technisch gesperrt; keine Gewichte und kein vollständiger freigegebener Realbild-Datensatz im Main-Baum. Die per-Bild-Rechtekette und die Gesamt-Rechtekette sind nicht abgeschlossen.
- **Datenschutz/Betrieb:** IndexedDB und SQLite haben keine zusätzliche anwendungsseitige Verschlüsselung; Backups benötigen verschlüsselte Datenträger und geprüfte Wiederherstellung. Betreiber-/Impressums-/Datenschutzangaben bleiben zu bestätigen. Eine physische Stationsabnahme, unabhängiger Feld-Holdout und belastbare Fehlalarm-/Missraten fehlen. Die angestrebten 99 % Erkennungsqualität sind nicht nachgewiesen.
- Keine privaten Kamera-/Audiodaten, GPS-Koordinaten oder Secrets übertragen; keine ungeprüften Modelle/Daten übernommen; kein Modell aktiviert und keine öffentliche Veröffentlichung ausgelöst.

---

## Aktueller Audit-Snapshot – 28.11.2026 (nach Merge und Post-Merge-Prüfung)

- Beekeeper-Monitor `main`: enthält die nach PRs #371/#372 aktualisierten Integrations- und PWA-Sicherheitsänderungen sowie diesen Audit-Snapshot. Die Partner-Pin-Änderung wurde mit PR [#371](https://github.com/simonthomas-ai/Beekeeper-Monitor/pull/371) als `e536abc4893b903bf1866af5529f03ffaec6874d` gemergt; beide Cross-Repository-Workflows und der Pin-Regressionstest verwenden jetzt unveränderlich BeeKeeper3000 `f6c1af1768cf9d69338b233ce1f864cc3da82798`.
- PR [#372](https://github.com/simonthomas-ai/Beekeeper-Monitor/pull/372) wurde als `832b52235009e15e708eb5f38fcd5442de17afe9` gemergt. `.github/workflows/private-pwa.yml` staged nur auf dem ephemeren Runner; kein `actions/upload-artifact`, kein Pages-Upload und kein Deploy-Schritt.
- Post-Merge-Ein-Klick-Gesamttest [#46116753132](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46116753132): alle drei Jobs erfolgreich. Repository-Integration [#46116472484](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46116472484) nach Pin-Merge erfolgreich. CodeQL [#46116753119](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46116753119): Python und JavaScript/TypeScript erfolgreich. Die Artefaktlisten dieser aktuellen Gesamttest-/CodeQL-Läufe und der Repository-Integration sind leer.
- Der CC0-Quellenlauf [#46115595268](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46115595268) wurde inzwischen erfolgreich abgeschlossen; seine Artefaktliste ist leer. Die anschließende Publikationskontrolle [#46116467604](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46116467604) war ebenfalls erfolgreich; auch deren Artefaktliste ist leer. Das ist Quellenrecherche, keine Trainingsfreigabe.
- BeeKeeper3000 `main`: `f6c1af1768cf9d69338b233ce1f864cc3da82798`; Post-Merge-Quality-Gates [#46108043041](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46108043041) mit vier erfolgreichen Jobs und CodeQL [#46108043029](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46108043029) mit beiden erfolgreichen Analysen.
- Der aktuelle Monitor-Gesamttest meldet Softwareprüfungen erfolgreich, aber `TRAINING_STATUS: failure` und `ANNOTATIONS_STATUS: failure`. Das Log nennt fehlendes `datasets/beekeeper/` und fehlendes `training/reviewed-annotations.json`; der Bericht lautet weiterhin **Freigabestatus: GESPERRT**.
- Die beiden Merges änderten keine Pages-Einstellungen und lösten kein Deployment aus. `.github/workflows/pages.yml` ist Verify-only ohne Upload-/Deploy-Aktion. Die Repository-Pages-Einstellungen und tatsächliche Veröffentlichungsquelle sind über die verfügbare Verbindung nicht lesbar; ein früherer Metadatenbefund meldete `has_pages=true`. Manuelle Kontrolle unter Settings → Pages bleibt erforderlich.
- Zehn historische öffentliche Monitor-Artefakte wurden in früheren Audits identifiziert. Ihre aktuelle Existenz/Löschung ist über die verfügbaren run-bezogenen Abfragen nicht vollständig verifizierbar. PR #372 löscht keine Altartefakte; manuelle Kontrolle und Löschung bleiben erforderlich.
- Beide `main`-Branches melden `protected=false`; die Branch-Protection-Verwaltung ist über die verbundene Integration blockiert. In beiden Repositories fehlt eine Root-Datei `LICENSE`; die Gesamt-Rechtekette bleibt offen.
- Der Monitor-Modellkatalog enthält sechs externe Kandidaten mit `rights_and_runtime_pending`; im BeeKeeper3000-Checkout ist kein freigegebenes ONNX-/PT-Gewicht vorhanden. Kein vollständiger Realbild-Datensatz, kein unabhängiger Feld-Holdout und keine gemessene Erkennungsqualität. Keine KI- oder Produktfreigabe.
- BeeKeeper3000 PR [#158](https://github.com/simonthomas-ai/BeeKeeper3000/pull/158) bleibt Draft: `origin` ist im aktuellen Main noch optional und client-geliefert, keine kryptografische Producer-Attestierung. Eine striktere Pflicht darf erst nach Kompatibilitätsprüfung aller Produzenten übernommen werden.
- Eine physische Stations-/Kameraabnahme wurde in dieser Runde nicht ausgeführt. Keine privaten Feldaufnahmen, GPS-Daten, Secrets oder Produktionsdaten übertragen; kein Modell aktiviert und keine öffentliche Website veröffentlicht.

---# VespaGuard – Audit-Snapshots

## Aktueller Audit-Snapshot – 28.11.2026 (nach Merge BeeKeeper3000 PR #159 und finaler Monitor-PR-CI)

- Beekeeper-Monitor `main`: `30d7d98bd0c855737534ef2e35bd17f9afb9f642`; dessen aktiver Cross-Repository-Pin ist weiterhin BeeKeeper3000 `6adf0235c0f321eb42f57bd5966b46e1e400bcec`. Monitor-PR [#371](https://github.com/simonthomas-ai/Beekeeper-Monitor/pull/371), finaler Head `7a863d910e279b8575c940b0fe2c8170b1a27979`, aktualisiert beide Workflows und den Pin-Test auf BeeKeeper3000 `f6c1af1768cf9d69338b233ce1f864cc3da82798`. Gesamttest [#46108280898](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46108280898), Repository-Integration [#46108280906](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46108280906), Integration Contracts [#46108280904](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46108280904) und CodeQL [#46108280919](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46108280919) jeweils `completed/success`; alle vier Artefaktlisten sind leer. PR #371 bleibt Draft und ungemergt, bis die Pages-Quelle geklärt ist.
- BeeKeeper3000 `main`: `f6c1af1768cf9d69338b233ce1f864cc3da82798`, PR [#159](https://github.com/simonthomas-ai/BeeKeeper3000/pull/159) gemergt als `f6c1af1`. PR-Quality-Gates [#46105777705](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46105777705) und CodeQL [#46105777713](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46105777713) waren erfolgreich; Mobile-PWA 20/20, Bridge 35/35, Windows-Kamera-Runtime 91, lokale Medienadapter 25 und NMEA 15 Tests bestanden. Post-Merge-Quality-Gates [#46108043041](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46108043041), alle vier Jobs erfolgreich, und CodeQL [#46108043029](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46108043029), beide Analysen erfolgreich; beide Artefaktlisten leer.
- BeeKeeper-PR [#158](https://github.com/simonthomas-ai/BeeKeeper3000/pull/158) bleibt Draft wegen offener Client-Kompatibilitätsprüfung. `origin` ist client-geliefertes Routing-Metadatum, keine kryptografische Producer-Attestierung; der aktuelle Main-Stand behält die Legacy-Kompatibilität.
- Monitor-PRs [#369](https://github.com/simonthomas-ai/Beekeeper-Monitor/pull/369) und [#370](https://github.com/simonthomas-ai/Beekeeper-Monitor/pull/370) bleiben Draft. Monitor meldet `has_pages=true`; die tatsächliche Pages-Quelle konnte administrativ nicht verifiziert werden. BeeKeeper3000 meldet `has_pages=false`. Kein Deployment wurde ausgelöst.
- Zehn historische öffentliche Monitor-Artefakte sind weiterhin vorhanden (`expired=false`): IDs `15108851881`, `15107897872`, `15058597151`, `15058522636`, `15108012720`, `15124542124`, `15118529028`, `15115678841`, `15115577897`, `15137419854`. Die Inhalte wurden nicht heruntergeladen. Die verbundene GitHub-Schnittstelle bietet keine Löschaktion; manuelle Bereinigung bleibt erforderlich.
- Beide Repository-Metadaten melden `license=null`; Root-`LICENSE` fehlt. `LICENSES.md`/Provenienzunterlagen ersetzen keine per-Datei-Rechtekette. Modellgewichte und Trainingsbilder sind nicht pauschal freigegeben.
- Alle acht BeeKeeper-Fähigkeiten bleiben `enabled=false`, `model=null`, `not_validated`; sechs Monitor-Kandidaten bleiben `rights_and_runtime_pending`. Der Gesamttest meldet weiterhin fehlendes `datasets/beekeeper/` und fehlendes `training/reviewed-annotations.json`; 23 Freigabepunkte offen, kein unabhängiger Feld-Holdout und keine gemessene Erkennungsqualität.
- Freigegeben bleibt ausschließlich der beaufsichtigte lokale No-AI-Pilot. Eine physische Stations-/Kameraabnahme wurde in dieser Runde nicht ausgeführt. IndexedDB-/SQLite-Daten und Backups haben keine zusätzliche anwendungsseitige Verschlüsselung. Keine sensiblen Daten übertragen, kein Modell aktiviert, keine öffentliche Veröffentlichung ausgelöst.

---

## Vorheriger Audit-Snapshot – 28.11.2026 (nach BeeKeeper3000 PR #157)

- Beekeeper-Monitor `main`: `30d7d98bd0c855737534ef2e35bd17f9afb9f642`. Monitor-PR [#371](https://github.com/simonthomas-ai/Beekeeper-Monitor/pull/371) aktualisiert beide Cross-Repository-Workflows und den Pin-Regressionstest auf BeeKeeper3000-Commit `513854f77c75bf10197821e8338b034e35d7e78c`. Die CI auf genau diesem finalen PR-Pin ist inzwischen erfolgreich: Gesamttest [#46100850800](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46100850800) (3 Jobs), Repository-Integration [#46100850796](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46100850796) und CodeQL [#46100850855](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46100850855) (Python und JavaScript/TypeScript). Die drei PR-Läufe erzeugten keine Artefakte. PR #371 bleibt wegen `has_pages=true` und der nicht administrativ verifizierten Pages-Quelle offen.
- BeeKeeper3000 `main`: `513854f77c75bf10197821e8338b034e35d7e78c`. PR #155 prüft JPEG/PNG/WebP-Header vor `createImageBitmap` (8 MiB/16 MP); PR #157 scannt JPEG-Header bis SOS/EOI und alle WebP-RIFF-Chunks, sodass MPF-Mehrbild-JPEGs und ANIM/ANMF-Chunks auch bei inkonsistenten Flags abgewiesen werden. Die dekodierte Bitmap wird vor Canvas-Allokation erneut geprüft. HEIC/HEIF muss lokal als JPEG gespeichert werden.
- PR #157 Quality Gates [#46100523961](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46100523961) und CodeQL [#46100524036](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46100524036): erfolgreich. 19 Mobile-PWA-Tests, 35 Bridge-Tests, 91 Windows-Kamera-Runtime-Tests und 91 Kamera-Runtime-Sicherheitstests bestanden. Post-Merge-Quality-Gates [#46100650692](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46100650692) und CodeQL [#46100650785](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46100650785): alle Jobs erfolgreich; keine Artefakte. PR #156 war docs-only; seine Post-Merge-Prüfungen #46100180839/#46100180855 waren ebenfalls erfolgreich.
- Monitor-Gesamttests melden weiterhin `TRAINING: failure` und `ANNOTATIONS: failure`: `datasets/beekeeper/` und `training/reviewed-annotations.json` fehlen. `KI-STATUS: BLOCKIERT`; keine Gewichte, kein Feld-Holdout, keine unabhängige Erkennungsqualität.
- Monitor-PR #369 und #370 bleiben offen; #370 ergänzt Bestätigung und Platzhalterprüfung vor dem öffentlichen PWA-Artefakt-Upload. PR #371 bleibt wegen `has_pages=true` und nicht verifizierter Pages-Quelle offen. BeeKeeper3000 meldet `has_pages=false`. Kein Deployment wurde ausgelöst.
- Zehn historische öffentliche Actions-Artefakte sind weiterhin vorhanden; IDs: `15108851881`, `15107897872`, `15058597151`, `15058522636`, `15108012720`, `15124542124`, `15118529028`, `15115678841`, `15115577897`, `15137419854`. Inhalte wurden nicht heruntergeladen. Die verbundene GitHub-Schnittstelle bietet keine Löschaktion; manuelle Bereinigung bleibt erforderlich.
- Beide `main`-Branches melden `protected=false`; Ruleset-Abfragen sind leer. Beide Repository-Metadaten melden `license=null`; Root-`LICENSE` fehlt. Sechs Monitor-Modellkandidaten bleiben `rights_and_runtime_pending`; acht BeeKeeper-Fähigkeiten bleiben deaktiviert.
- Freigegeben bleibt nur der beaufsichtigte lokale No-AI-Pilot. Eine physische Stations-/Kameraabnahme wurde in dieser Runde nicht ausgeführt. Keine sensiblen Daten übertragen, kein Modell aktiviert, keine öffentliche Veröffentlichung ausgelöst.

---

## Vorheriger Audit-Snapshot – 28.11.2026, 02:38 CET

- Beekeeper-Monitor `main`: `30d7d98bd0c855737534ef2e35bd17f9afb9f642`; Post-Merge-Gesamttest #46072797565, Repository-Integration #46072797587 und CodeQL #46072797613: alle `completed/success`.
- BeeKeeper3000 `main`: `c38d28c35707e99bec1c0d6298b0ada6bd268063`; PR #154 enthält eine Grenze von 16 Megapixeln für dekodierte PWA-Bilder vor Canvas-Allokation. Post-Merge-Quality-Gates #46089987214 und CodeQL #46089987156: `completed/success`.
- Integrationslücke: Monitor-`main` pinnt noch den älteren BeeKeeper3000-Commit `6adf0235c0f321eb42f57bd5966b46e1e400bcec`. Der separate Branch `fix/update-beekeeper-partner-pin-20261128` aktualisiert beide Workflows, den Pin-Regressionstest und die Integrationsdokumentation auf `c38d28c35707e99bec1c0d6298b0ada6bd268063`; erst nach dessen CI und Merge wird der Pin auf `main` wirksam.
- Monitor-PR #369 und #370 sind offen. PR #370 hat vollständige erfolgreiche PR-CI; er bleibt wegen `has_pages=true` und nicht verifizierter Pages-Quelle ungemergt. Kein Pages- oder PWA-Preview-Workflow wurde gestartet.
- Beide `main`-Branches melden `protected=false`; die Ruleset-Abfragen liefern leere Listen. Administrative Branch-Schutz- und Pages-Einstellungen sind über die verfügbare Schnittstelle nicht änderbar.
- Trainingsstatus bleibt `BLOCKIERT`: `datasets/beekeeper/` und `training/reviewed-annotations.json` fehlen; keine freigegebenen Gewichte, kein unabhängiger Feld-Holdout und keine gemessene Erkennungsqualität. Software-CI ist keine KI-Freigabe.
- Keine Trainingsdaten, Fotos, GPS-Daten, Zugangsdaten oder privaten Feldinformationen wurden übertragen. Keine öffentlichen Deployments oder Modellaktivierungen wurden ausgelöst.

---

## Geprüfte Hauptzweige
- Beekeeper-Monitor-Ausgangsstand für dieses Pin-Update: `43faa3722c86475d3db22086e58edeaff7f5c82e`.
- BeeKeeper3000 `main`: `6adf0235c0f321eb42f57bd5966b46e1e400bcec`.
- Beide Repository-Metadaten melden `license=null`; in den Root-Verzeichnissen wurde keine Datei `LICENSE` gefunden.
- Die PWA exportiert manuelle Sichtungen jetzt mit `origin=manual_observation`; Bridge und Monitor-Vertrag unterscheiden sie von `camera_detection`. Die Warnregeln schließen manuelle Berichte aus.

## Post-Merge-CI am aktuellen Monitor-Hauptzweig
- [Ein-Klick-Gesamttest #46029786446](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46029786446): completed/success; alle drei Jobs erfolgreich. Bridge-Integration und Field-Dataset-Export gegen den gepinnten BeeKeeper3000-Stand waren erfolgreich. Der Browser-Artefakt-Schritt wurde übersprungen; die Artefaktliste dieses Laufs ist leer.
- [CodeQL #46029786447](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46029786447): completed/success.
- Der Gesamttest-Log zeigt ausdrücklich `TRAINING: failure` und `ANNOTATIONS: failure`: `datasets/beekeeper` und `training/reviewed-annotations.json` fehlen. Die Freigabezeile lautet `KI-STATUS: BLOCKIERT`. Die erfolgreiche Modellkatalogprüfung (`MODEL: success`) ist keine Prüfung realer Gewichte oder Inferenz.
- Der Bericht zählt 23 offene Freigabepunkte. Die iPhone-WebKit-Prüfung ist eine Browser-Emulation, kein aktueller physischer iPhone-Test.

## BeeKeeper3000 – aktueller Hauptzweig
- [Quality Gates #46022027042](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46022027042): completed/success; Python-/Sicherheitstests, Kamera-Runtime, Windows-Kompatibilität und Monitor-Bridge erfolgreich.
- [Network Tests #46022026797](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46022026797), [Supply Chain / SBOM #46022026815](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46022026815) und [CodeQL #46022026701](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46022026701): jeweils completed/success.
- `camera/model-capabilities.json`: alle acht Fähigkeiten bleiben `enabled=false`, `model=null`, `status=not_validated`. Die beiden eingetragenen externen Kandidaten `hornet3000` und `waspinator` bleiben `rights_and_runtime_pending`.
- Im Monitor-Katalog stehen sechs Kandidaten; alle sind ebenfalls `rights_and_runtime_pending`. Die getrennten Inventare sind keine Freigabe und werden nicht vereinheitlicht, solange Rechte und Schnittstellen ungeklärt sind.

## Deployment, Datenschutz und Governance
- Monitor-Repository-Metadaten melden `has_pages=true`; `.github/workflows/pages.yml` enthält auf `main` nur einen manuellen Verify-only-Job ohne Upload- oder Deploy-Aktion. Die tatsächliche Live-Erreichbarkeit bzw. Pages-Quelle konnte mit den verfügbaren Lese-Endpunkten nicht bestätigt werden. In diesem Audit wurde kein Deployment ausgelöst.
- `impressum.html` und `datenschutz.html` enthalten weiterhin Betreiber-/Kontakt-Platzhalter und erklären die Angaben ausdrücklich als unvollständig. Keine öffentliche Produktivfreigabe.
- Beide `main`-Branches melden `protected=false`; die Branch-Protection-Statuschecks sind `off`. Die vorhandene PowerShell-Konfigurationshilfe kann lokal mit administrativem GitHub-Zugriff ausgeführt werden; die verbundene Schnittstelle stellt hier keine Schreibaktion für Branch Protection bereit.
- Die manuelle PWA-Vorschau ist als öffentliches Actions-Artefakt gekennzeichnet, wird nur per `workflow_dispatch` gestartet und hat eine Aufbewahrung von einem Tag. Sie ist kein privates Artefakt und kein Deployment.
- Lokale IndexedDB-/SQLite-Daten und Backups besitzen keine zusätzliche anwendungsseitige Verschlüsselung. Exportierte Medien/GPS-Daten sind daher wie sensible Daten zu behandeln.

## Rechte und KI-Freigabe
- Der Lizenz-Audit vom 27.11.2026 dokumentiert fehlende per-Bild-Rechte-/Provenienzketten und ungeklärte Weitergaberechte für die externen Modellkandidaten. Kein Modell und kein fremder Datensatz wurde in dieser Runde importiert oder aktiviert.
- Eine Root-Projektlizenz fehlt weiterhin. `LICENSES.md` bzw. Drittanbieterhinweise ersetzen keine eindeutige Gesamtprojektlizenz.
- Keine belastbare Precision-/Recall-/Fehlalarmrate, kein unabhängiger Feld-Holdout und keine 99-%-Validierung nachgewiesen.

## Feldstatus und nächster Schritt
- Freigegeben ist ausschließlich der beaufsichtigte lokale No-AI-Pilot gemäß [Feldtestfreigabe](https://github.com/simonthomas-ai/BeeKeeper3000/blob/main/docs/FIELDTEST-START-RELEASE-2026-11-27.md).
- Nächste reale Prüfung: auf dem Stationsgerät `scripts/station_doctor.py --no-model` gemäß [No-AI-Anleitung](https://github.com/simonthomas-ai/BeeKeeper3000/blob/main/docs/NO-MODEL-FIELDTEST.md) ausführen; optional anschließend den dokumentierten Einzelbild-Verbindungstest. Keine Fotos/GPS/Secrets hochladen.
- Dieser Snapshot belegt weder eine physische Hardwareabnahme noch KI-, DSGVO-, Rechts- oder Produktivfreigabe.

---

# Nachtrag nach Monitor PR #353 – 27.11.2026, 10:13 UTC

- Monitor PR [#353](https://github.com/simonthomas-ai/Beekeeper-Monitor/pull/353) wurde als reiner Dokumentations-Merge integriert: `ba5bfcadbf98ec65403411566df11a121e8e9ac6`. Der funktionale Audit-Stand blieb `f95d74df845aed0e944f9ae5e7d13cc57dbcfeb1`; BeeKeeper3000 `main` blieb `cd47c57220e5c63069d4c14413c7c37eb652e80c`.
- Post-Merge auf dem tatsächlichen Monitor-Commit `ba5bfcad`: [Gesamttest #45979951650](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45979951650), [Repository-Integration #45979951796](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45979951796) und [CodeQL #45979951623](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45979951623) jeweils completed/success. Der Gesamttest enthält drei erfolgreiche Jobs (Gesamttest, Field-Dataset-Export, Bridge-Integration); die Artefaktliste ist leer.
- Der Gesamttest-Log bestätigt `STATIC`, `ALERTTESTS`, `BROWSER`, `WEBKIT`, `IPHONE`, `MODEL`, `IMPORTTESTS`, `TAXONOMY` und `SITE` als erfolgreich. `TRAINING` und `ANNOTATIONS` bleiben absichtlich `failure`, weil `datasets/beekeeper` und `training/reviewed-annotations.json` fehlen; der Bericht nennt deshalb weiterhin `KI-STATUS: BLOCKIERT`. `MODEL: success` prüft nur den Modellkatalog, keine Inferenz.
- BeeKeeper3000 `cd47c572`: Post-Merge-Quality-Gates #45977595084, Windows-Station #45977594875, CodeQL #45977595120, Network-Tests #45977594906 und Supply-Chain/SBOM #45977594966 jeweils completed/success.
- PR #353 änderte weder Code noch Modell, Datensatz, Runtime-Einstellung oder Deployment. Keine privaten Feld-Daten wurden verwendet.

---

# Nachtrag nach BeeKeeper3000 PR #141 und Monitor PR #352 – 27.11.2026, 10:03 UTC

- Geprüfter funktionaler Monitor-Stand: `f95d74df845aed0e944f9ae5e7d13cc57dbcfeb1`; danach folgte der reine Dokumentations-Merge PR #353 (`ba5bfcadbf98ec65403411566df11a121e8e9ac6`). BeeKeeper3000 `main`: `cd47c57220e5c63069d4c14413c7c37eb652e80c`.
- BeeKeeper3000 PR [#141](https://github.com/simonthomas-ai/BeeKeeper3000/pull/141) wurde als `cd47c572` gemergt. Die Kamera-Runtime weist Detektoren ohne Modellmanifest ab; experimentelle lokale Medieninferenz verlangt `--shadow` und verwirft alle Detektionen ohne Outbox-Schreibzugriff. Post-Merge-Quality-Gates #45977595084, Windows-Station #45977594875, CodeQL #45977595120, Network-Tests #45977594906 und Supply-Chain/SBOM #45977594966 bestanden.
- Monitor PR [#352](https://github.com/simonthomas-ai/Beekeeper-Monitor/pull/352) wurde als `f95d74df` gemergt. Die Cross-Repository-Workflows und der Pin-Regressionstest verwenden nun unveränderlich BeeKeeper3000 `cd47c572`. PR-Gesamttest #45977836538, Bridge-Integration #45977836489 und CodeQL #45977836575 bestanden. Die Bridge-Logs bestätigen den exakten Partner-SHA; der Field-Dataset-Export nutzt ausschließlich synthetische Fixtures.
- Der Gesamttest meldet weiterhin `MODEL: success`, aber `TRAINING: failure`, `ANNOTATIONS: failure` und `KI-STATUS: BLOCKIERT`: `datasets/beekeeper` und `training/reviewed-annotations.json` fehlen. Keine echte Modellinferenz oder Feldfreigabe.
- Beide Repositories enthalten im aktuellen Git-Baum keine Modellgewichte oder Trainingsdatensätze. Alle acht BeeKeeper3000-Fähigkeiten bleiben `enabled: false`, `model: null`, `status: not_validated`.
- Deployment: Monitor-Metadaten melden weiterhin `has_pages=true`; `.github/workflows/pages.yml` ist nur ein manueller Verify-only-Workflow ohne Upload-/Deploy-Aktion. Eine ältere Live-Seite ist nicht verifiziert. Kein Deployment ausgelöst.
- Administration: Beide `main`-Branches melden `protected=false`; beide Ruleset-Listen sind leer. Branch-Protection-Read liefert HTTP 403, und die verbundene Schnittstelle bietet keine Schreibaktion. Manuelle Absicherung bleibt erforderlich.
- Rechte: Beide Repository-Metadaten melden `license=null`; Root-`LICENSE` fehlt. Externe Modell-/Datensatzkandidaten bleiben rechtlich gesperrt. `independently_validated` im Manifest ist eine Betreiberangabe, kein vom Runtime-Code unabhängiger Nachweis der Modellgüte oder Rechtslage.
- Historische öffentliche Artefakte sind weiterhin aktiv: neun Monitor-Artefakte (fünf alte `vespaguard-private-pwa`, zwei Reviewqueues, zwei CC0-Artefakte) und der 658-Byte-Waspinator-Prüfbericht. Zusätzlich ist die korrekt benannte PWA-Vorschau `15137419854` öffentlich und beabsichtigt; sie ist kein Pages-Deployment. Die Altartefakte wurden nicht heruntergeladen und müssen manuell gelöscht werden; die verbundene Schnittstelle bietet keine Löschaktion. Siehe Issues [#308](https://github.com/simonthomas-ai/Beekeeper-Monitor/issues/308), [#312](https://github.com/simonthomas-ai/Beekeeper-Monitor/issues/312), [#318](https://github.com/simonthomas-ai/Beekeeper-Monitor/issues/318).
- Datenschutz: SQLite/IndexedDB und lokale Backups besitzen keine zusätzliche anwendungsseitige Verschlüsselung. Der neue Annotation-Validator blockiert direkte Namen/E-Mail/URLs und GPS-/Kontaktfelder, ersetzt aber keine Verschlüsselung oder Authentisierung.

Aktuelle Integrationskarte: [docs/VESPAGUARD-INTEGRATION.md](docs/VESPAGUARD-INTEGRATION.md). Offene Admin-/Artefaktmaßnahmen bleiben in den verlinkten Issues dokumentiert.

---

# Nachtrag nach Monitor PR #347 – 27.11.2026

- PR [#347](https://github.com/simonthomas-ai/Beekeeper-Monitor/pull/347) wurde nach grüner PR-CI gemergt: `8af15ed58eda2291bc829c0ae41439bf9059837c`.
- Post-Merge [Gesamttest #45955382463](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45955382463) und [CodeQL #45955382510](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45955382510) erfolgreich; Bridge- und Field-Dataset-Export-Jobs ebenfalls erfolgreich.
- PR-Prüfungen auf Head `559726f6`: Gesamttest #45955135107, CodeQL #45955135114 und CC0-Artefaktpolitik #45955135086 erfolgreich.
- `.github/workflows/pages.yml` enthält auf `main` nur noch einen manuellen lokalen `verify-only`-Job; keine Pages-Konfigurations-, Upload- oder Deploy-Aktion. Die Repository-Einstellung bleibt `has_pages=true`; eine ältere Live-Seite ist nicht verifiziert und wird durch den Merge nicht abgeschaltet.
- [KI-Trainingsbereitschaft #45955382639](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45955382639) und [Echtdatenprüfung #45955382404](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45955382404) formal erfolgreich, aber ihre Logs melden weiterhin fehlendes `datasets/beekeeper` und fehlende fachlich geprüfte Annotationen. Kein Training, keine Modellfreigabe.
- [CC0-Kandidatenprüfung #45955382442](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45955382442) war bei der letzten Abfrage noch in Bearbeitung; Artefaktliste leer. Originalbildbytes werden im temporären Runner mit einem `if: always()`-Cleanup entfernt; die Recherche ist keine Trainingsfreigabe.

---

# Audit-Snapshot – 27.11.2026, 07:40 CET (vor Monitor PR #347)

## Tatsächlich geprüfte Hauptzweige
- Beekeeper-Monitor `main`: `50347b96fa3ffed82fe16db2de37cfc06b4558b7` (PR #346; Cross-Repository-Pin aktualisiert).
- BeeKeeper3000 `main`: `c064465ace278d307fd6e58761dd14c9a93b1be1` (PR #137; acht Modellfähigkeiten im deaktivierten Inventar).
- Beide Repositories sind öffentlich. Monitor-Metadaten melden `has_pages=true`; BeeKeeper3000 meldet `has_pages=false`.

## CI und tatsächliche Job-Logs
**Beekeeper-Monitor, Commit `50347b96`:**
- [Ein-Klick-Gesamttest #45948664807](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45948664807): completed / success; alle drei Jobs (Gesamttest, Field-Dataset-Export gegen BeeKeeper-Validator, Bridge-Integration) erfolgreich.
- [Repository-Integration #45948664809](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45948664809): completed / success.
- [CodeQL #45948664827](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45948664827): completed / success.
- Der Gesamttest erzeugte 0 Actions-Artefakte. Der Browser-Artefakt-Schritt war `skipped`.
- Die Logdatei zeigt weiterhin `TRAINING: failure`, `ANNOTATIONS: failure`, `KI-STATUS: BLOCKIERT`. `datasets/beekeeper` und `training/reviewed-annotations.json` fehlen. Diese Forschungsfreigaben sind absichtlich keine Software-CI-Erfolgskriterien.

**BeeKeeper3000, Commit `c064465a`:**
- [Quality Gates #45948000414](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/45948000414): success; Linux- und Windows-Kameratests, lokale Medien-/NMEA-Adapter und Bridge-Tests erfolgreich.
- [CodeQL #45948000431](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/45948000431): success.
- [Supply Chain / SBOM #45948000336](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/45948000336): success; sechs öffentliche SBOM-/Vulnerability-Artefakte erzeugt.
- [Network Reference Tests #45948000330](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/45948000330): success.
- Die Vulnerability-Logs melden für die geprüften optionalen Python-/Kamera-Abhängigkeitsgruppen „No known vulnerabilities found“. pip-audit weist zusätzlich auf nicht vollständig hash-gepinnte Requirements hin; dies ist eine Supply-Chain-Verbesserungsmöglichkeit, kein gemeldeter CVE.

## Öffentlich verfügbare historische Actions-Artefakte
Neun historische Monitor-Artefakte plus ein BeeKeeper3000-Bericht (zehn insgesamt) wurden einzeln über die jeweiligen Run-Artefaktlisten geprüft; alle meldeten `expired=false`. Inhalte wurden nicht heruntergeladen:
- PWA-Vorschauen: `15124542124`, `15118529028`, `15115678841`, `15115577897`, `15108012720` (je 65.655 B; Ablauf 03.12.2026).
- Reviewqueues: `15108851881` (89.737 B) und `15107897872` (163.198 B; Ablauf 10.12.2026).
- CC0-Lauf: `15058597151` (161.230.685 B Originalbilder) und `15058522636` (169.351 B Prüfliste; Ablauf 09.12.2026).
- BeeKeeper3000: `15151838571` (658 B Waspinator-SHA-256-Prüfbericht; Ablauf 26.12.2026).
- Die Artefaktliste des aktuellen Monitor-Gesamttests ist leer. Die historischen Dateien müssen weiterhin manuell gelöscht und anschließend per API als abwesend bestätigt werden; keine Löschaktion ist im verbundenen Werkzeug verfügbar.

## Deployment, Branch-Schutz und Datenschutz
- Monitor-Repository-API: `has_pages=true`; BeeKeeper3000: `has_pages=false`.
- Monitor `main` und BeeKeeper3000 `main` melden beide `protected=false`; beide Ruleset-Listen sind leer.
- Die Pages-Repository-Einstellung ist unabhängig vom Workflow. Ob eine ältere Website derzeit erreichbar ist, wurde nicht verifiziert.
- Dieser Prüfzweig ersetzt den Pages-Deploy-Workflow durch einen manuellen lokalen `verify-only`-Staging-Job ohne Pages-Konfigurations-, Upload- oder Deploy-Aktion. Der PR und seine CI stehen noch aus; die Änderung ist nicht gemergt und schaltet eine bereits veröffentlichte Website nicht ab.
- Root-`LICENSE` fehlt in beiden Repositories. Das BeeKeeper3000-Lizenzinventar ist ausdrücklich vorläufig.
- SQLite und IndexedDB besitzen keine zusätzliche anwendungsseitige Verschlüsselung. Backup-ACLs sind keine Verschlüsselung.

## Modelle, Datensätze und Feldreife
- BeeKeeper3000 `camera/model-capabilities.json`: acht Fähigkeiten mit `status=not_validated`, `enabled=false`, `model=null`. Die zwei Hornissenkandidaten sind `rights_and_runtime_pending`.
- Die sechs Monitor-Kandidaten plus Waspinator sind rechtlich/technisch nicht freigegeben. Keine Modellgewichte in den geprüften Git-Bäumen.
- Die Lizenzdatei `docs/MODEL-DATASET-LICENSE-AUDIT-2026-11-27.md` dokumentiert GPL-3.0, AGPL-3.0, CC BY-NC-SA 4.0 und die offenen per-Bild-/Gewichterechte. Quellcode-Lizenz ist keine automatische Gewichts-/Datensatzfreigabe.
- Keine unabhängigen Holdout-Metriken, keine belegten 99 % Erkennung, keine echte Kamera-Inferenz und keine Hardware-/Feldabnahme.

**Release-/Feldstatus: BLOCKIERT.** Keine privaten Bienenstanddaten, Fotos, GPS-Koordinaten oder Zugangsdaten übertragen. Keine unfreigegebenen Modellgewichte ausgeführt oder trainiert. Kein öffentliches Deployment ausgelöst.

## Nächste Schritte
1. PR zur Entfernung des Pages-Publish-Pfads vollständig testen und nur nach grüner PR-CI mergen.
2. Historische öffentliche Artefakte manuell löschen und Abwesenheit verifizieren.
3. Pages-Einstellung administrativ deaktivieren/unpublishen und beide Hauptzweige schützen.
4. Root-Lizenzen, Bild-/Gewichtsrechte und vollständige Provenienz klären.
5. Lokale Datenbank-/Backup-Verschlüsselung und Restore auf echter Hardware prüfen.
6. Erst mit rechtlich freigegebenen Bildern und unabhängigen Annotationen Modelladapter und Feldvalidierung beginnen.

---

# Aktueller Prüfstand – 27.11.2026 (Audit nach BeeKeeper3000 PR #137)

## Geprüfte Hauptzweige und Integration
- Beekeeper-Monitor `main` zu Auditbeginn: `0edfb0eec3afdb63d59f3f65ae8d8ed7f81c9538` (Status-/Dokumentationscommit; funktionale Basis davor `972e690f88dab4f66d8594c524b0c70a56dfd54b`).
- BeeKeeper3000 `main`: `c064465ace278d307fd6e58761dd14c9a93b1be1` (PR #137 gemergt).
- PR #137 ergänzt `camera/model-capabilities.json` und `camera/test_model_capabilities.py`. Acht Fähigkeiten sind `not_validated`, `enabled=false`, `model=null`; beide Kandidaten bleiben `rights_and_runtime_pending`.
- Diese Monitor-Änderung aktualisiert beide Cross-Repository-Checkouts und den Pin-Regressionstest auf den geprüften BeeKeeper3000-Commit `c064465ace278d307fd6e58761dd14c9a93b1be1`. Die neue Monitor-Integration muss nach dem Merge separat laufen.
- Der veraltete BeeKeeper3000 Draft PR #110 wurde als durch PR #137 ersetzt geschlossen.

## Verifizierte CI auf den tatsächlichen Commits

**Beekeeper-Monitor – `0edfb0e`:**
- [Ein-Klick-Gesamttest #45945860511](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45945860511): completed / success. Logs: Static, Warnregeln, Chromium, Safari WebKit, iPhone-WebKit-Emulation, Import-/Rechteprüfungen, Taxonomie, lokaler PWA-Vertrag und Modellkatalogprüfung erfolgreich.
- [CodeQL #45945860571](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45945860571): completed / success.
- Im Gesamttest fehlen weiterhin `datasets/beekeeper` und `training/reviewed-annotations.json`; `TRAINING: failure`, `ANNOTATIONS: failure`, `KI-STATUS: BLOCKIERT`. `MODEL: success` prüft nur den Katalog, nicht Inferenz oder Modellqualität.
- Der letzte abgeschlossene Cross-Repository-Lauf vor PR #137 war #45945232360 und verwendete noch den vorherigen Bee-Pin `f61a54e9`; die neue Revision wird mit dieser Änderung erst nach dem Monitor-Merge geprüft.

**BeeKeeper3000 – `c064465ace278d307fd6e58761dd14c9a93b1be1`:**
- [Quality Gates #45948000414](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/45948000414): completed / success; Linux- und Windows-Kameratests, Bridge, Python-Sicherheitstests und NMEA-Tests erfolgreich.
- [CodeQL #45948000431](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/45948000431): completed / success.
- [Supply Chain / SBOM #45948000336](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/45948000336): completed / success.
- [Network Reference Tests #45948000330](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/45948000330): completed / success.
- Der neue Regressionstest `test_inventory_cannot_enable_inference` lief in Linux und Windows erfolgreich. Die PR-Läufe #45947857772, #45947857806, #45947857764 und #45947857690 waren ebenfalls erfolgreich.

## Datenschutz und öffentliche Actions-Artefakte
- Der aktuelle Monitor-Gesamttest #45945860511 hat **0 Artefakte** erzeugt.
- Historische öffentliche Artefakte weiterhin per Run-API bestätigt: Originalbildarchiv `15058597151` (161.230.685 B, Ablauf 09.12.2026), CC0-Prüfliste `15058522636` (169.351 B, Ablauf 09.12.2026), PWA-Vorschau `15108012720` (65.655 B, Ablauf 03.12.2026) und Waspinator-Prüfbericht `15151838571` (658 B, Ablauf 26.12.2026). Alle meldeten `expired=false`; Inhalte wurden nicht heruntergeladen.
- BeeKeeper3000-SBOM-Lauf #45944675934 veröffentlichte sechs SBOM-/Audit-Artefakte. Das sind öffentliche Abhängigkeitsberichte, keine Bild- oder Modelldaten.
- Die historische PWA-Datei heißt irreführend `vespaguard-private-pwa`; das Repo ist öffentlich und das Artefakt damit öffentlich lesbar. Laut Workflow handelt es sich um statische App-Dateien ohne Benutzerfotos, GPS, Secrets oder Gewichte. Löschung alter Artefakte bleibt manuell erforderlich; kein Delete-Werkzeug verfügbar.

## Deployment, Branch-Schutz und Rechte
- Monitor-Repository-Metadaten melden `has_pages=true`; BeeKeeper3000 meldet `has_pages=false`.
- Monitor `.github/workflows/pages.yml` ist `workflow_dispatch`-only und der Deploy-Job steht auf `if: false`. Kein Deployment wurde ausgelöst. Die aktuelle veröffentlichte Pages-Konfiguration und eine ältere Live-Seite sind nicht verifiziert.
- Beide `main`-Branches melden `protected=false`; Ruleset-Listen sind leer. Der Branch-Protection-Endpunkt antwortet für die verbundene Integration mit HTTP 403. Es gibt keine verfügbare Schreibaktion; keine Umgehung versucht.
- Root-`LICENSE` fehlt in beiden Repositories. BeeKeeper3000s `LICENSES.md` ist ein vorläufiges Inventar, keine Gesamtfreigabe.

## Modelle, Datensätze und Feldreife
- Sechs Monitor-Modellkandidaten plus Waspinator bleiben deaktiviert und rechtlich/technisch ungeklärt. In beiden Git-Bäumen sind keine Modellgewichte eingecheckt.
- Projekt-/Quelllizenzen (u. a. GPL-3.0, AGPL-3.0 und CC BY-NC-SA 4.0) sind keine automatische Freigabe der Gewichte oder Trainingsbilder. Per-Bild-Provenienz und Ableitungs-/Weitergaberechte sind nicht vollständig nachgewiesen.
- IndexedDB und SQLite sind nicht zusätzlich anwendungsseitig verschlüsselt. Backup-ACLs ersetzen keine Verschlüsselung oder Restore-Abnahme.
- Keine unabhängigen Holdout-Metriken, keine belegten 99 % Erkennung und keine Hardware-/Feldabnahme. Kamera-/Mikrofonvorschau und Softwaretests sind keine aktive, validierte KI.

**Release-/Feldstatus: BLOCKIERT.** Keine privaten Bienenstanddaten, Fotos, GPS-Koordinaten oder Zugangsdaten übertragen. Keine unfreigegebenen Modellgewichte ausgeführt oder trainiert. Kein öffentliches Deployment ausgelöst.

## Nächste Schritte
1. Post-Merge-Cross-Repository- und Gesamttest nach dem neuen Monitor-Pin abwarten.
2. Historische öffentliche Artefakte manuell löschen und per API die Abwesenheit bestätigen.
3. Pages-Einstellung und Branch Protection/RULESET administrativ prüfen.
4. Rechtekette der Bilder/Modelle, Root-Lizenzen und Datenschutz-/Betreiberfreigaben klären.
5. Erst danach echte Trainingsdaten, unabhängige Annotationen, getrennte Hornissen-/Varroa-Adapter und Feldvalidierung angehen.

---

# Historischer Snapshot – 27.11.2026 (vor PR #338; durch den aktuellen Prüfstand oben ersetzt)

## Hauptzweige und integrierte Änderungen
- Beekeeper-Monitor: Basisstand `b8491b8ed25d5ab7c8028a5d52cc5e760c6fbac1`; PR #336 (öffentliche Testartefakte) und PR #337 (Windows-Backup-ACL-Prüfung) sind gemergt.
- BeeKeeper3000: `c59e1a143f96ac81b91156fba5b645294c7129da`; PR #132 und #133 sind gemergt. PR #133 pinnt den Monitor-Backup-ACL-Vertrag für Linux-Stationstests. Source-Journal-, Kamera-Outbox- und Monitor-Backups prüfen POSIX-Rechte bzw. Windows-NTFS-ACLs vor dem Schreiben. Der Windows-Runner prüft StateRoot, BackupRoot, Staging und den veröffentlichten Backup-Satz.
- Die Monitor-Cross-Repository-Workflows und der Pin-Regressionstest werden in diesem Stand auf genau `c59e1a143f96ac81b91156fba5b645294c7129da` aktualisiert.

## Verifizierte Post-Merge-CI
**Beekeeper-Monitor**
- [Gesamttest #45925964000](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45925964000): completed / success; Browser, Safari WebKit, iPhone-WebKit-Emulation, Bridge und Field-Dataset-Export gegen den BeeKeeper-Validator bestanden.
- [CodeQL #45925964049](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45925964049): success.
- [Repository-Integration #45925963998](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45925963998): success.
- [Integration Contracts #45925964016](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45925964016): success.
- Die KI-Freigabe bleibt ausdrücklich blockiert: `datasets/beekeeper` fehlt; Trainingsdaten und fachlich geprüfte Annotationen melden `failure`. Der Gesamttest unterscheidet diese Sperre korrekt von Software-CI.

**BeeKeeper3000**
- [Quality Gates #45926170647](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/45926170647): success.
- [Windows Station #45926170682](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/45926170682): success; synthetischer Backup-/Restore-Durchlauf für Source, Monitor und Kamera sowie Ablehnung einer für BUILTIN Users freigegebenen Ablage.
- [Supply Chain / SBOM #45926170707](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/45926170707): success.
- [Network Reference Tests #45926170594](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/45926170594): success.
- [CodeQL #45926170602](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/45926170602): success.

Die ACL-Prüfungen sind **keine Verschlüsselung**. BitLocker/LUKS/FileVault, Schlüsselverwaltung, Backup-Aufbewahrung und ein Wiederherstellungstest auf echter Stationshardware bleiben erforderlich. IndexedDB und die lokalen SQLite-Daten sind nicht zusätzlich anwendungsseitig verschlüsselt.

## Release-, Lizenz- und Feldgrenzen
- Beide Root-`LICENSE`-Dateien fehlen; BeeKeeper3000 `LICENSES.md` ist ein vorläufiges Inventar, keine Gesamtfreigabe.
- Sechs Modellkandidaten stehen weiterhin auf `rights_and_runtime_pending`; im Repository-Baum liegen keine Modellgewichte. Keine KI-Inferenz, kein Training und keine 99-%-Erkennungsleistung sind freigegeben oder nachgewiesen.
- `pages.yml` bleibt mit `if: false` gesperrt. PWA-Vorschauen sind manuell ausgelöste, öffentlich lesbare Actions-Artefakte mit einem Tag Aufbewahrung; es wurde kein Pages-Deployment ausgelöst.
- Historische öffentliche Artefakte bleiben offen: fünf bekannte alte PWA-Artefakte, vier Review-/CC0-Artefakte und 20 PWA-Artefakte in historischen Stichproben bestätigt (exakte Gesamtzahl nicht enumeriert). Das Originalbild-Artefakt `15058597151` umfasst 161.230.685 Bytes. Keine Inhalte heruntergeladen; keine Löschaktion verfügbar.
- Beide `main`-Branches sind laut Branch-API ungeschützt; Ruleset-Listen sind leer. Branch Protection und Pages-Repository-Einstellung können mit den verbundenen Schreibaktionen nicht administrativ geändert werden.

## Nächste Schritte
1. Die neun konkret dokumentierten historischen PWA-/Review-/CC0-Artefakte manuell über GitHub Actions löschen und ihre Abwesenheit per API bestätigen; danach die übrige Historie vollständig inventarisieren.
2. Branch Protection/Rulesets und Pages-Einstellungen administrativ absichern.
3. Root-Lizenzen sowie Rechtekette der Modellgewichte und Trainingsbilder klären.
4. Lokale Datenbank-/Backup-Verschlüsselung, Löschabläufe und Wiederherstellung auf echter Hardware prüfen.
5. Erst nach freigegebenen Bildern und unabhängigen Annotationen Modelladapter und Feldvalidierung beginnen.

Keine privaten Bienenstanddaten, Fotos, GPS-Koordinaten oder Zugangsdaten übertragen. Keine unfreigegebenen Modellgewichte geladen oder aktiviert. Kein öffentliches Deployment ausgelöst.

---

# Historischer Prüfstand – 27.11.2026, 01:45 CET

Dieser Nachtrag basiert auf den aktuell abgefragten Hauptzweigen, Workflow-Jobs und Logs. Ältere Status-Snapshots weiter unten sind Historie und dürfen nicht als heutige Commit-/Freigabeaussage gelesen werden.

## Hauptzweige

- **Beekeeper-Monitor `main`:** `67c1dbbdf5ab1dccfc698c2d1ea932835162007`.
- **BeeKeeper3000 `main`:** `4676649d3d248f5b950ac1eaef7673bbd1af9f26`.
- Der Monitor pinnt BeeKeeper3000 unveränderlich auf genau diesen Partner-Commit.

## Tatsächlich geprüfte CI-Läufe

**Beekeeper-Monitor, Commit `67c1dbbdf5ab1dccfc698c2d1ea932835162007`:**
- [Ein-Klick-Gesamttest #45914218498](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45914218498): completed / success; alle drei Jobs (Gesamttest, Feld-Dataset-Export gegen BeeKeeper-Validator, BeeKeeper-Bridge-Integration) erfolgreich.
- [Repository-Integration #45914218238](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45914218238): completed / success.
- [CodeQL #45914218129](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45914218129): completed / success.
- Im Gesamttest bestanden Chromium, Safari/WebKit, iPhone-WebKit-Emulation, Node-/Python-Unit-Tests, PWA-Verträge, ZIP-Export-Roundtrip, Partner-Validator, Bridge-Replay und SQLite-Neustart.

**BeeKeeper3000, Commit `4676649d3d248f5b950ac1eaef7673bbd1af9f26`:**
- [Quality Gates #45907665077](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/45907665077): success.
- [Supply Chain / SBOM #45907665052](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/45907665052): success.
- [Windows-Station #45907665022](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/45907665022): success.
- [CodeQL #45907664994](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/45907664994): success.

## KI-Datenstatus aus dem tatsächlichen Monitor-Log

Der Software-Gesamttest ist grün; die KI-Datenfreigabe ist es nicht:
- Trainingsinventur: train 0 Bilder/0 Labels, val 0/0, test 0/0.
- `datasets/beekeeper/provenance.jsonl` fehlt.
- `training/train.py --validate-only` bricht mit `FileNotFoundError` ab: Dataset-Verzeichnis fehlt.
- `training/reviewed-annotations.json` fehlt; der Annotationsschritt meldet ausdrücklich BLOCKIERT.
- Der Laufbericht enthält `Echte Trainingsdaten: failure`, `Fachlich geprüfte Annotationen: failure` und `KI-STATUS: BLOCKIERT`. Diese Forschungs-/Freigabeschritte sind absichtlich keine Software-CI-Erfolgskriterien.

Es gibt sechs Modellkandidaten; alle stehen auf `rights_and_runtime_pending`. Keine freigegebenen Gewichte, kein rechtlich freigegebener Trainingsbestand, kein unabhängiger Holdout und keine gemessenen Precision-/Recall-/Fehlalarmraten. Die Modellverträge Klassifikation `[1,7]` und Detektion `[1,9,8400]` sind unterschiedliche Aufgaben; ein produktiv validierter Adapter fehlt. 99-%-Erkennung und Feldreife sind nicht nachgewiesen. PR [BeeKeeper3000 #110](https://github.com/simonthomas-ai/BeeKeeper3000/pull/110) bleibt Draft.

## Sicherheit, Datenschutz und Deployment

- Beide `main`-Branches melden über die Branch-API `protected=false`; beide Repository-Ruleset-Listen sind leer. Der Branch-Protection-Endpunkt selbst lieferte für diese Integration 403; Änderungen an Schutzregeln sind über die verfügbaren Aktionen nicht möglich.
- Beide Root-Dateien `LICENSE` fehlen (Contents-API 404). BeeKeeper3000 `LICENSES.md` bezeichnet sich ausdrücklich als vorläufiges Inventar und nicht als vollständige Release-Freigabe.
- `.github/workflows/pages.yml` ist `workflow_dispatch`-only; der Deploy-Job ist mit `if: false` gesperrt. In dieser Prüfung wurde kein Pages-Deployment ausgelöst. Die repositoryweite Pages-Einstellung konnte über den verfügbaren Fetch-Endpunkt nicht gelesen werden; daher wird sie hier nicht als deaktiviert oder aktiv bestätigt.
- Die Monitor-CI lud bei diesem Lauf noch ein öffentlich lesbares Actions-Artefakt `gesamttest-berichte` hoch: ID `15161278670`, 1.267 Bytes, Aufbewahrung ein Tag. Der Workflow enthielt dafür bisher `if: always()` und lief bei Push/PR. Diese Änderung macht den Upload nur noch nach ausdrücklichem `workflow_dispatch`; bis zum Merge gilt auf `main` noch die bisherige Regel.
- Zusätzlich waren Browser-/WebKit-Fehlertraces (manuell, nur bei Fehler) und die wöchentliche autonome Projektsteuerung (14 Tage) als öffentliche Artefakte konfiguriert. Diese PR setzt für Browser/WebKit ein Tag Aufbewahrung und begrenzt den autonomen Trace-Upload auf manuelles `workflow_dispatch` mit einem Tag; bis zum Merge gelten die bisherigen Workflow-Regeln.
- Historisch wurden 20 unterschiedliche PWA-Artefakte über mehrere Läufe einzeln bestätigt; die exakte aktive Gesamtzahl ist nicht vollständig enumeriert. Darunter befindet sich ein Originalbild-Artefakt mit rund 161 MB. Die Artefakte wurden nicht heruntergeladen oder gelöscht; die verfügbare GitHub-Aktion stellt keine Löschoperation bereit.
- Browser-IndexedDB und lokale SQLite-Daten sind nicht zusätzlich anwendungsseitig im Ruhezustand verschlüsselt. JSON-Backups können Fotos und GPS enthalten; Sicherungen benötigen Geräte-/Datenträgerverschlüsselung und restriktive Zugriffsrechte.
- Keine privaten Bienenstanddaten, Fotos, GPS-Koordinaten oder Zugangsdaten wurden übertragen. Keine Modellgewichte ausgeführt oder trainiert. Kein öffentliches Deployment ausgelöst.

## Noch offen

1. PR und CI-Prüfung dieser Änderung abschließen; öffentliche CI-Berichte nur nach manueller Auslösung erzeugen.
2. Historische öffentliche Actions-Artefakte über GitHub-Administration löschen und anschließend die Artefaktliste erneut prüfen.
3. Branch Protection/Rulesets und Pages-Einstellungen administrativ absichern.
4. Vollständige Rechtekette, Root-Lizenzen und Provenienz für Modelle und Bilder klären.
5. Lokale Datenbank-/Backup-Verschlüsselung und Löschabläufe auf echten Geräten testen.
6. Erst mit freigegebenen Bildern und unabhängigen Annotationen Modelladapter, Holdout-Metriken und Feldvalidierung beginnen.

**Freigabestatus: GESPERRT.** Software-CI-Erfolg ist kein Nachweis einer validierten KI, DSGVO-Freigabe oder Einsatzreife.
---

# Nachtrag 27.11.2026 – Partner-Pin auf aktuellen BeeKeeper3000-Hauptzweig

Ausgangsstand vor dieser Änderung: Beekeeper-Monitor `main` `afd13599528c4c7ded72df9babc35dcd844026d0`; BeeKeeper3000 `main` `4676649d3d248f5b950ac1eaef7673bbd1af9f26`. Der bisherige Cross-Repository-Pin `77bd1c012af502afa42b9a79bf9eff0deda37032` lag vier Commits hinter BeeKeeper3000. Der Commitvergleich umfasste vier Commits/sechs Dateien; Bridge-, Source-API-, Kamera-Manifest- und Datensatzvalidator-Schnittstellen blieben unverändert. Die Partner-Hauptzweigprüfungen (Quality Gates, CodeQL, SBOM, Windows-Station) waren erfolgreich. PR #334 aktualisiert beide Monitor-Workflows, den Pin-Regressionstest und die Integrationsdokumentation auf den aktuellen unveränderlichen Partnerstand. Keine Gewichte, Trainingsdaten oder privaten Daten wurden übernommen; kein Deployment ausgelöst.

---

# Korrektur – finaler Stand nach PR #330, 27.11.2026 00:00 CET

Die darunter archivierten Snapshots enthalten frühere PR-Zustände. Für den aktuellen Repository-Stand gilt:

- **Beekeeper-Monitor main:** `d674e625289d5b90524b1c786e787d5767e77952`.
- **BeeKeeper3000 main:** `4676649d3d248f5b950ac1eaef7673bbd1af9f26`.
- Monitor [PR #328](https://github.com/simonthomas-ai/Beekeeper-Monitor/pull/328) ist inzwischen gemergt (Statusdokumentation).
- Monitor [PR #329](https://github.com/simonthomas-ai/Beekeeper-Monitor/pull/329) ist gemergt: explizite Token-Berechtigungen auf Workflow-/Job-Ebene, kein `write-all`.
- Monitor [PR #330](https://github.com/simonthomas-ai/Beekeeper-Monitor/pull/330) ist gemergt: jeder `actions/checkout`-Schritt muss `persist-credentials: false` setzen. PR-CI vollständig erfolgreich; der Log bestätigt 21 Workflow-Audit-Tests mit `OK` und `PASS` für alle 42 Monitor-Workflowdateien.
- Monitor-Post-Merge-Checks für `d674e625` waren beim letzten Abruf noch in Initialisierung/in Bearbeitung; kein Post-Merge-Erfolg behauptet.
- BeeKeeper3000 [PR #130](https://github.com/simonthomas-ai/BeeKeeper3000/pull/130) ist gemergt: der selbstgehostete LLM-Council läuft nur noch auf `refs/heads/main`.
- BeeKeeper3000 [PR #131](https://github.com/simonthomas-ai/BeeKeeper3000/pull/131) ist gemergt: explizite Token-Berechtigungen und Verbot von `write-all`. PR- und Post-Merge-CI vollständig erfolgreich; 22 Workflow-Audit-Tests mit `OK`, alle 10 BeeKeeper-Workflowdateien bestanden.
- Der LLM-Council hat weiterhin lokale Ollama- und externe Provider deaktiviert. Kein Provider wurde aufgerufen.
- PWA-Historie: 224 Workflow-Läufe (212 erfolgreich, 12 fehlgeschlagen); 20 aktive PWA-Artefakte wurden einzeln bestätigt, exakte Gesamtzahl nicht enumeriert. Die 12 fehlgeschlagenen Läufe hatten keine Artefakte. Die alten Artefakte wurden nicht heruntergeladen oder gelöscht.
- Pages-Einstellung bleibt aktiviert (`has_pages=true`), der Deploy-Job bleibt mit `if: false` gesperrt und besitzt keine `pages:write`-/OIDC-Deploy-Rechte. Kein öffentliches Deployment ausgelöst.
- Beide Hauptzweige bleiben ungeschützt (`protected=false`); die verfügbaren GitHub-Aktionen erlauben keine Änderung von Branch Protection oder Pages-Einstellungen.

**KI-Freigabe unverändert blockiert:** sechs Modellkandidaten mit `rights_and_runtime_pending`; keine Gewichte, kein freigegebener Trainingsdatensatz, keine unabhängigen Annotationen oder Holdout-Metriken. Die Formverträge `[1,7]` und `[1,9,8400]` bleiben inkompatibel. Keine 99-%-Erkennungsleistung oder Feldreife nachgewiesen.

---

# Nachtrag – 26.11.2026, 23:55 CET

## Nach PR #131

- **BeeKeeper3000 main:** `4676649d3d248f5b950ac1eaef7673bbd1af9f26` (PR #131).
- [PR #131](https://github.com/simonthomas-ai/BeeKeeper3000/pull/131) wurde nach erfolgreicher PR-CI gemergt. Der vorhandene Workflow-Audit prüft jetzt auch in BeeKeeper3000 explizite Token-Berechtigungen auf Workflow- oder Job-Ebene und weist `write-all` einschließlich Job-Level-Overrides zurück.
- PR-CI: [Quality Gates #45907405776](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/45907405776), [Supply Chain / SBOM #45907405729](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/45907405729) und [CodeQL #45907405795](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/45907405795) sind erfolgreich.
- Der Quality-Gates-Log bestätigt 22 Workflow-Audit-Tests mit `OK` und `PASS` für alle 10 BeeKeeper3000-Workflowdateien.
- Post-Merge-Prüfungen für `4676649d` wurden gerade ausgelöst; noch kein Post-Merge-Erfolg behauptet.
- **Beekeeper-Monitor main:** `c2ad973231d734936df78bc1eeb4ff74b09037e8`; Gesamttest, Bridge, Feld-Dataset-Validator und beide CodeQL-Sprachen sind vollständig erfolgreich.
- Monitor [PR #328](https://github.com/simonthomas-ai/Beekeeper-Monitor/pull/328) ist weiterhin ein reiner Dokumentations-PR. Bridge, Feld-Dataset-Validator und CodeQL sind erfolgreich; der Gesamttest läuft noch. Noch nicht gemergt.
- Der PWA-Artefaktumfang ist oben korrigiert: 224 Workflow-Läufe (212 erfolgreich, 12 fehlgeschlagen), mindestens 20 aktive Artefakte über die Laufhistorie bestätigt, exakte Gesamtzahl nicht enumeriert.

# Korrektur – öffentliche PWA-Artefakte, 26.11.2026 23:50 CET

Die frühere Aufzählung von neun historischen Artefakten war unvollständig. Eine erneute Paginierung der Actions-Run-Historie zeigt **224 Läufe** des Workflows `.github/workflows/private-pwa.yml` (Run-Nummern 1–224), erstellt vom 21.11.2026 16:17:26 UTC bis 26.11.2026 20:39:49 UTC: **212 completed/success, 12 completed/failure**. Das ist eine Anzahl von Workflow-Läufen, nicht automatisch eine bestätigte Anzahl von Artefakten.

Über die Artefakt-API wurden **20 eindeutige PWA-Artefakte** über frühe, mittlere und aktuelle Läufe hinweg einzeln bestätigt; alle meldeten `expired=false`:
- Ältere Stichproben: `14715215560`, `14716389937`, `14718636138`, `14719580500`, `14721515981`, `14744707898`, `15087247299`.
- Die zuvor erfassten fünf: `15124542124`, `15118529028`, `15115678841`, `15115577897`, `15108012720`.
- Neuere acht: `15127033729`, `15127464985`, `15134318088`, `15135695760`, `15137419854`, `15142681903`, `15146326999`, `15151807914`.

Die acht neueren Artefakte laufen am 03.12.2026 ab; die ältesten Stichproben am 28.11.2026. **Die exakte Gesamtzahl aktiver PWA-Artefakte ist noch nicht vollständig enumeriert.** Die 12 fehlgeschlagenen Läufe (Nummern 96–98, 111–116, 121–123) wurden einzeln auf Artefakte geprüft und hatten keine. Ihre Logs zeigen vorübergehende Offline-PWA-Vertrags-/Staging-Abweichungen: fehlende explizite Publikation von `varroa.html`/`varroa-ui.js`, danach `hornet-onnx-decoder.js` bzw. `camera-onnx-runtime.js`, sowie veraltete statische Assertions der Pages-Kopierliste. Die aktuelle main-Gesamttestprüfung ist erfolgreich. Die Artefaktinhalte wurden nicht heruntergeladen oder inspiziert; daher wird keine Aussage getroffen, ob jedes historische Artefakt personenbezogene Daten enthält. Bei einem öffentlichen Repository sind Actions-Artefakte als öffentlich lesbar zu behandeln.

PR #327 hat den Workflow inzwischen auf manuelle Auslösung und 1 Tag Aufbewahrung begrenzt. Nach dem Merge wurde kein neuer PWA-Vorschau-Lauf gefunden. Die alten Artefakte sind davon nicht betroffen. Die verbundene GitHub-Schnittstelle bietet keine Artefakt-Löschaktion; es wurde nichts heruntergeladen oder gelöscht.

[Issue #318](https://github.com/simonthomas-ai/Beekeeper-Monitor/issues/318) wurde mit dieser korrigierten Reichweite aktualisiert. Der alte Abschnitt darunter enthält die frühere, unvollständige Neuner-Liste und ist nur noch als historischer Snapshot zu lesen.

---

# Nachtrag – 26.11.2026, 23:47 CET

## Nach PR #130

- **BeeKeeper3000 main:** `04200eb8612a00a0e16f79ac0984dcaa70ef612b` (PR #130).
- [PR #130](https://github.com/simonthomas-ai/BeeKeeper3000/pull/130) wurde nach erfolgreicher PR-CI gemergt. Der selbstgehostete LLM-Council-Job läuft jetzt nur noch bei `github.ref == refs/heads/main`; manuelle Dispatches auf Feature-Branches werden am Job-Gate gestoppt.
- Der PR-Testlauf [#45907095395](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/45907095395) bestand Python-Kern-/LLM-Sicherheitstests, Kamera-Runtime, Bridge und Windows-Kompatibilität. Der Log bestätigt `test_self_hosted_council_only_runs_from_main` als `ok`; insgesamt 31 Tests im Python-Kernjob bestanden. Beide CodeQL-Sprachen waren erfolgreich.
- Post-Merge-Prüfungen auf `04200eb8` wurden ausgelöst und waren beim letzten Abruf noch queued; noch kein Post-Merge-Erfolg behauptet.
- **Beekeeper-Monitor main:** `c2ad973231d734936df78bc1eeb4ff74b09037e8`. Nach-Merge-Bridge und Feld-Dataset-Validator sind erfolgreich; Gesamttest und JavaScript-CodeQL laufen noch. Python-CodeQL ist erfolgreich.
- Keine externen LLM-Provider aktiviert oder aufgerufen; Ollama und sämtliche externen Provider bleiben in `llm-council/config.json` deaktiviert.

# Nachtrag – 26.11.2026, 23:45 CET

## Nach PR #329 und aktuelle offene Sicherheitsänderungen

- **Beekeeper-Monitor main:** `c2ad973231d734936df78bc1eeb4ff74b09037e8` (PR #329).
- **BeeKeeper3000 main:** `b841d2adb1586ab88a82cef67e8be4e1523a2f21`.
- Monitor [PR #329](https://github.com/simonthomas-ai/Beekeeper-Monitor/pull/329) wurde nach erfolgreicher PR-CI gemergt. Der Workflow-Audit prüft jetzt explizite Token-Berechtigungen auf Workflow- oder Job-Ebene und weist `write-all` auch bei Job-Level-Overrides zurück.
- Im PR-Gesamttest [#45906870050](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45906870050) waren alle drei Jobs erfolgreich. Der Log bestätigt 17 Tests aus `scripts.test_audit_workflow_action_pins` mit `OK`; der Audit meldete explizite Berechtigungen in allen 42 Monitor-Workflowdateien. CodeQL und Bridge-/Feld-Dataset-Validator-Checks waren ebenfalls erfolgreich.
- Die Post-Merge-Checks für `c2ad9732` wurden ausgelöst, waren beim letzten Abruf noch queued/in progress; noch kein Post-Merge-Erfolg behauptet.
- Monitor [PR #328](https://github.com/simonthomas-ai/Beekeeper-Monitor/pull/328) bleibt ein Dokumentations-PR. CodeQL, Python-/JavaScript-CodeQL, Bridge und Feld-Dataset-Validator sind erfolgreich; der Gesamttest ist noch in Bearbeitung. Er wurde nicht gemergt.
- BeeKeeper3000 [PR #130](https://github.com/simonthomas-ai/BeeKeeper3000/pull/130) ist offen: Der selbstgehostete LLM-Council-Job wird auf `refs/heads/main` beschränkt, damit ein manuell ausgewählter Feature-Branch nicht auf dem persistenten Windows-Runner ausgeführt wird. Python-, Kamera- und Bridge-Jobs waren erfolgreich; Windows-Kompatibilität und CodeQL waren noch in Bearbeitung. Noch kein Merge.
- In `llm-council/config.json` bleiben lokales Ollama und alle externen Provider deaktiviert. Kein Provider wurde in dieser Prüfung aufgerufen und kein Repository-/Nutzerinhalt an einen externen Modellanbieter übertragen.

# Aktuell verifizierter Stand – 26.11.2026, 23:40 CET

Dieser Nachtrag ersetzt für die aktuelle Lage die darunter archivierten Snapshots. Die GitHub-API wurde erneut direkt abgefragt; Status, CI und KI-Freigabe bleiben getrennt.

## Hauptzweige und abgeschlossene Post-Merge-Prüfungen

- **Beekeeper-Monitor main:** `ba20e5627afdabedba3692666ca4564fc56781f2`.
- **BeeKeeper3000 main:** `b841d2adb1586ab88a82cef67e8be4e1523a2f21`.
- Monitor PR #327 ist gemergt: öffentliche PWA-Vorschau nur noch manuell, Aufbewahrung 1 Tag; keine Website-Veröffentlichung.
- BeeKeeper3000 PR #129 ist gemergt: Waspinator-AGPL-3.0-Quelle/Modellmetadaten dokumentiert; Gewichte und Bildrechte bleiben ungeklärt und der Kandidat bleibt nicht integriert.

**Monitor auf main `ba20e562`:**
- [Gesamttest #45900540463](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45900540463): completed / success.
- [CC0-Quellenprüfung #45900540474](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45900540474): completed / success.
- [CodeQL #45900540516](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45900540516): completed / success.
- [CC0-Artefakt-Rücklese #45901791020](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45901791020): completed / success; die Artefaktliste dieses Laufs ist leer.
- Der Gesamttest trennt Softwareerfolg von KI-Freigabe: `TRAINING: failure`, `ANNOTATIONS: failure`; Trainingsbilder und freigegebene Annotationen fehlen weiterhin.

**BeeKeeper3000 auf main `b841d2ad`:**
- [Quality Gates #45900617855](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/45900617855): completed / success.
- [CodeQL #45900617816](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/45900617816): completed / success.
- [Supply Chain / SBOM #45900617790](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/45900617790): completed / success.
- Der SBOM-Umfang bleibt partiell; nicht enthalten sind u. a. vollständige geerbte C++-Quellen, Firmware, Modellgewichte und Datensätze.

## Neue Workflow-Berechtigungsprüfung

- Die Inventur aller 42 Monitor-Workflows und 10 BeeKeeper3000-Workflows fand explizite Token-Berechtigungen auf Workflow- oder Job-Ebene; der KiCad-ERC-Workflow verwendet Job-Level `contents: read`.
- Die Suche fand keine Verwendung von `permissions: write-all` und keine `pull_request_target`-Trigger.
- Monitor PR [#329](https://github.com/simonthomas-ai/Beekeeper-Monitor/pull/329) ergänzt einen Regressionstest, der explizite Workflow-/Job-Berechtigungen und verbotene `write-all`-Overrides künftig prüft.
- PR #329 ist **nicht gemergt**. Die ersten Actions-Läufe starteten auf einem älteren Branch-Commit und blieben bei der Runner-/Container-Initialisierung stehen. Danach wurde der Branch aktualisiert; für den aktuellen Head `26103f559d6adbad15b1cfdc70cf3d96c137183e` lagen zum Snapshot noch keine Check-Runs vor. Die lokalen synthetischen Testfälle für erlaubte/fehlende/zu weitreichende Berechtigungen wurden separat geprüft; das ersetzt keinen GitHub-CI-Lauf.

## Historische öffentliche Actions-Artefakte – weiterhin offen

Die neun bekannten Artefakte wurden einzeln erneut über ihre Run-Artefaktlisten geprüft; alle meldeten `expired=false`. Sie wurden nicht heruntergeladen oder gelöscht.

| Run | Artefakt-ID | Inhalt | Größe | Ablauf (UTC) |
|---|---:|---|---:|---|
| [#45835039321](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45835039321) | 15124542124 | alte PWA-Vorschau | 65.655 B | 2026-12-03 14:02:46 |
| [#45823611579](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45823611579) | 15118529028 | alte PWA-Vorschau | 65.655 B | 2026-12-03 12:51:51 |
| [#45817855487](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45817855487) | 15115678841 | alte PWA-Vorschau | 65.655 B | 2026-12-03 12:14:54 |
| [#45816613770](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45816613770) | 15115577897 | alte PWA-Vorschau | 65.655 B | 2026-12-03 12:06:51 |
| [#45803405754](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45803405754) | 15108012720 | alte PWA-Vorschau | 65.655 B | 2026-12-03 10:39:53 |
| [#45803405634](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45803405634) | 15108851881 | iNaturalist-Reviewqueue | 89.737 B | 2026-12-10 10:42:29 |
| [#45803405656](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45803405656) | 15107897872 | Insekten-Reviewqueue | 163.198 B | 2026-12-10 10:42:12 |
| [#45689841927](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45689841927) | 15058597151 | Originalbilder | 161.230.685 B | 2026-12-09 20:03:37 |
| [#45689841927](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45689841927) | 15058522636 | CC0-Prüflisten | 169.351 B | 2026-12-09 20:03:42 |

Die verbundene GitHub-Aktionsschnittstelle stellt keine Artefakt-Löschoperation bereit. Manuelle Löschung und API-Rücklese bleiben offen. Der neue CC0-Lauf #45901791020 hat keine Artefakte erzeugt.

## Weiterhin unveränderte Release-Blocker

- Beide Repositories sind öffentlich; GitHub meldet `license=null`; beide Root-`LICENSE`-Dateien fehlen.
- Beide `main`-Branches melden `protected=false`; Pages-Einstellung des Monitors ist weiterhin aktiviert (`has_pages=true)), der Pages-Deploy-Job bleibt aber mit `if: false` gesperrt. Kein öffentliches Pages-Deployment wurde ausgelöst.
- Monitor `models/candidates.json`: sechs Kandidaten, alle `rights_and_runtime_pending`; keine Modellgewichte und kein freigegebener Datensatz im Repository.
- BeeKeeper-Klassifikatorvertrag `[1,7]` und Monitor-Detektionsvertrag `[1,9,8400]` bleiben inkompatibel; kein produktiv validierter Adapter.
- Browser-IndexedDB und lokale SQLite-Daten sind nicht anwendungsseitig im Ruhezustand verschlüsselt; JSON-Backups können Fotos und GPS enthalten. Betriebssystem-/Datenträgerverschlüsselung und restriktive Dateirechte sind erforderlich.
- BeeKeeper3000 LLM Council: lokale Ollama- und alle externen Provider sind in der aktuellen Konfiguration deaktiviert. Der Workflow läuft auf einem selbstgehosteten Windows-Runner; kein externer Provider wurde in dieser Prüfung aufgerufen.
- Keine unabhängig annotierten Holdoutdaten, keine gemessenen Precision-/Recall-/Fehlalarmraten, kein Nachweis von 99 % Erkennung und keine vollständige reale Kamera-/Dauerlaufabnahme.

**Status:** Software-CI für die beiden aktuellen Hauptzweige ist für die genannten Läufe erfolgreich. Modell-/Datensatzrechte, Datenbasis, lokale Verschlüsselung, Branch-Schutz, historische Artefakte und reale Feldabnahme bleiben offen. Kein Modell aktiviert, keine sensiblen Standort- oder Kameradaten übertragen, kein öffentliches Deployment ausgelöst.

---

# Aktuell verifizierter Stand – 26.11.2026, GitHub-API-Snapshot 21:48 UTC

Dieser Snapshot ergänzt und ersetzt für den aktuellen Stand den darunter archivierten 20:36-CET-Snapshot. Er trennt PR-Prüfungen von noch laufenden Post-Merge-Prüfungen und von der KI-Feldfreigabe.

## Hauptzweige und integrierte Änderungen

- **Beekeeper-Monitor `main`:** `ba20e5627afdabedba3692666ca4564fc56781f2` (PR #327).
- **BeeKeeper3000 `main`:** `b841d2adb1586ab88a82cef67e8be4e1523a2f21` (PR #129).
- Beide Repositories sind öffentlich; GitHub meldet weiterhin `license=null`; beide Root-Dateien `LICENSE` fehlen.
- Beide `main`-Branches melden weiterhin `protected=false`; Branch-Schutz und Rulesets wurden nicht geändert.
- Beekeeper-Monitor meldet `has_pages=true`; BeeKeeper3000 `has_pages=false`.
- Beekeeper-Monitor `.github/workflows/pages.yml` bleibt `workflow_dispatch`-only und der Deploy-Job bleibt mit `if: ${{ false }}` gesperrt. Kein Pages-Deployment wurde ausgelöst; die repositoryweite Pages-Einstellung ist nicht deaktiviert und eine frühere Live-Veröffentlichung bleibt unbestätigt.

## Neue Änderungen dieser Runde

- **Monitor PR #327:** [PR](https://github.com/simonthomas-ai/Beekeeper-Monitor/pull/327), Merge-Commit `ba20e5627afdabedba3692666ca4564fc56781f2`. Die öffentliche PWA-Buildvorschau wird nicht mehr bei jedem Push erzeugt; sie ist nur noch manuell über `workflow_dispatch` auslösbar. Wenn manuell ausgelöst, bleibt das Actions-Artefakt öffentlich lesbar, wird aber nach einem Tag entfernt. `scripts/test_static.py` prüft diese Trigger- und Aufbewahrungsregeln.
- **Monitor-CI-Korrektur:** Der erste PR-Lauf scheiterte an einer veralteten Testannahme `retention-days: 7`. Der Test wurde auf die neue Ein-Tages-Regel und manuelle Auslösung umgestellt. Der korrigierte Lauf [Gesamttest #45900200445](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45900200445), [CodeQL #45900200436](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45900200436) und [CC0-Artefakt-Policy #45900200503](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45900200503) war erfolgreich.
- **BeeKeeper3000 PR #129:** [PR](https://github.com/simonthomas-ai/BeeKeeper3000/pull/129), Merge-Commit `b841d2adb1586ab88a82cef67e8be4e1523a2f21`. `LICENSES.md` dokumentiert jetzt ausdrücklich den Waspinator-Kandidaten: Upstream-Repository und Modellmetadaten deklarieren AGPL-3.0; die vollständige Rechtekette der Trainingsbilder/Attributionsdatei ist nicht unabhängig geklärt. Der Kandidat bleibt checksum-only und ist nicht im Runtime-Manifest.
- **BeeKeeper3000 PR-Prüfungen:** [Quality Gates #45900483768](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/45900483768), [Supply Chain / SBOM #45900483837](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/45900483837) und [CodeQL #45900483750](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/45900483750) waren vor dem Merge erfolgreich.

## Post-Merge-Prüfungen (Snapshot 21:48 UTC)

- **Monitor auf `ba20e562`:** Gesamttest [#45900540463](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45900540463), CC0-Quellenprüfung [#45900540474](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45900540474) und CodeQL [#45900540516](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45900540516) waren bei letzter Abfrage noch in Bearbeitung. Die gesonderten Trainingsdaten- und Readiness-Prüfungen waren erfolgreich, melden aber fehlende echte Daten.
- **BeeKeeper3000 auf `b841d2ad`:** Quality Gates [#45900617855](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/45900617855), CodeQL [#45900617816](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/45900617816) und Supply Chain / SBOM [#45900617790](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/45900617790) waren bei letzter Abfrage noch in Bearbeitung.
- Der Push auf Monitor `ba20e562` hat keinen PWA-Vorschau-Workflow ausgelöst; das bestätigt die neue manuelle Triggerregel. Das letzte zuvor erzeugte PWA-Artefakt war `15151807914`, öffentlich lesbar, 65.783 Bytes, Ablauf 2026-12-03 20:40 UTC.

## Weiterhin offene Freigabeblocker

- Neun historische öffentliche Actions-Artefakte bleiben vorhanden und meldeten bei Einzelabfrage `expired=false`: fünf alte PWA-Artefakte und vier Review-/CC0-Artefakte. Die manuelle Löschung ist offen; die verbundene GitHub-Aktionsschnittstelle bietet keine Artefakt-Löschoperation. Keines dieser neun historischen Artefakte wurde heruntergeladen oder gelöscht.
- Die rekursiven Hauptzweig-Bäume beider Repositories enthalten keine ONNX-/PT-/TFLite-/NCNN-Modellgewichte und kein `datasets/beekeeper/`.
- Monitor `models/candidates.json` enthält sechs revisionsgebundene Kandidaten; alle stehen auf `rights_and_runtime_pending`.
- `training/reviewed-annotations.json` und echte, pro Bild lizenz-/SHA-256-geprüfte Trainingsdaten fehlen. Im letzten Gesamttest waren `TRAINING: failure` und `ANNOTATIONS: failure`; die Software-CI blieb nur deshalb grün, weil diese Freigabestatus getrennt ausgewiesen werden.
- BeeKeeper-Klassifikationsvertrag `[1,7]` und Monitor-Detektionsvertrag `[1,9,8400]` bleiben inkompatibel; kein produktiv validierter Adapter.
- Der Waspinator-Quellcode und Modellmetadaten deklarieren AGPL-3.0. Das klärt nicht automatisch Rechte an allen Trainingsbildern oder die Weitergabe der Gewichte; keine Runtime-Freigabe.
- Browser-IndexedDB und lokale SQLite-Daten sind nicht anwendungsseitig im Ruhezustand verschlüsselt. JSON-Backups können optionale Bilder und GPS enthalten. Der spezielle Feld-ZIP-Export entfernt Metadaten; die Löschung lokaler Daten entfernt keine bereits exportierten Kopien.

**Status:** Softwaretests sind für den PR #327 vollständig erfolgreich; die Post-Merge-Läufe auf den neuen Hauptzweigen waren zum Snapshot noch nicht abgeschlossen. Keine Modellgewichte aktiviert, keine privaten Bienenstanddaten übertragen und kein öffentliches Deployment ausgelöst. Keine KI-Genauigkeit oder Feldreife behauptet.

---

## Historischer Snapshot – 26.11.2026, 20:36 CET

Dieser datierte Snapshot wurde direkt gegen GitHub-Hauptzweige, Workflow-Läufe, Job-Logs, Repository-Metadaten und Actions-Artefaktlisten geprüft. Er ist keine fachliche, rechtliche oder Feldfreigabe. Ältere Prüfprotokolle bleiben weiter unten unverändert erhalten.

## Repository- und Hauptzweigstatus

- **Beekeeper-Monitor `main`:** `abe574a46171f4135b5ff9ad7937692670061bc5` (Commit vom 26.11.2026, 18:47 UTC).
- **BeeKeeper3000 `main`:** `77bd1c012af502afa42b9a79bf9eff0deda37032`.
- Beide Repositories sind öffentlich; GitHub meldet `license=null`. Eine Root-Datei `LICENSE` ist in beiden aktuellen Hauptzweigen nicht vorhanden.
- Beide `main`-Branches melden `protected=false`; die abgefragten Repository-Rulesets-Listen sind leer. Branch-Schutz wurde nicht verändert.
- Beekeeper-Monitor meldet `has_pages=true`; BeeKeeper3000 `has_pages=false`.
- `.github/workflows/pages.yml` ist nur über `workflow_dispatch` auslösbar; der Job `deploy` enthält `if: ${{ false }}`. In dieser Prüfung wurde kein Pages-Deployment ausgelöst. Die repositoryweite Pages-Einstellung ist damit nicht deaktiviert; eine frühere Live-Veröffentlichung wurde nicht unabhängig bestätigt.
- Beide Cross-Repository-Workflows und ihr Pin-Regressionstest verwenden den unveränderlichen BeeKeeper3000-Commit `77bd1c012af502afa42b9a79bf9eff0deda37032`. Eine alte abweichende Pin-Angabe in `docs/FIELD-DATASET-CAPTURE.md` wird mit diesem PR korrigiert.

## Aktuelle CI-Nachweise

**Beekeeper-Monitor auf `abe574a46171f4135b5ff9ad7937692670061bc5`:**
- [Ein-Klick-Gesamttest #45878772708](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45878772708): erfolgreich; alle drei Jobs abgeschlossen (Gesamttest, BeeKeeper3000-Bridge und Feld-Dataset-Export/Validator).
- [CodeQL #45878772726](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45878772726): erfolgreich; JavaScript/TypeScript und Python abgeschlossen.
- [CC0-Publication-Policy #45878772779](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45878772779): Workflow erfolgreich; der Schritt zur Prüfung einer konkreten Upstream-CC0-Run-ID war bei diesem Push-Ereignis übersprungen und wird nicht als Artefakt-Rücklese gewertet.
- [Gesonderte CC0-Artefakt-Rücklese #45862208690](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45862208690): erfolgreich; die Actions-Artefaktliste dieses Laufs war leer.
- [PWA-Buildvorschau #45878772663](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45878772663): erfolgreich; öffentliches Actions-Artefakt `vespaguard-pwa-preview`, ID `15146326999`, 65.783 Bytes, Ablauf 2026-12-03 18:48:06 UTC. Laut Workflow enthält es statische App-Dateien und einen Sichtbarkeitshinweis; es ist kein Pages-Deployment.
- Die Logs des Gesamttests zeigen erfolgreiche statische, Node-Unit-, Browser-, WebKit-, iPhone-WebKit-, Import-, Taxonomie-, Modellkatalog-, Bridge- und ZIP-Validator-Prüfungen.
- **Wichtige getrennte Freigabestatus aus demselben Log:** `TRAINING: failure` und `ANNOTATIONS: failure`. Das ist kein grüner Trainingsnachweis: `datasets/beekeeper/` und `training/reviewed-annotations.json` fehlen; der Bericht setzt den KI-Status ausdrücklich auf BLOCKIERT.

**BeeKeeper3000 auf `77bd1c012af502afa42b9a79bf9eff0deda37032`:**
- [Quality Gates #45795479713](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/45795479713): erfolgreich; Kamera-Runtime-Sicherheit, Windows-Kompatibilität, Python-Kern und Monitor-Bridge abgeschlossen.
- [Supply Chain / SBOM #45795479697](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/45795479697): erfolgreich; pip-audit meldete in den geprüften Bereichen keine bekannten Schwachstellen. Die Logs warnen zugleich, dass vollständige Hash-Pins empfohlen sind.
- [CodeQL #45795479682](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/45795479682): erfolgreich.
- [Windows-Station #45795479670](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/45795479670): erfolgreich.
- Die SBOM-Abdeckung bleibt partiell; geerbte C++-Quellen, Betriebssystem-/Firmwarebestand, Modellgewichte und Datensätze sind nicht vollständig erfasst. Erfolgreiches CodeQL belegt nicht automatisch null offene Code-Scanning-Alerts.

## Historische öffentliche Actions-Artefakte – manuelle Löschung offen

Alle neun folgenden Artefakte wurden am 26.11.2026 erneut einzeln über ihre Run-Artefaktlisten abgefragt; alle meldeten `expired=false`. Sie wurden nicht heruntergeladen oder gelöscht.

**Fünf alte PWA-Artefakte (statische App-Dateien; der historische Name „private“ war irreführend):**

| Run | Artefakt-ID | Größe | Ablauf (UTC) |
|---|---:|---:|---|
| [#45835039321](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45835039321) | 15124542124 | 65.655 B | 2026-12-03 14:02:46 |
| [#45823611579](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45823611579) | 15118529028 | 65.655 B | 2026-12-03 12:51:51 |
| [#45817855487](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45817855487) | 15115678841 | 65.655 B | 2026-12-03 12:14:54 |
| [#45816613770](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45816613770) | 15115577897 | 65.655 B | 2026-12-03 12:06:51 |
| [#45803405754](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45803405754) | 15108012720 | 65.655 B | 2026-12-03 10:39:53 |

**Vier alte Review-/CC0-Artefakte:**

| Run | Artefakt-ID | Name | Größe | Ablauf (UTC) |
|---|---:|---|---:|---|
| [#45803405634](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45803405634) | 15108851881 | inaturalist-balanced-review-queue | 89.737 B | 2026-12-10 10:42:29 |
| [#45803405656](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45803405656) | 15107897872 | insect-photo-review-queue | 163.198 B | 2026-12-10 10:42:12 |
| [#45689841927](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45689841927) | 15058597151 | original-velutina-images | 161.230.685 B | 2026-12-09 20:03:37 |
| [#45689841927](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45689841927) | 15058522636 | ki-cc0-quellen-prueflisten | 169.351 B | 2026-12-09 20:03:42 |

Die aktuellen Review-/Discovery-Workflows verhindern neue Kandidaten-/Review-Artefaktuploads. Die neun Altartefakte erfordern weiterhin manuelle Löschung und anschließende API-Rücklese. Die verbundene GitHub-Schnittstelle bietet keine Artefakt-Löschaktion; keine Umgehung wurde versucht.

## KI, Modelle, Datensätze und Rechte

- `models/candidates.json` enthält sechs revisionsgebundene Kandidaten; alle stehen auf `rights_and_runtime_pending`.
- Die rekursive Tree-Prüfung des aktuellen Monitor-Hauptzweigs fand keine ONNX-/PyTorch-/TensorFlow-/TFLite-Modellgewichte und kein `datasets/beekeeper/`.
- `datasets/beekeeper/provenance.jsonl` und `training/reviewed-annotations.json` fehlen; der Trainingslauf endet daher ausdrücklich blockiert.
- BeeKeeper3000-Trainervertrag: RGB/NCHW `[1,3,224,224]`, Klassifikationslogits `[1,7]`. Der Monitor-Detektionsdecoder erwartet `[1,9,8400]` mit Detektions-/Bounding-Box-Vertrag. Diese Aufgaben und Tensorverträge sind nicht austauschbar; ein produktiver validierter Adapter fehlt.
- BeeKeeper3000 [PR #110](https://github.com/simonthomas-ai/BeeKeeper3000/pull/110) ist weiterhin nicht in `main` integriert.
- Beide Root-Lizenzen fehlen. BeeKeeper3000s `LICENSES.md` bezeichnet sich selbst als vorläufiges Engineering-Inventar, nicht als vollständige Release-Freigabe. Modellgewichte, Bildquellen und Datensätze benötigen separate Rechte-/Attributionsnachweise.
- PyTorch 2.15.0 bleibt wegen zusammengesetztem Lizenz-Ausdruck und fehlendem PyPI-Provenienznachweis laut aktuellem Lizenzinventar für produktives Training gesperrt.

## Sicherheit, Datenschutz und Feldfreigabe

- Die experimentelle `camera-onnx-runtime.js` ist ein deaktivierter Research-Stub; `loadRuntime()` bricht fail-closed ab. Es wird keine externe ONNX-/WASM-Runtime nachgeladen und keine Kamera-Inferenz freigegeben.
- Browser-IndexedDB ist nicht anwendungsseitig verschlüsselt; der normale JSON-Backup-Export enthält alle gespeicherten Beobachtungen einschließlich optionaler Bilddaten und GPS-Standort. Der spezielle Feld-ZIP-Export erzeugt neu kodierte PNG-Kopien ohne EXIF; die Originalbytes bleiben lokal im Browser.
- Auch der lokale SQLite-Ereignisspeicher bietet keine Verschlüsselung im Ruhezustand. Das dokumentierte Backup-Werkzeug verschlüsselt Backups nicht und plant/rotiert sie nicht automatisch. Betriebssystem-/Datenträgerverschlüsselung, restriktive Dateirechte sowie eigene Aufbewahrungs- und Löschregeln sind vor realem Betrieb erforderlich. Die Loopback-API akzeptiert dagegen nur begrenzte Ereignismetadaten und weist Bilder, Audio und GPS zurück.
- Betreiber-/Impressums-/Datenschutzfreigabe, Lösch-/Aufbewahrungstests auf realer Hardware, unabhängige Holdout-Validierung, Precision-/Recall-/Fehlalarmmessung und Kamera-/Dauerlauftests fehlen.
- Keine 99-%-Erkennungsrate nachgewiesen; keine KI- oder Feldfreigabe.

## Offene priorisierte Vorgänge

- Monitor [#308](https://github.com/simonthomas-ai/Beekeeper-Monitor/issues/308), [#312](https://github.com/simonthomas-ai/Beekeeper-Monitor/issues/312), [#318](https://github.com/simonthomas-ai/Beekeeper-Monitor/issues/318): historische öffentliche Actions-Artefakte löschen und API-seitig verifizieren.
- Monitor [#93](https://github.com/simonthomas-ai/Beekeeper-Monitor/issues/93): Pages-/Datenschutz-/Feldpilot-Release-Gate.
- BeeKeeper3000 [#84](https://github.com/simonthomas-ai/BeeKeeper3000/issues/84): Branch-Schutz für beide Hauptzweige.
- BeeKeeper3000 [#68](https://github.com/simonthomas-ai/BeeKeeper3000/issues/68): technisches Release-Gate für Kamera, Modelle, Datenrechte und Feldabnahme.


# Historischer Statusverlauf

# Deployment-Klarstellung – 26.11.2026, 15:42 UTC (nach PR #321)

- **Beekeeper-Monitor main vor dieser Dokumentationskorrektur:** `af7afd96b6c64bf61580dd5666fc205e16181fa6`; **BeeKeeper3000 main:** `77bd1c012af502afa42b9a79bf9eff0deda37032`.
- Die aktuelle GitHub-Repository-Metadatenabfrage meldet für Beekeeper-Monitor `has_pages=true`, für BeeKeeper3000 `has_pages=false`.
- Im Monitor-`.github/workflows/pages.yml` ist der Deployment-Job weiterhin mit `if: ${{ false }}` gesperrt. In dieser Prüfung wurde kein Pages-Deployment ausgelöst.
- **Wichtige Unterscheidung:** Die Workflow-Sperre deaktiviert nicht automatisch die repositoryweite Pages-Einstellung und entfernt keine ältere Veröffentlichung. Ob ein früherer Pages-Stand noch öffentlich ausgeliefert wird, konnte nicht unabhängig bestätigt werden. Bis zur manuellen Prüfung unter Repository Settings → Pages ist ein älterer öffentlicher Stand als möglich zu behandeln.
- Der aktuelle Build [#45852434471](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45852434471) erzeugte nur das öffentlich lesbare Actions-Artefakt `vespaguard-pwa-preview` (ID `15134318088`, 65.783 Bytes, Ablauf 2026-12-03 15:46:48 UTC). Das ist kein Pages-Deployment. Die Workflow-Stagingliste enthält statische App-Dateien, keine Feldbilder, GPS-Exporte oder Modellgewichte.
- Vor einer Freigabe müssen Pages-Einstellung und gegebenenfalls vorhandene alte Veröffentlichung separat geprüft und ausdrücklich deaktiviert/entfernt werden. Diese Änderung selbst veröffentlicht nichts.

---

# Aktueller Nachtrag – 26.11.2026 (nach PR #320)

## Hauptzweige und integrierte Änderungen
- **Beekeeper-Monitor `main`:** `9115ebb2706c7e335aaee7da144af73933732883`.
- **BeeKeeper3000 `main`:** `77bd1c012af502afa42b9a79bf9eff0deda37032`.
- Monitor PR [#319](https://github.com/simonthomas-ai/Beekeeper-Monitor/pull/319) und PR [#320](https://github.com/simonthomas-ai/Beekeeper-Monitor/pull/320) sind gemergt.
- PR #320 ergänzt `training/requirements-ci-validation.txt` mit `Pillow==13.0.0` und `PyYAML==6.0.3`, verwendet diese Pins in CC0-/Readiness-/Trainingsdaten-Workflows und führt `pip-audit==2.10.1` verpflichtend im Gesamttest aus. Der Gesamttest nutzt dafür eine isolierte, gepinnte Python-Umgebung statt unversionierter System-Pillow-/PyYAML-Pakete.
- Der erste Auditlauf meldete 42 Advisories für Pillow 12.3.0; der gemeldete Fix war 13.0.0. Die aktualisierte Abhängigkeit wurde im PR-Gesamttest und im nachfolgenden Hauptzweiglauf erfolgreich auditiert.

## CI-Nachweise nach PR #320
- PR-Gesamttest [#45840609187](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45840609187): erfolgreich, einschließlich Python-Abhängigkeitsaudit, Browser-, Safari-WebKit- und iPhone-WebKit-Emulation.
- PR-CodeQL [#45840609351](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45840609351): erfolgreich.
- PR-Artefakt-Policy [#45840609144](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45840609144): erfolgreich.
- Nach-Merge-CodeQL [#45841088202](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45841088202): erfolgreich.
- Nach-Merge-Gesamttest [#45841088098](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45841088098): erfolgreich; alle drei Jobs (Gesamttest, ZIP-/Validator-Export und BeeKeeper-Bridge) sowie alle Browser-, Safari- und iPhone-WebKit-Prüfungen abgeschlossen.
- Nach-Merge-PWA-Build [#45841088048](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45841088048): erfolgreich; öffentlich lesbares statisches Vorschauartefakt `vespaguard-pwa-preview`, ID `15127464985`, 65.783 Bytes, Ablauf 2026-12-03 14:38:47 UTC. Kein Pages-Deployment.
- Nach-Merge-CC0-Discovery [#45841088036](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45841088036): bei Erstellung dieses Nachtrags in Bearbeitung. Install der gepinnten Abhängigkeiten sowie alle Offline-, Rechte-, Hash- und Artefakt-Policy-Tests waren erfolgreich. Noch keine Trainingsfreigabe.
- Readiness [#45841088078](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45841088078) und Trainingsdaten-Inventur [#45841088075](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45841088075): Validator-Jobs erfolgreich; Log meldet weiterhin fehlendes `datasets/beekeeper` und blockiertes Training.

## Öffentliche Actions-Artefakte – manuelle Bereinigung offen
- Fünf historische `vespaguard-private-pwa`-Artefakte sind noch nicht abgelaufen: IDs `15124542124`, `15118529028`, `15115678841`, `15115577897`, `15108012720`. Sie stammen aus fünf erfolgreichen Läufen des alten `private-pwa.yml`. Die geprüfte Staging-Liste enthält nur statische App-Dateien, Manifest/Icon und zwei Wissensseiten; kein Feldbild, GPS-Export oder Modellgewicht. Das Artefakt war dennoch öffentlich lesbar, der Name „private“ war falsch. Manuelle Löschung und API-Rücklese: [Issue #318](https://github.com/simonthomas-ai/Beekeeper-Monitor/issues/318).
- Vier historische Review-/CC0-Artefakte bleiben zusätzlich öffentlich zugänglich: `original-velutina-images` (ID `15058597151`), `ki-cc0-quellen-prueflisten` (ID `15058522636`), `inaturalist-balanced-review-queue` (ID `15108851881`) und `insect-photo-review-queue` (ID `15107897872`). Details: [#308](https://github.com/simonthomas-ai/Beekeeper-Monitor/issues/308) und [#312](https://github.com/simonthomas-ai/Beekeeper-Monitor/issues/312).
- Neue PWA-Vorschauen heißen korrekt `vespaguard-pwa-preview`, weisen auf öffentliche Lesbarkeit hin und laufen nach sieben Tagen ab. Artefakte sind keine Website-Veröffentlichung.
- Die verbundene GitHub-Schnittstelle bietet keine Artefakt-Löschaktion; nichts wurde heruntergeladen oder gelöscht.

## Weiterhin offene Freigaben
- Beide Repositories sind öffentlich; GitHub meldet `license=null` und beide Root-`LICENSE`-Dateien fehlen.
- Beide `main`-Branches melden `protected=false`; Rulesets sind leer. Administrativer Branch-Schutz bleibt offen.
- [BeeKeeper3000 PR #110](https://github.com/simonthomas-ai/BeeKeeper3000/pull/110) bleibt Draft: 2 Commits voraus / 15 zurück; acht Modellfähigkeiten deaktiviert, Kandidaten `rights_and_runtime_pending`.
- Rekursive Tree-Abfragen fanden keine Modellgewichte und keinen freigegebenen Trainingsdatensatz. `datasets/beekeeper/`, `provenance.jsonl` und `training/reviewed-annotations.json` fehlen.
- Der BeeKeeper-Trainer liefert einen Siebenklassen-Klassifikator (`[1,7]`-Logits); der Monitor-Kameraadapter erwartet Detektionen mit Bounding-Boxes. Ein getesteter Adapter fehlt.
- IndexedDB ist nicht zusätzlich anwendungsseitig verschlüsselt. Der Feld-ZIP-Export bereinigt EXIF; allgemeine JSON-Sicherungen können Originalbilder und GPS enthalten.
- GitHub Pages bleibt deaktiviert; keine öffentliche Website wurde durch diese Änderungen veröffentlicht. Betreiber-/Impressums-/Datenschutzfreigabe, unabhängige Holdout-Validierung, Precision/Recall-/Fehlalarmmessung und reale Hardware-Dauerläufe fehlen.
- Keine 99-%-Erkennungsrate nachgewiesen. Keine Fremdgewichte oder Trainingsdaten aktiviert.

---

# Aktueller Nachtrag – 26.11.2026 (nach PR #317)

## Verifizierter Stand beider Hauptzweige
- **Beekeeper-Monitor `main`:** `32b200002c193ae8f2c833f3bb0340346819f3c4`. PR [#317](https://github.com/simonthomas-ai/Beekeeper-Monitor/pull/317) ist gemergt. Die PWA-Vorschau heißt jetzt `vespaguard-pwa-preview`, weist ausdrücklich auf öffentliche Lesbarkeit hin und hat 7 Tage Aufbewahrung.
- **BeeKeeper3000 `main`:** `77bd1c012af502afa42b9a79bf9eff0deda37032`.
- Beide Repositories sind öffentlich; die GitHub-API meldet für beide `license=null`. Eine Root-`LICENSE` fehlt jeweils.
- Beide `main`-Branches melden `protected=false`; Rulesets sind leer. Administrativer Status ist in [BeeKeeper3000 #84](https://github.com/simonthomas-ai/BeeKeeper3000/issues/84) dokumentiert. Die verbundene GitHub-Schnittstelle bietet hier keine sichere Mutationsaktion; keine Umgehung.

## Nachweise auf aktuellem Monitor-main
- Ein-Klick-Gesamttest [#45836454835](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45836454835): Workflow erfolgreich; alle drei Jobs (Gesamttest, ZIP-/Validator-Export, BeeKeeper-Bridge) abgeschlossen.
- CodeQL [#45836454992](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45836454992): erfolgreich.
- PWA-Buildvorschau [#45836454799](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45836454799): erfolgreich, Artefakt `vespaguard-pwa-preview`, ID `15125422107`, 65.783 Bytes, Ablauf 2026-12-03 14:11:22 UTC. Das Artefakt ist öffentlich lesbar und enthält laut Workflow/Buildlog nur statische App-Dateien; es ist kein Pages-Deployment.
- Trainingsdaten-Inventur [#45836454860](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45836454860): Validator-Job erfolgreich abgeschlossen, meldet aber ausdrücklich fehlendes Dataset und blockiertes Training.
- CC0-Discovery [#45836454885](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45836454885) wurde inzwischen erfolgreich abgeschlossen; die Artefakt-API liefert für diesen Lauf eine leere Liste. Der nachgelagerte Policy-Audit [#45836983225](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45836983225) war ebenfalls erfolgreich.

## Öffentliche Actions-Artefakte – manuelle Bereinigung bleibt offen
- Der historische, irreführend `vespaguard-private-pwa` genannte Build ist noch vorhanden: Run [#45803405754](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45803405754), Artefakt-ID `15108012720`, 65.655 Bytes, Ablauf 2026-12-03 10:39:53 UTC. Der geprüfte Workflow beschreibt statische App-Dateien, keine Feldaufnahmen. Löschprüfung separat in [Issue #318](https://github.com/simonthomas-ai/Beekeeper-Monitor/issues/318).
- Vier historische Kandidaten-/Review-Artefakte bleiben ebenfalls vorhanden und öffentlich zugänglich: `original-velutina-images` (ID `15058597151`), `ki-cc0-quellen-prueflisten` (ID `15058522636`), `inaturalist-balanced-review-queue` (ID `15108851881`) und `insect-photo-review-queue` (ID `15107897872`). Details und manuelle Löschanforderung: [#308](https://github.com/simonthomas-ai/Beekeeper-Monitor/issues/308) und [#312](https://github.com/simonthomas-ai/Beekeeper-Monitor/issues/312).
- Die vier Kandidatenartefakte wurden nicht heruntergeladen oder geprüft; sie sind keine Trainingsfreigabe. Die verbundene Schnittstelle kann Artefakte auflisten, bietet aber keine Löschaktion. Kein Download, keine Löschung und keine History-Umschreibung versucht.

## BeeKeeper3000 – aktueller CI- und Integrationsstand
- Quality Gates [#45795479713](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/45795479713), CodeQL [#45795479682](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/45795479682), Supply Chain/SBOM [#45795479697](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/45795479697) und Windows-Station [#45795479670](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/45795479670) waren auf `77bd1c012` erfolgreich.
- Die Quality-Gates-Logs zeigen 22 lokale Medienimporttests und 36 MeshCore-/NMEA-Protokoll-, Empfangs-, Speicher- und Transporttests erfolgreich. Die Supply-Chain-Prüfung erzeugt getrennte SBOMs für MeshCore, NMEA und deklarierte Trainingsabhängigkeiten; sie ist keine vollständige Produkt-SBOM.
- [PR #110](https://github.com/simonthomas-ai/BeeKeeper3000/pull/110) bleibt offen und ist nicht mergebereit: 2 Commits voraus / 15 hinter `main`; der PR-Head-Commit hat keine Statuschecks. Sein Capability-Katalog enthält acht deaktivierte Fähigkeiten und zwei Kandidaten mit `rights_and_runtime_pending`. Keine Inferenzaktivierung.
- Der Trainer exportiert einen Multilabel-Klassifikator mit `[1,7]`-Logits; der vorhandene Kameraadapter erwartet Objektdetektionen mit Bounding-Boxes. Die Verträge sind nicht austauschbar und benötigen einen getrennten, getesteten Adapter.

## KI-, Daten-, Lizenz- und Einsatzfreigabe
- Rekursive Git-Tree-Abfragen beider aktuellen Hauptzweige fanden keine Modellgewichte (ONNX/PyTorch/TensorFlow/TFLite/vergleichbar) und weder `datasets/beekeeper/` noch `training/reviewed-annotations.json`.
- Der aktuelle Monitor-Gesamttest protokolliert in den Logs `STATIC: success`, `BROWSER: success`, `MODEL: success`, aber `ANNOTATIONS: failure`; die fehlende Datensatzprüfung wird als `BLOCKIERT` ausgewiesen. Der grüne Software-Workflow ist keine KI-Freigabe.
- BeeKeeper3000-`LICENSES.md` ist ein vorläufiges Inventar. Die geerbte Hornet3000-Quelle ist dort auf eine begrenzte GPL-3.0-or-later-Teilmenge bezogen; daraus folgt keine Gesamtlizenz für das Repository. PyTorch 2.15.0 hat einen ungeklärten Provenienznachweis und einen zusammengesetzten Lizenz-Ausdruck. Gewichte, Bilder und Datensätze benötigen separate Rechteprüfung.
- Browser-IndexedDB ist nicht zusätzlich anwendungsseitig verschlüsselt. Der Feld-ZIP-Export erzeugt bereinigte PNG-Kopien; allgemeine JSON-Sicherungen können weiterhin Originalbilder und genaue GPS-Daten enthalten.
- GitHub Pages bleibt mit `if: false` deaktiviert; kein öffentliches Deployment ausgelöst. Betreiber-/Impressums-/Datenschutzfreigabe, unabhängige Holdout-Validierung, Precision/Recall/Fehlalarmmessung und reale Kamera-/Hardware-Dauerläufe fehlen.
- Keine 99-%-Erkennungsrate nachgewiesen. Keine Modellgewichte, Trainingsdaten oder privaten Feldaufnahmen aktiviert bzw. übertragen.

---

# Aktueller Nachtrag – 26.11.2026, 14:48 UTC

## Verifizierte Repository-Stände
- **Beekeeper-Monitor:** `b3a9d499a5dc1542fa74190768d915ba907d6250`. PR [#316](https://github.com/simonthomas-ai/Beekeeper-Monitor/pull/316) ist gemergt. 22 zuvor nicht gehärtete Workflow-Dateien setzen nun bei jedem Checkout `persist-credentials: false`; der Regressionstest prüft alle Workflow-YAML-Dateien statt einer Teil-Allowlist. Alle 12 PR-getriggerten Workflow-Läufe auf dem geprüften PR-Head waren erfolgreich, darunter Gesamttest, CodeQL, KiCad-ERC und CC0-Artifact-Policy.
- **BeeKeeper3000:** `77bd1c012af502afa42b9a79bf9eff0deda37032`. Quality Gates, CodeQL und Supply-Chain/SBOM auf diesem Stand waren erfolgreich. Die Supply-Chain-Abdeckung bleibt ausdrücklich partiell (u. a. keine vollständige Produkt-SBOM für geerbten C++-Code, Firmware, Modelle oder Datensätze).
- [PR #317](https://github.com/simonthomas-ai/Beekeeper-Monitor/pull/317) ist offen: Der bisherige PWA-Artefaktname `vespaguard-private-pwa` war irreführend, weil das Repository öffentlich ist. Die vorgeschlagene Korrektur benennt das Artefakt `vespaguard-pwa-preview`, weist im Artefakt auf öffentliche Lesbarkeit hin und begrenzt die Aufbewahrung auf 7 Tage. Zum Zeitpunkt dieses Nachtrags liefen Gesamttest und CodeQL noch; der CC0-Policy-Lauf war erfolgreich.

## Öffentliche Actions-Artefakte – aktueller Befund
- Die aktuellen Discovery-Workflows veröffentlichen keine ungeprüften Kandidaten-Queues mehr. Der CC0-Hauptzweiglauf [#45823611443](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45823611443) war erfolgreich und die Artefakt-API lieferte eine leere Liste.
- Vier historische Artefakte sind weiterhin vorhanden und öffentlich zugänglich, bis sie manuell gelöscht werden oder ablaufen: `original-velutina-images` (ID `15058597151`), `ki-cc0-quellen-prueflisten` (ID `15058522636`), `inaturalist-balanced-review-queue` (ID `15108851881`) und `insect-photo-review-queue` (ID `15107897872`). Die vollständigen Run-/Größen-/Ablaufdaten stehen in [Issue #312](https://github.com/simonthomas-ai/Beekeeper-Monitor/issues/312); #308 dokumentiert die zwei älteren CC0-Artefakte. Keine davon wurde heruntergeladen oder gelöscht.
- Der aktuell noch vorhandene alte PWA-Build `vespaguard-private-pwa` (Artefakt-ID `15118529028`, 65.655 Bytes) ist ebenfalls für Leser des öffentlichen Repositories zugänglich und läuft am 03.12.2026 ab. Er enthält statische App-Dateien, keine Feldaufnahmen. PR #317 korrigiert die irreführende Bezeichnung für künftige Builds.

## Weiterhin gesperrte Freigaben
- GitHub Pages bleibt im Workflow mit `if: false` deaktiviert; keine öffentliche Veröffentlichung wurde ausgelöst.
- Beide Root-`LICENSE`-Dateien fehlen. BeeKeeper3000-`LICENSES.md` ist ein vorläufiges Inventar, keine Gesamtlizenz. Modell-/Gewichts-/Bildrechte bleiben einzeln ungeklärt.
- `datasets/beekeeper` und `training/reviewed-annotations.json` fehlen. Der Hauptzweig-Gesamttest protokolliert `TRAINING: failure`, `ANNOTATIONS: failure` und `KI-STATUS: BLOCKIERT`.
- Der BeeKeeper-Kameraadapter erwartet Bounding-Box-Detektionen; der Trainingsklassifikator exportiert `[1,7]`-Logits. PR [#110](https://github.com/simonthomas-ai/BeeKeeper3000/pull/110) ist weiterhin Draft und laut Commitvergleich 2 Commits voraus / 15 hinter `main`.
- Branch-Protection/Rulesets für beide `main`-Zweige sind laut offenem Governance-Issue [BeeKeeper3000 #84](https://github.com/simonthomas-ai/BeeKeeper3000/issues/84) weiterhin nicht gesetzt. Die verfügbare GitHub-Aktionsschnittstelle bietet keine Branch-Protection-Mutation; nicht umgangen.
- Keine unabhängige Precision-/Recall-/Fehlalarm- oder Standort-Holdout-Validierung und keine reale Hardware-/Dauerlaufabnahme nachgewiesen.

Der nachfolgende 10:45-UTC-Status ist ein historischer Snapshot und nicht mehr der aktuelle Hauptzweigstand.

## Historischer Statussnapshot – Aktualisierung – 26.11.2026, 10:45 UTC

## Geprüfte Hauptzweigstände
- **Beekeeper-Monitor:** `00af387cac734fb591990d752b19036237ee8148`. PR [#311](https://github.com/simonthomas-ai/Beekeeper-Monitor/pull/311) ist gemergt. Die sechs öffentlichen Kandidatengalerien sowie der davon abhängige veraltete iNaturalist-Lizenzscraper und sein täglicher Workflow sind aus dem aktuellen Quellbaum entfernt.
- **BeeKeeper3000:** `77bd1c012af502afa42b9a79bf9eff0deda37032`. PR [#127](https://github.com/simonthomas-ai/BeeKeeper3000/pull/127) ist gemergt; Supply-Chain-Inventar und Tests wurden ergänzt.

## Nach Merge bestätigte CI
- Monitor PR-Gesamttest [#45802805309](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45802805309): **success**; CodeQL [#45802805467](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45802805467): **success**; CC0-Publication-Policy [#45802805347](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45802805347): **success**.
- Monitor nach Merge: Ein-Klick-Gesamttest [#45803405659](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45803405659), CodeQL [#45803405776](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45803405776), privater Nicht-Deployment-PWA-Build [#45803405754](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45803405754) und CC0-Publication-Policy [#45803405749](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45803405749): **success**. Bridge-Integration und Browser-ZIP-Export gegen BeeKeeper3000 waren erfolgreich.
- BeeKeeper3000 auf `77bd1c012`: Quality Gates [#45795479713](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/45795479713), CodeQL [#45795479682](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/45795479682), Supply Chain/SBOM [#45795479697](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/45795479697) und Windows-Station [#45795479670](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/45795479670): **success**.
- Im Monitor-Gesamttest bleiben die fachlichen Gates ausdrücklich getrennt: `IMPORTTESTS: success`, aber `TRAINING: failure` und `ANNOTATIONS: failure`. Der Ergebnisbericht setzt `KI-STATUS: BLOCKIERT`. Die Software-CI-Gesamtampel ist keine Trainings- oder KI-Freigabe.

## Öffentliche Review-Artefakte
- Aktueller Monitor-Quellbaum enthält keine der sechs Kandidatengalerien mehr; `scripts/check_live_photo_licenses.py` und `.github/workflows/photo-license-audit.yml` wurden ebenfalls entfernt. Die veralteten Gallery-Regressionen wurden korrigiert; Import-/Static-Tests bestanden.
- Das historische Actions-Artefakt aus Run [#45689841927](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45689841927) besteht weiterhin aus zwei nicht abgelaufenen Artefakten: `original-velutina-images` (161.230.685 Bytes) und `ki-cc0-quellen-prueflisten` (169.351 Bytes), Ablauf 09.12.2026. Es wurde nicht heruntergeladen oder gelöscht. Die verbundene GitHub-Schnittstelle bietet keine Artifact-Delete-Aktion; manuelle Löschung ist in [Issue #308](https://github.com/simonthomas-ai/Beekeeper-Monitor/issues/308) nachzuverfolgen. Keine Git-Historie umgeschrieben; Entscheidung dazu siehe [Issue #310](https://github.com/simonthomas-ai/Beekeeper-Monitor/issues/310).
- Andere Discovery-Workflows erzeugen weiterhin kurzlebige **Drittquellen-Metadaten**: Main-Läufe [#45803405634](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45803405634) und [#45803405656](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45803405656) haben die Artefakte `inaturalist-balanced-review-queue` (89.737 Bytes) und `insect-photo-review-queue` (163.198 Bytes) erzeugt. Die Workflow-Dateien weisen CSV/JSON-Review-Metadaten und generierte Galerien aus, keine privaten Beekeeper-Feldbilder, präzisen Bienenstand-GPS-Daten oder Modellgewichte. Da das Repository öffentlich ist, sind diese Artefakte für Repository-Leser zugänglich. Folgeprüfung: [Issue #312](https://github.com/simonthomas-ai/Beekeeper-Monitor/issues/312).

## KI, Modelle und Rechte
- Sechs Modellkandidaten besitzen unveränderliche Quellrevisionen, stehen aber alle auf `rights_and_runtime_pending`. Die Git-Trees beider Hauptzweige enthalten keine ONNX-, PyTorch-, TensorFlow- oder vergleichbaren Modellgewichte.
- Der BeeKeeper-Kameraadapter erwartet Objektdetektionen mit Bounding-Boxes; der neue Trainingsklassifikator exportiert `[1,7]`-Logits. Die Verträge sind nicht kompatibel. [PR #110](https://github.com/simonthomas-ai/BeeKeeper3000/pull/110) ist weiterhin Draft, 2 Commits voraus und 15 hinter `main`.
- `datasets/beekeeper` und `training/reviewed-annotations.json` fehlen. Keine unabhängige Precision-/Recall-, Fehlalarm-, Standort-Holdout- oder Feldvalidierung; keine belegte 99-%-Erkennung.
- Beide Repository-Wurzeln haben keine `LICENSE`. BeeKeeper3000-`LICENSES.md` ist ein vorläufiges Inventar, keine Projektlizenz. Upstream-Repository-Lizenzen belegen nicht automatisch Rechte an konkreten Modellgewichten oder Bildern.

## Datenschutz, Sicherheit und Deployment
- Browserdaten in IndexedDB sind nicht zusätzlich anwendungsseitig verschlüsselt. Der Feld-ZIP-Export erzeugt lokal neu codierte PNG-Kopien und entfernt EXIF/GPS-, XMP- und eingebettete Text-/Zeit-Metadaten; allgemeine JSON-Sicherungen können weiterhin Originalbilder und genaue GPS-Daten enthalten. Kein automatischer Upload der lokalen Feldaufnahme.
- Impressum und Datenschutzhinweise enthalten weiterhin nicht bestätigte Betreiber-/Kontaktangaben.
- Monitor-Repository meldet `has_pages=true`; der Pages-Workflow ist manuell auslösbar, aber der Deployment-Job bleibt `if: false`. Die Deployment-Abfrage lieferte keine Einträge; der Live-Stand konnte nicht unabhängig verifiziert werden. Kein öffentliches Deployment ausgelöst.
- Beide `main`-Branches melden `protected=false`, die Ruleset-Abfragen liefern `[]`. Die verbundene GitHub-Schnittstelle bietet keine administrative Schreibaktion für Branch Protection; keine Umgehung vorgenommen.

## Nächste Prioritäten
1. Historische Bild-/Prüflisten-Artefakte aus Run #45689841927 manuell löschen lassen und die Entscheidung zur alten Git-Historie treffen.
2. Die übrigen öffentlichen Review-Metadaten-Artefakte gemäß Issue #312 klassifizieren und ihren Zugriff bewusst festlegen.
3. Beide Hauptbranches administrativ schützen.
4. PR #110 auf aktuellen Stand bringen, ohne Inferenz zu aktivieren; Klassifikations- und Detektionsvertrag sauber trennen.
5. Rechtlich freigegebene, fachlich annotierte Daten und unabhängige Feldvalidierung bereitstellen.

---

# Aktualisierung – 26.11.2026, 05:04 UTC

## Aktueller Repository-Stand

- **Beekeeper-Monitor main:** `84223a6f8a90444c1329516fcc22780b615cbf05` (PR [#301](https://github.com/simonthomas-ai/Beekeeper-Monitor/pull/301) gemergt).
- **BeeKeeper3000 main:** `031c91370da85c6fa42dd8992b6adfc20ddf06c7` (PR [#123](https://github.com/simonthomas-ai/BeeKeeper3000/pull/123) gemergt).

## Neue Review-Provenienz im Feldexport

- Jede manuell freigegebene Aufnahme benötigt jetzt eine getrennte pseudonyme `reviewed_by`-Kennung und einen eigenen zeitzonenbewussten `reviewed_at`-Zeitpunkt.
- Der Prüfzeitpunkt stammt aus der lokalen Browser-Uhr; er ist nicht signiert oder vertrauenswürdig bestätigt.
- Die Felder dokumentieren manuelle Bild-/Labelprüfung, **keine** unabhängige Rechteprüfung oder entomologische Bestätigung.
- Der BeeKeeper-Validator verlangt diese Felder und gibt den aus den tatsächlich gelesenen Bildbytes berechneten SHA-256-Wert sowie Rechte-/Review-Metadaten zurück.
- Der Monitor-ZIP-Export enthält `images/` (seit dem geplanten Datenschutz-Update als bereinigte PNG-Kopien) + `annotations.jsonl`. Der getrennte model-manifest-v2-`provenance.jsonl`-Konverter ist in BeeKeeper3000-Commit `63bef0204c063c8b4b17af7b3b26a8021b259c2b` implementiert; Issue [#120](https://github.com/simonthomas-ai/BeeKeeper3000/issues/120) wurde am 26.11.2026 technisch geschlossen. Die source-rights-Prüfung bleibt eine separate Betreiberangabe.

## Tatsächlich geprüfte PR-CI

- Monitor Ein-Klick-Gesamttest [#969](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45758818718): **erfolgreich**.
- Monitor Repository-Integration [#77](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45758818710): **erfolgreich**.
- Monitor CodeQL [#25](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45758818715): JavaScript/TypeScript und Python **erfolgreich**.
- Im Monitor-Feldexportjob: 20 BeeKeeper-Datensatz-Unit-Tests, 10 Playwright-Tests und der Python-Roundtrip **erfolgreich**.
- BeeKeeper3000 PR #123: Quality Gates [#211](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/45757989411) und CodeQL [#403](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/45757989434) **erfolgreich vor dem Merge**. Ein separater Post-Merge-Hauptzweiglauf war über die verbundene Abfrage nicht verfügbar.

Der Monitor-Gesamttest meldet getrennt:
- `STATIC`, `BROWSER`, `MODEL`, `IMPORTTESTS`, `TAXONOMY`: **success**.
- `TRAINING`, `ANNOTATIONS`: **failure / BLOCKIERT**.
- `datasets/beekeeper` und `training/reviewed-annotations.json` fehlen.
- 23 offene Freigabepunkte. Die erfolgreiche Software-CI ist keine KI-, Rechts- oder Feldfreigabe.

## Weiterhin offene Betriebs- und Rechtsgates

- Alle sechs Modellkandidaten sind nur revisionsgebundene Metadaten mit `rights_and_runtime_pending`; keine Gewichte heruntergeladen oder aktiviert.
- Repository-Lizenzdateien fehlen im Root beider Projekte. `LICENSES.md` ist ein vorläufiges Inventar; Repository-Lizenzen beweisen keine Rechte an konkreten Gewichten oder Trainingsbildern.
- Browserdaten in IndexedDB sind nicht zusätzlich verschlüsselt. Der Feld-ZIP-Export re-encodiert Bilder lokal als PNG und entfernt EXIF/GPS-, XMP- und eingebettete Text-/Zeit-Metadaten aus Exportkopien; Originalbytes bleiben lokal. Andere JSON-Exporte können weiterhin sensible Fotos oder GPS-Daten enthalten.
- Impressum und Datenschutz enthalten weiterhin nicht bestätigte Betreiber-/Kontaktplatzhalter.
- Pages-Deployment bleibt mit `if: false` deaktiviert; kein Deployment wurde ausgelöst. Ein bereits früher veröffentlichter Pages-Stand wird durch diese Workflow-Sperre nicht automatisch entfernt.
- `main`-Branch-Protection/Rulesets sind weiterhin administrativ offen. Sie können über die verbundene GitHub-Schnittstelle nicht geschrieben werden; siehe BeeKeeper3000 [#84](https://github.com/simonthomas-ai/BeeKeeper3000/issues/84) und Monitor [#210](https://github.com/simonthomas-ai/Beekeeper-Monitor/issues/210).

## Nächster sicherer Schritt

Der Provenienz-Konverter aus BeeKeeper3000 Issue #120 ist implementiert und per synthetischem Cross-Repository-Roundtrip geprüft. Als nächste Schritte bleiben die Metadatenbereinigung des PWA-ZIP-Exports, reale rechtlich geprüfte Daten, Betreiberfreigaben und die unabhängige KI-Validierung. Reale Bilder, Einwilligungsdokumente, GPS und Produktions-Trainingsdaten bleiben aus CI ausgeschlossen.

---

# Abnahmestand

## Aktualisierung – 26.11.2026

- [x] Monitor-main: aktueller Commit `0be54780d250b2444a5eef82b41c3615f4a94b73` (STATUS-Aktualisierung nach PR #297). Post-Merge-Gesamttest #948 auf Merge-Commit `dd8c7a4650352c0713ce563b2c1d84ea43da3d33` und Gesamttest #949 auf aktuellem main: erfolgreich. Privater PWA-Build #196/#197, CodeQL #4/#5 und Repository-Integration #58: erfolgreich. [Gesamttest #949](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45749834482) · [PWA #197](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45749834413) · [CodeQL #5](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45749834437) · [Repository-Integration #58](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45749756118).
- [x] BeeKeeper3000-main: Commit `2d32e037bcbfec7e60e9f952cc3309001edf12f5`. Quality Gates #192, Network Tests #422, CodeQL #384 und Supply-Chain/SBOM #165 liefen erfolgreich.
- [x] Der Cross-Repository-Feldexport-Job im PR-Lauf #947 und in den Post-Merge-Gesamttests #948/#949 bestand gegen BeeKeeper3000-Commit `2d32e037bcbfec7e60e9f952cc3309001edf12f5`: SHA-Pin geprüft, 18 Validator-Unit-Tests, tatsächlicher PWA-ZIP-Export und Python-Fixture-Roundtrip erfolgreich. PR #297 ist in Monitor-main übernommen.
- [x] Manueller Gerätetest: Kamera- und Mikrofonzugriff auf einem echten iPhone wurden am 20.11.2026 bestätigt. Das ist **kein** KI-Inferenz-, Artenbestimmungs- oder Genauigkeitstest.
- [ ] Kein freigegebenes Modellgewicht, kein vollständiger freigegebener Trainingsbestand und keine unabhängig geprüften KI-Ergebnisse. Training und KI-Feldfreigabe bleiben gesperrt.
- [ ] Öffentliche Pages-Veröffentlichung bleibt deaktiviert. Impressum und Datenschutzhinweise enthalten noch nicht bestätigte Betreiber-/Kontaktangaben.
- [ ] Die Hauptbranches beider Repositories sind weiterhin ungeschützt; Branch-Protection- und Ruleset-Schreibrechte sind über die verbundene GitHub-Integration nicht verfügbar.


## Aktualisierung – 23.11.2026

- [x] Lokaler Feldaufnahme-Workflow in der PWA: manuelle Mehrfachklassifikation nach den sieben unveränderten Taxonomie-Slugs oder explizites Negativbild (`labels: []`); JPEG/JPG, PNG, WebP bis 8 MB.
- [x] Bilder bleiben lokal in IndexedDB. Jede Aufnahme startet ungeprüft; ZIP-Export (`images/` + `annotations.jsonl`) erfordert getrennte manuelle Bild-/Labelprüfung und ausdrückliche Nutzerattestierung. Freitextquelle und Rechte-/Nutzungsangabe sind Nutzereingaben, keine Belege oder unabhängige Rechteprüfung.
- [x] ZIP-Format-Roundtrip mit Mehrfachlabel- und Negativbildfixtures gegen `training/multilabel_dataset.py` im BeeKeeper3000-Hauptzweig geprüft. PR #297 ist gemergt; der Monitor pinnt jetzt unveränderlich BeeKeeper3000-Commit `2d32e037bcbfec7e60e9f952cc3309001edf12f5`. Dessen öffentlicher `scripts/import_mobile_export.py` verarbeitet weiterhin ein separates Metadatenereignis-Format.
- [x] Browser-Tests: vollständiger Chromium-Lauf 34/34; Feldexport gegen den Branch-Validator 4/4 in Chromium und 4/4 in WebKit/iPhone-Emulation; lokale/Partner-Fixtures 7/7. PWA-Static-/Offline-Deployment-Verträge erfolgreich.
- [x] Grundlegender Kamera- und Mikrofonzugriff auf einem echten iPhone am 20.11.2026 bestätigt; dies prüft keine KI-Erkennung. [ ] Vollständiger iPhone-Feldaufnahme-/ZIP-Export-Roundtrip und Langzeittest sind noch nicht belegt; HEIC wird abgelehnt.
- [ ] Kein realer freigegebener annotierter Bildbestand, kein Training, keine Modellgewichte und keine eigene KI-Inferenz. Erkennungsqualität und Feldfreigabe bleiben offen.
- [ ] Öffentlicher Pages-Deploy bleibt deaktiviert; keine Veröffentlichung oder Live-Feldaufnahme aus diesem Statusbericht abgeleitet.

## Aktualisierung – 22.11.2026

- [x] npm-Abhaengigkeiten reproduzierbar fixiert: `package-lock.json` (Lockfile v3) enthaelt `@playwright/test`, `playwright` und `playwright-core` exakt in Version 1.65.1. Installationspruefung mit `npm ci` und `npm ls --all` erfolgreich.
- [x] npm-Sicherheitspruefung in Gesamttest, Chromium- und WebKit-Workflow aufgenommen. Der abschliessende PR-Testlauf [44997049189](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/44997049189) meldete **0 bekannte npm-Schwachstellen**; der Gate-Level ist high.
- [x] Woechentliche Dependabot-Updates fuer npm und GitHub Actions aktiviert.
- [x] Playwright 1.65.1 und versionsgleiche Browser-Container in den Browser-Workflows getestet. Im PR-Gesamttest [#878](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45009893327) waren Chromium, Safari/WebKit (18), iPhone-WebKit-Emulation (18), Bildimport-/Lizenzregressionen, Taxonomie, Modell-/Freigabegates und die repo-übergreifende Bridge-Integration erfolgreich.
- [x] Echter Originalbild-Artefaktpfad in GitHub Actions geprueft: [Artefaktlauf #24](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45009893249). 94 von 94 Originaldateien bestanden Bytezahl-/SHA-256-Pruefung; 94 Manifestzeilen; 938 Galerieeintraege ueber sechs Seiten; keine generischen Urheber-Platzhalter.
- [x] Repo-uebergreifende BeeKeeper3000-Bridge-, Offline-Outbox- und HTTP-Recovery-Pruefungen im PR-Gesamttest #878 erfolgreich.
- [x] PR [#267](https://github.com/simonthomas-ai/Beekeeper-Monitor/pull/267): GBIF-Galerie- und Review-Importer-Regressionen sind verpflichtender Bestandteil des Gesamttests.
- [x] PR [#268](https://github.com/simonthomas-ai/Beekeeper-Monitor/pull/268): GBIF-Review-Queue wird aus demselben begrenzten Byte-Snapshot geparst und gehasht; doppelte CSV-/JSON-Schlüssel und fehlerhafte Zeilen werden abgewiesen.
- [x] PR [#269](https://github.com/simonthomas-ai/Beekeeper-Monitor/pull/269): Pages-Auditor prüft lokale Originale per No-Follow-Datei-Handle; Manifest-/Galerieeingaben sind größenbegrenzt und streng geparst. 22 Auditor-Regressionstests erfolgreich.
- [x] GBIF-Regressionen erfolgreich: Discovery 12/12, Galerie 12/12, Review-Importer 21/21.
- [x] BeeKeeper3000 PR [#99](https://github.com/simonthomas-ai/BeeKeeper3000/pull/99) und PR [#103](https://github.com/simonthomas-ai/BeeKeeper3000/pull/103) integriert: Datenschutzsperre deckt camelCase-/Trennzeichen-Aliase, NFKC-Kompatibilitätszeichen und verbleibende nicht-ASCII-basierte Feldnamen ab; Hauptzweig-CodeQL erfolgreich.
- [x] BeeKeeper3000 PR [#104](https://github.com/simonthomas-ai/BeeKeeper3000/pull/104) integriert: lokale Medien-Dateiidentität einschließlich Nachprüfung nach dem Lesen; Windows-Pfad-/Junction-Behandlung korrigiert. Linux- und Windows-Medienimporttests erfolgreich.
- [x] BeeKeeper3000 PR [#105](https://github.com/simonthomas-ai/BeeKeeper3000/pull/105) integriert: checksum-geprüfter NMEA-0183-GNSS-/Heading-Adapter, lokale Koordinatenhaltung, unbestätigte Bearing-Ereignisse und MeshCore-Signaturintegration.
- [x] BeeKeeper3000 PR [#107](https://github.com/simonthomas-ai/BeeKeeper3000/pull/107) integriert: NMEA-Parser- und Fake-Serial-Regressionssuite läuft zusätzlich unter Windows; Linux-/Windows-Qualitätsprüfungen und CodeQL erfolgreich.
- [x] Cross-Repository-Workflow erstmals per Monitor PR [#271](https://github.com/simonthomas-ai/Beekeeper-Monitor/pull/271) auf einen unveränderlichen BeeKeeper3000-Commit gepinnt; die Versionsbindung wird bewusst nach erfolgreichen Partner-CI-Läufen aktualisiert.
- [x] BeeKeeper3000 PR [#101](https://github.com/simonthomas-ai/BeeKeeper3000/pull/101) ist integriert: lokaler, ausdrücklich ausgewählter Bild-/Videoimport mit Pfad-/Symlink-, Dateiidentitäts-, Größen-, Pixel-, Frame- und Dauergrenzen. Nur sechs unbestätigte Metadatenfelder gehen in die lokale SQLite-Outbox; kein Medien-Upload und keine automatische Synchronisierung.
- [x] BeeKeeper3000 main commit `3b4f8953c7e82ce96010f5095577830ce90e8361` hat nach Merge Quality Gates [#45016389940](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/45016389940) und CodeQL [#45016389962](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/45016389962) erfolgreich bestanden; enthalten sind Linux-/Windows-Medien- und NMEA-Tests sowie Python-/JavaScript-CodeQL.
- [x] Monitor PR [#275](https://github.com/simonthomas-ai/Beekeeper-Monitor/pull/275) ist gemergt: der Cross-Repository-Workflow pinnt jetzt unveränderlich BeeKeeper3000 main `3b4f8953c7e82ce96010f5095577830ce90e8361`. HTTP-/Bridge-/Replay-Integration [#45016601041](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45016601041) und der vollständige PR-Gesamttest [#45016601035](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45016601035) erfolgreich.
- [x] Post-merge-Prüfung für Monitor main commit `9b7a623e477cdd2d01c604a5c75eb383153cdb2a` erfolgreich: Gesamttest [#45016761916](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45016761916), Repository-Integration [#45016761891](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45016761891), privater PWA-Build [#45016761905](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45016761905) sowie BeeKeeper3000-Bridge-Integration; alle vier Checks erfolgreich.
- [x] Offene Dependabot-PRs in beiden Repositories geprüft: am 22.11.2026 keine offenen Dependabot-PRs. Neue Bot-PRs müssen weiterhin einzeln mit ihren eigenen CI-Läufen geprüft werden.
- [ ] Oeffentlicher Pages-Deploy bleibt deaktiviert. Impressum und Datenschutzhinweise enthalten weiterhin offene Betreiber-/Kontaktangaben; keine Veroeffentlichung ohne vollstaendige rechtliche Pruefung und ausdrueckliche Freigabe.
- [ ] **KI-Status bleibt BLOCKIERT:** Das reale Trainingsdatenverzeichnis `datasets/beekeeper` fehlt; `training/reviewed-annotations.json` mit fachlich bestaetigten Annotationen fehlt ebenfalls. Keine freigegebenen Modellgewichte, keine gemessene Erkennungsgenauigkeit und keine Feldfreigabe.


Letzte Bestandsaufnahme: 22.11.2026. Aktuelle Hauptzweig-Commits: BeeKeeper3000 `7c1379793eed98900dfea22968f6e0c3dab42d07`; Beekeeper-Monitor `702f55e642c077d42537983c5c0f45bee450e2be`. Der letzte hier einzeln nachgeprüfte [Gesamttest #896](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45034307634) gehört zum PR-Commit `bb23a922069c2ad6a8e684c0d6fe1c9f0496648d`: beide Jobs erfolgreich. Ein separater erfolgreicher Workflowlauf für den nachfolgenden Monitor-Merge-Commit `702f55e` ist damit **nicht** belegt. Die Bridge-Integration ist absichtlich auf den zuvor geprüften BeeKeeper3000-Commit `3b4f8953c7e82ce96010f5095577830ce90e8361` gepinnt; das ist nicht der aktuelle BeeKeeper3000-Hauptzweig. Die Trainingsdaten- und Annotationsschritte nutzen `continue-on-error`; ihre grünen Schrittanzeigen belegen keine Freigabe. Feld-, KI-, Datenschutz- und Rechtsfreigaben bleiben offen.

> Die folgenden früheren Abnahmenachweise dokumentieren die jeweils genannten Teststände. Sie sind keine automatische Aussage über den aktuellen Live-Deployment- oder Feldstatus.

## Aktuelle Aktualisierung – 21.11.2026

- [x] PWA-Sicherungsimport gehärtet: PR [#202](https://github.com/simonthomas-ai/Beekeeper-Monitor/pull/202) in `main` übernommen. Der Import validiert die Sicherung vor dem Schreiben, lehnt doppelte IDs und aktive SVG-Inhalte ab und übernimmt neue Datensätze in einer einzigen IndexedDB-Transaktion. Vorhandene Datensätze werden nicht überschrieben.
- [x] PR [#203](https://github.com/simonthomas-ai/Beekeeper-Monitor/pull/203): exakt dekodierte 8-MiB-Bildgrenze beim Restore und präzisierte Deployment-/Statusdokumentation.
- [x] PR [#204](https://github.com/simonthomas-ai/Beekeeper-Monitor/pull/204): veraltete Chromium-/WebKit-Assertions an die neuen Statusmeldungen angepasst.
- [x] Validator und Regressionstests für PNG, JPEG, WebP, GIF, AVIF, HEIC und HEIF ergänzt; der Import begrenzt die dekodierte Bildgröße auf 8 MiB.
- [ ] Aktuelle GitHub-Pages-Veröffentlichung für den neuesten `main`-Stand ist **nicht nachgewiesen**. `impressum.html` und `datenschutz.html` enthalten weiterhin Betreiber-/Kontakt-Platzhalter. Der Veröffentlichungsworkflow sperrt solche Inhalte absichtlich. Die README-Adresse ist daher nur die vorgesehene URL; sie belegt nicht, dass der aktuelle Quellstand live ist.
- [ ] Post-Merge-Verifikation für PR #204: Die vorherigen Läufe [Browser #44903499784](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/44903499784) und [WebKit/iPhone #44903499890](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/44903499890) scheiterten ausschließlich an veralteten Text-Erwartungen in `tests/browser.spec.cjs` (3 Assertions je Engine). PR #204 aktualisiert diese Erwartungen. Ein neuer erfolgreicher Lauf auf dem anschließenden `main`-Commit ist noch nicht dokumentiert.
- [ ] Modell-Readiness bleibt bewusst blockiert: Der Gesamttest [#44903499860](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/44903499860) meldete 0 Bilder/Labels in train/val/test, kein Provenienzmanifest und keine fachlich freigegebenen Annotationen. Die Trainingsfreigabe darf nicht durch Beispieldaten oder abgeschwächte Gates künstlich grün gemacht werden.
- [ ] Schutzregeln für `main` bleiben ein offener Administrationspunkt; siehe [BeeKeeper3000 Issue #84](https://github.com/simonthomas-ai/BeeKeeper3000/issues/84), das beide Projekt-Repositories betrifft.

## Historischer Software- und Feldstatus

Die nachfolgenden Häkchen beziehen sich auf die dokumentierten Läufe und Tests vom 20.11.2026 und frühere Nachweise. Sie ersetzen nicht die offenen Freigabegates weiter unten.

## Automatisierte Softwareprüfung
- [x] Reale lokale Softwarestrecke Quelle → Node-Bridge → authentifizierter Monitor-HTTP-Eingang → SQLite-Speicher per End-to-End-Test geprüft
- [x] 205 Ereignisse über Cursor-Seiten 100/100/5 zugestellt
- [x] Bridge-Neustart mit gespeichertem Cursor geprüft; keine zusätzliche Zustellung
- [x] Vollständiger Replay geprüft; 205 Wiederholungen führten weiterhin zu nur 205 gespeicherten Ereignissen
- [x] Prüft, dass Bild-, Audio- und GPS-Daten nicht an den Monitor weitergereicht werden und KI-Kandidaten unbestätigt bleiben
- [x] Python-/Integrations-, Browser- und WebKit-/iPhone-Emulationstests im GitHub-CI erfolgreich
- [x] Historischer PWA-Deployment-Workflow auf GitHub Pages war für einen früheren Stand erfolgreich; nicht als Nachweis für den aktuellen `main`-Stand verwenden
- [x] Per-Bild-Provenienz-Gate: SHA-256, Quellen-URL, konkrete Medienlizenz, Attribution, Gruppen-Split, geprüfte Art- und Boxannotation
- [x] Trainingsfreigabe blockiert unbekannte, NC-/ND- oder unvollständig belegte Medienrechte
- [x] Trainingsvalidierung prüft sieben Klassen, Bild-/Label-Abgleich, Bounding-Box-Grenzen und Split-Leckage
- [x] Lokale, abschaltbare Schwellwert-Warnung für Velutina-Kandidaten (Regeln per Node-Test geprüft; nur bei geöffneter, verbundener Seite; immer als unbestätigter Verdacht gekennzeichnet)

## Derzeitige Detektor-Aufgabe

Der aktuelle Kameradetektor ist als **ein experimenteller siebenklassiger Insekten-Detektor** für den Velutina-Einsatz konzipiert:

1. vespa_velutina
2. vespa_crabro
3. other_vespidae
4. apis_mellifera
5. bombus_spp
6. syrphidae
7. other_insect

Die sieben Kategorien sind eine vorläufige technische Taxonomie. Die Softwareverträge, Manifestprüfung und Trainings-Gates sind implementiert. Das ist **kein Nachweis einer einsatzfähigen KI**.

- [ ] Vollständiger, lizenziell freigegebener und menschlich annotierter siebenklassiger Bildbestand
- [ ] Unabhängig geprüfte Modellgewichte mit geklärter Lizenz und reproduzierbarem SHA-256
- [ ] Unabhängiger Testbestand aus unbekannten Standorten, Kameras und Aufnahmebedingungen
- [ ] Je Klasse Präzision, Recall, Konfusionsmatrix und Konfidenzintervalle
- [ ] Falschalarme und übersehene Tiere pro Stations-/Betriebszeit messen
- [ ] Schwellwerte anhand eines separaten Validierungsbestands kalibrieren
- [ ] Entomologische Prüfung der schwierigen Verwechslungsklassen

Varroa, Drohnenbrut, Pollen, Schwarm und Königin sind andere Bildaufgaben. Sie gehören nicht in diesen siebenklassigen Insekten-Detektor und benötigen je eine eigene Datengrundlage, Modellfreigabe und Abnahme.

## Noch nicht auf realen Geräten oder im Feld abgenommen

- [ ] Installer auf einem echten Raspberry Pi / Debian-Gerät installiert, aktualisiert und zurückgerollt
- [ ] Windows-Station mit realer Kamera und freigegebenem ONNX-Modell im Dauerbetrieb geprüft
- [ ] Kamerawinkel, Entfernung, Beleuchtung, Regen, Gegenlicht, Nachtbetrieb und saisonale Bedingungen erfasst
- [ ] PWA auf echten iPhones und Android-Geräten installiert und bedient
- [ ] Offline-Protokollierung, Wiederanlauf und Wiederherstellung auf realen Geräten geprüft
- [ ] Restore-Drill auf einer produktionsähnlichen Kopie aller Stationsdaten einschließlich Bridge-Checkpoint durchgeführt
- [ ] MeshCore mit echten Geräten, Antennen und mehreren Stationen über eine dokumentierte Feldstrecke geprüft
- [ ] Funkreichweite, Airtime, Energiebedarf und zulässige Funkparameter am Einsatzort geprüft
- [ ] Triangulation anhand bekannter, vermessener Zielpositionen und kalibrierter Peilungen validiert
- [ ] Unabhängiger Datenschutz- und Sicherheitstest abgeschlossen
- [ ] Rollen, Speicherfristen, Export/Löschung, Backups, Zugriffe und Vorfallabläufe organisatorisch geprüft
- [ ] Codeberg-Synchronisierung eingerichtet und getestet
- [ ] Pilotbetrieb an mehreren voneinander unabhängigen Standorten abgeschlossen und ausgewertet

## Installations- und Betriebshinweise

BeeKeeper3000 enthält einen Windows-Launcher und einen Linux/systemd-Basisinstaller für Monitor, Quelljournal und Bridge. Die GitHub-CI validiert die Skripte, die Struktur, den Windows-Backup-/Restore-Test mit synthetischen Daten sowie die Linux-Voraussetzungs- und Service-Hardening-Prüfungen.

Diese CI-Ergebnisse sind keine Installation auf dem Nutzer-PC, keinem echten Raspberry Pi und kein physischer Restore-Drill. Kamera und MeshCore werden durch den Linux-Basisinstaller absichtlich nicht automatisch aktiviert.

**Gesamtstatus:** Die lokale Software- und Monitor-Übertragung ist automatisiert geprüft. Kamera-/KI-Qualität, reale Stationen, MeshCore, Triangulation, Datenschutz-Feldfreigabe und Pilotbetrieb bleiben offen. Die Anwendung darf bis zur Abnahme nur als Beobachtungs- und Suchhinweissystem, nicht als bestätigende Artbestimmung oder Grundlage für Nestzerstörung verwendet werden.


## Verifizierte Aktualisierung – 28.11.2026, 16:00 UTC

### Aktuelle Hauptzweige und CI

- Beekeeper-Monitor `main`: `48926a32198133f85b84810930625a8148f9cab2`. Post-Merge-Gesamttest [#46136496997](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46136496997), CodeQL [#46136497039](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46136497039) und Download-Policy-Test [#46136497052](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46136497052): erfolgreich.
- BeeKeeper3000 `main`: `7008025e96d65a4330ad699e96a0327ceee6ab48`. Quality Gates [#46157417753](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46157417753), Network Tests [#46157417775](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46157417775), CodeQL [#46157417742](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46157417742) und Supply Chain [#46157417741](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46157417741): erfolgreich.
- BeeKeeper PR [#162](https://github.com/simonthomas-ai/BeeKeeper3000/pull/162) ist in Main integriert. Der neue read-only Outbox-Preflight zählt nur aggregierte Herkunftsstatus und verändert keine Datenbank.

### Neue Pfad-Härtung in Prüfung

- BeeKeeper PR [#163](https://github.com/simonthomas-ai/BeeKeeper3000/pull/163), Head `320787bb12d5eb00d66359e751df498361a8ec0d`, bleibt Draft.
- Bisherige Prüfung des Preflight-Tools hat nur den finalen Datenbankpfad auf Symlinks geprüft. PR #163 prüft nun auch übergeordnete Pfadkomponenten sowie WAL-/Rollback-Journal-Sidecars auf Symlinks und – sofern von Python unterstützt – Windows-Junctions.
- Regressionstests für finalen Pfad, symlinked Parent-Verzeichnis und symlinked WAL-Sidecar bestehen in den Linux- und Windows-CI-Logs.
- Quality Gates [#46161717873](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46161717873), Network Tests [#46161717775](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46161717775), CodeQL [#46161717817](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46161717817) und Supply Chain [#46161717763](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46161717763): erfolgreich. Der PR ist nicht gemergt.

### Herkunfts- und Bridge-Integration

- BeeKeeper PR [#158](https://github.com/simonthomas-ai/BeeKeeper3000/pull/158) bleibt Draft auf `22a3bf464f1c566acfae78899afcab2272323f5c`. Er erzwingt explizites `origin=camera`, quarantänisiert `legacy_unverified` und verhindert die automatische Hochstufung lokaler Medien.
- PR #158 basiert noch auf `928e3262a15d3d70a69cc893dbc04280455fa16b`; BeeKeeper-main ist inzwischen bei `7008025e96d65a4330ad699e96a0327ceee6ab48`. Der Commitvergleich meldet den PR als 57 Commits ahead und 1 Commit behind Main; der gemeinsame Merge-Base ist weiterhin `928e3262a15d3d70a69cc893dbc04280455fa16b`. Vor einer Integration ist ein aktualisierter Vergleich sowie eine Kompatibilitätsprüfung mit echten Altstationen nötig.
- Monitor PR [#378](https://github.com/simonthomas-ai/Beekeeper-Monitor/pull/378) prüft den gepinnten PR-#158-Head repositoryübergreifend; Gesamttest, CodeQL und beide Bridge-/Integration-Workflows waren erfolgreich. Der PR bleibt Draft und darf nicht als Main-Integration interpretiert werden.

### Deployment, Administration und Artefakte

- Repository-Metadaten: Monitor `has_pages=true`, BeeKeeper3000 `has_pages=false`; beide Repositories sind öffentlich.
- Monitor `.github/workflows/pages.yml` ist ein manueller Verify-only-Workflow ohne Pages-Konfiguration, Upload- oder Deploy-Aktion. `private-pwa.yml` staged nur auf einem ephemeren Runner und lädt kein Vorschauartefakt hoch.
- Die Pages-Quellkonfiguration und der aktuell ausgelieferte Live-Inhalt konnten über die verfügbare Schnittstelle nicht gelesen bzw. bestätigt werden. `has_pages=true` bedeutet, dass die Repository-Pages-Einstellung aktiviert ist; die Workflow-Sperre schaltet diese Einstellung nicht ab. Kein Deployment wurde in dieser Runde ausgelöst.
- Beide `main`-Branches melden `protected=false`; erforderliche Statuschecks sind aus. Die verfügbare GitHub-Schnittstelle bietet keine Branch-Protection-Schreibaktion. Keine Umgehung versucht.
- BeeKeeper-Main-Supply-Chain-Lauf #46157417741 erzeugte sechs SBOM-/Vulnerability-Report-Artefakte, Ablauf 05.12.2026. Diese enthalten Dependency-/SBOM-Berichte, keine Trainingsbilder, Modellgewichte oder privaten Stationsdaten.
- Historische Monitor-Actions-Artefakte wurden in dieser Runde nicht vollständig enumeriert oder gelöscht. Die Altbereinigung bleibt offen.

### Modell-, Lizenz-, Datenschutz- und Feldstatus

- Beide Repository-Metadaten melden `license=null`; beide Root-`LICENSE`-Dateien fehlen. BeeKeeper `LICENSES.md` ist ausdrücklich ein vorläufiges Engineering-Inventar, keine Gesamtfreigabe.
- Monitor `models/candidates.json` enthält sechs externe Modellkandidaten; alle stehen auf `rights_and_runtime_pending`. Keine Gewichte und kein vollständiger freigegebener Realbild-Datensatz sind vorhanden.
- `datasets/beekeeper/` und `training/reviewed-annotations.json` fehlen weiterhin. Modelltraining, Annotationen und KI-Freigabe bleiben blockiert. Die unterschiedlichen Modellverträge `[1,7]` und `[1,9,8400]` sind nicht durch einen validierten produktiven Adapter verbunden.
- IndexedDB und lokale SQLite-Daten sind nicht zusätzlich anwendungsseitig verschlüsselt. JSON-Exporte können Fotos und GPS enthalten. Impressum und Datenschutzhinweise enthalten noch nicht bestätigte Betreiber-/Kontakt-/Rechtsgrundlagen-Platzhalter.
- Keine physische Raspberry-Pi-/Kamera-/Dauerbetriebsabnahme, kein unabhängiger Feld-Holdout und keine 99-%-Erkennungsleistung nachgewiesen. Software-CI ist kein KI- oder Feldfreigabenachweis.
- Keine privaten Kamera-/Audiodaten, GPS-Koordinaten oder Secrets übertragen; keine ungeprüften Gewichte oder Trainingsdaten geladen; kein öffentliches Deployment ausgelöst.


---

## Automatischer Audit-Snapshot – 28.11.2026 (nach Merge BeeKeeper PR #163 und Schema-Regression PR #164)

- **BeeKeeper3000 main:** `d7c5b168f97e6ed7fd333e155f97315239f3328f`. PR [#163](https://github.com/simonthomas-ai/BeeKeeper3000/pull/163) ist tatsächlich gemergt. Der read-only Outbox-Preflight prüft jetzt alle Pfadkomponenten sowie WAL-/Rollback-Journal-Symlinks/Junctions. Post-Merge-Läufe auf exakt diesem Main-Commit: Quality Gates [#46162933640](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46162933640), Network Tests [#46162933607](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46162933607), CodeQL [#46162933571](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46162933571) und Supply Chain [#46162933568](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46162933568): alle abgeschlossen/erfolgreich.
- **Neue Outbox-Schema-Lücke:** Der Preflight prüfte bislang mit `PRAGMA table_info()` nur, ob `event_id` und `payload_json` vorhanden sind. Das blendet generierte Spalten aus und unterscheidet virtuelle Tabellen nicht zuverlässig von normalen Tabellen. Ein andersartiges SQLite-Objekt konnte daher als kompatible Outbox eingestuft werden.
- **BeeKeeper PR #164 Draft:** [PR #164](https://github.com/simonthomas-ai/BeeKeeper3000/pull/164), Head `fa596cc5dd72e52050d5740828078ac1bd45cfc1`. Der Preflight verlangt jetzt eine gewöhnliche Drei-Spalten-Tabelle über `PRAGMA table_list` und prüft mit `PRAGMA table_xinfo` exakt die Spalten-/Typ-/PK-/NOT-NULL-/Hidden-Merkmale des `SQLiteOutbox`-Schemas. Neue Regressionen: generierte Zusatzspalte und FTS5-Virtual-Table namens `outbox`.
- **PR #164 CI auf finalem Head:** Quality Gates [#46167165386](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46167165386) – 4/4 Jobs erfolgreich; Network Tests [#46167165334](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46167165334) – 3/3 Jobs erfolgreich; CodeQL [#46167165409](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46167165409) – beide Analysen erfolgreich; Supply Chain [#46167165348](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46167165348) – 5/5 Jobs erfolgreich. Camera runtime safety: 107 Tests, darunter beide neuen Schema-Regressionen; Network-Python: 114 Tests; Station-Doctor: 11 Tests; Bridge: erfolgreich. Alle vier Artefaktlisten des finalen Heads sind leer.
- **Fehler und Nachbesserung offengelegt:** Der erste Quality-Gates-Lauf auf dem Zwischencommit `9bf8ca5`, [#46167051676](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46167051676), schlug fehl, weil der Test einen anderen, aber sachlich korrekten Fehlertext erwartete. Die Fehlermeldung wurde vereinheitlicht und der Regressionstest angepasst. Der abschließende Lauf auf `fa596cc` ist vollständig grün; der Zwischenfehler wird nicht als Erfolg gezählt.
- **BeeKeeper PR #158 bleibt Draft:** Head `22a3bf464f1c566acfae78899afcab2272323f5c`, Basis weiterhin `928e3262a15d3d70a69cc893dbc04280455fa16b`. Gegen aktuellen Main `d7c5b168` ist der Branch 57 Commits ahead und 4 behind, Status `diverged`. Die geänderten Dateien überschneiden sich mit dem neuen Main nur bei `docs/NO-MODEL-FIELDTEST.md`; vor einer späteren Integration ist ein kontrollierter Branch-Update mit Dokumentabgleich und erneuter CI nötig. Kein Merge ohne Backup-/Altstations-Kompatibilitätsprüfung. `origin` bleibt clientgeliefertes Routing-Metadatum, keine kryptografische Producer-Attestierung.
- **Monitor:** Main bleibt `48926a32198133f85b84810930625a8148f9cab2`. Draft [#378](https://github.com/simonthomas-ai/Beekeeper-Monitor/pull/378) testet weiterhin den BeeKeeper-PR-#158-Head `22a3bf4`; er ist kein Main-Integrationsnachweis. Draft [#377](https://github.com/simonthomas-ai/Beekeeper-Monitor/pull/377) enthält diesen Audit-Snapshot.
- **Deployment:** Die aktuell gelesene `.github/workflows/pages.yml` enthält weder `upload-pages-artifact` noch `deploy-pages` oder eine andere Deploy-Aktion; sie staged lokal und endet vor Veröffentlichung. Der letzte bekannte Repository-Metadatenbefund war Monitor `has_pages=true`, BeeKeeper `has_pages=false`; Pages-Quelle und Live-Auslieferung konnten über die verfügbare Schnittstelle in diesem Lauf nicht erneut verifiziert werden. `impressum.html` und `datenschutz.html` enthalten weiterhin Platzhalter; der Verify-Workflow hat dafür einen fail-closed Gate. Kein Deployment ausgelöst.
- **Lizenz/Daten:** Root-`LICENSE` liefert in beiden Repositories 404; Repository-Metadaten melden `license=null`. BeeKeeper `LICENSES.md` ist ein vorläufiges Engineering-Inventar, keine Gesamtfreigabe. Die sechs Monitor-Modellkandidaten bleiben `rights_and_runtime_pending`; keine Gewichte und kein vollständiger freigegebener Realbild-Datensatz vorhanden. `datasets/beekeeper/` und `training/reviewed-annotations.json` fehlen weiterhin.
- **Datenschutz/Feld:** Browser-IndexedDB und lokale SQLite-Daten sind nicht zusätzlich anwendungsseitig verschlüsselt; JSON-Exporte können Fotos/GPS enthalten. Keine private Kamera-/Audio-/GPS-Daten oder Secrets übertragen. Keine physische Raspberry-Pi-/Kamera-/Dauerbetriebsabnahme, kein unabhängiger Feld-Holdout und keine 99-%-Erkennungsleistung nachgewiesen. Software-CI bleibt getrennt von KI-/Feldfreigabe.
- Kein Modell aktiviert, keine ungeprüften Gewichte oder Trainingsdaten geladen, keine öffentlichen Deployments ausgelöst.


### Nachtrag – 28.11.2026: BeeKeeper-PR #164 nach Post-Merge-Prüfung

- BeeKeeper3000 PR [#164](https://github.com/simonthomas-ai/BeeKeeper3000/pull/164) ist als `c84a8fa029ca4c19521307cdcf8887df6d2468ae` in Main gemergt. Der read-only Outbox-Preflight verlangt jetzt eine gewöhnliche Drei-Spalten-Tabelle und prüft das vollständige Schema mit `table_list`/`table_xinfo`; generierte Spalten und virtuelle Tabellen werden abgewiesen.
- Post-Merge-CI auf exakt `c84a8fa`: Quality Gates [#46167572785](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46167572785) – 4/4 erfolgreich; Network Tests [#46167572792](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46167572792) – 3/3 erfolgreich; CodeQL [#46167572805](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46167572805) – Python und JavaScript/TypeScript erfolgreich; Supply Chain [#46167572788](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46167572788) – 5/5 Jobs erfolgreich. Alle vier Artefaktlisten des finalen Heads sind leer, außer dem vorgesehenen Supply-Chain-Lauf mit sechs SBOM-/Vulnerability-Report-Artefakten (Ablauf 05.12.2026); keine Modellgewichte, Trainingsbilder oder Stationsdaten.
- Die Regressionen `test_generated_column_cannot_hide_from_schema_check` und `test_virtual_table_named_outbox_is_rejected` liefen im Linux-Camera-Runtime-Job erfolgreich; 107 Tests insgesamt. Der erste Zwischenlauf war wegen einer zu engen erwarteten Fehlermeldung fehlgeschlagen; nach Korrektur waren PR- und Post-Merge-Läufe vollständig erfolgreich.
- Monitor PR [#377](https://github.com/simonthomas-ai/Beekeeper-Monitor/pull/377), aktualisierter Dokumentations-Head `2513865dc88876aa166ed6dac8f9d6eea7d0bd02`: Ein-Klick-Gesamttest [#46167402276](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46167402276) – 3/3 Jobs erfolgreich; CodeQL [#46167402275](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46167402275) – beide Analysen erfolgreich; Gesamttest-Artefaktliste leer. Der Log bestätigt weiterhin `MODEL_STATUS: failure`, `TRAINING_STATUS: failure`, `ANNOTATIONS_STATUS: failure` und `Freigabestatus: GESPERRT`; es fehlen `datasets/beekeeper/` und `training/reviewed-annotations.json`.
- BeeKeeper PR [#158](https://github.com/simonthomas-ai/BeeKeeper3000/pull/158) bleibt Draft und basiert weiterhin auf `928e326`. Gegen den neuen Main `c84a8fa` ist er 57 Commits ahead und 5 behind, Status `diverged`. Vor Integration ist ein kontrollierter Branch-Update mit Dokumentabgleich und erneuter CI erforderlich; keine Altstations-Kompatibilitätsabnahme vorhanden.
- Kein Modell aktiviert, keine privaten Daten übertragen und kein öffentliches Deployment ausgelöst.


### Administrativer Metadaten-Nachtrag – 28.11.2026

- Die aktuelle Repository-API bestätigt für beide öffentlichen Repositories `permissions.admin=true`, aber auch `license=null`. Die Root-Datei `LICENSE` liefert weiterhin HTTP 404.
- Die aktuelle Repository-API bestätigt Monitor `has_pages=true` und BeeKeeper3000 `has_pages=false`. Damit ist die Monitor-Pages-Funktion weiterhin auf Repository-Ebene aktiviert; die tatsächliche Veröffentlichungsquelle und der Live-Inhalt sind nicht abrufbar. Die gelesene `pages.yml` enthält keine Upload-/Deploy-Aktion, aber das deaktiviert keine branchbasierte Pages-Quelle. Kein Deployment ausgelöst.
- Die Branch-Protection-Leseabfrage für `main` liefert über die verbundene GitHub-Schnittstelle HTTP 403. Trotz der im Repository-Metadatenobjekt ausgewiesenen Admin-Rolle steht hier keine sichere Branch-Protection-Schreibaktion zur Verfügung. Keine Umgehung oder Änderung versucht.


### Nachtrag – 28.11.2026, 18:00 UTC: Herkunfts-PR auf aktuellem Main neu aufgebaut

- BeeKeeper3000-main ist `c84a8fa029ca4c19521307cdcf8887df6d2468ae`. PR [#164](https://github.com/simonthomas-ai/BeeKeeper3000/pull/164) ist gemergt; der read-only Outbox-Preflight prüft das exakte SQLite-Schema sowie Pfad-/Sidecar-Symlinks.
- Der divergierte Draft #158 wurde nach erfolgreichem Ersatz geschlossen (nicht gemergt). Neuer Draft [BeeKeeper PR #165](https://github.com/simonthomas-ai/BeeKeeper3000/pull/165), Commit `b880e0a33f75906371957d0153421db77d158959`, basiert direkt auf `c84a8fa`; Vergleich gegen Main: 1 Commit ahead, 0 behind, 21 erwartete Dateien. Die einzige Überschneidung mit Main war die Feldtestanleitung; der neue Abschnitt wurde mit dem aktuellen Main-Dokument zusammengeführt.
- **PR #165 CI:** Quality Gates [#46172269669](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46172269669) (4/4 Jobs), Network Tests [#46172269664](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46172269664) (3/3), Bridge Security [#46172269733](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46172269733) (Linux/Windows), Windows Launcher [#46172269728](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46172269728), Supply Chain [#46172269734](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46172269734) (5/5) und CodeQL [#46172269704](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46172269704) (Python/JavaScript): alle abgeschlossen/erfolgreich. Alle sechs Artefaktlisten leer. Logs bestätigen Tests für fehlendes/unerlaubtes `origin`, `legacy_unverified`-Quarantäne, Cursor-Fortschritt, atomaren Rollback und explizite Kamera-Outbox-Herkunft. Windows-Backup-Job meldet als Warnung, dass noch kein Bridge-Checkpoint existiert; Backup enthält daher nur Datenbanken. Die plattformabhängigen Skips sind in den Logs ausgewiesen.
- Monitor-Draft [#379](https://github.com/simonthomas-ai/Beekeeper-Monitor/pull/379), Commit `16e37d5fddb5c6b6080e2dcbc290c517b9daebbc`, pinnt beide Cross-Repository-Workflows auf BeeKeeper-PR #165 `b880e0a`. Gesamttest [#46172440329](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46172440329) (3/3 Jobs), Repository-Integration [#46172440433](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46172440433), Integration Contracts [#46172440328](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46172440328) und CodeQL [#46172440374](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46172440374) sind abgeschlossen/erfolgreich; alle vier Artefaktlisten leer. Cross-Repo-Log bestätigt Kamera, manuelle Beobachtung, lokale Medien und Legacy-Quarantäne als getrennte Ereignistypen; der Field-Dataset-Export-Test meldet 13 passed.
- Die E2E-Gesamttest-Jobausgabe enthält drei Python-E2E-Skips, weil der optionale Companion-Node-/Bridge-Pfad in diesem Job nicht vorhanden ist. Die separate Repository-Integration und Bridge-Tests liefen erfolgreich. Im Gesamttest bleiben `MODEL_STATUS=failure`, `TRAINING_STATUS=failure`, `ANNOTATIONS_STATUS=failure`; Freigabestatus bleibt GESPERRT. Es fehlen `datasets/beekeeper/` und `training/reviewed-annotations.json`; die sechs Modellkandidaten bleiben `rights_and_runtime_pending`.
- Der alte Monitor-Draft #378 wurde als veraltet geschlossen (nicht gemergt), ersetzt durch #379.
- **Wichtige Grenze:** BeeKeeper-main akzeptiert bis zu einem späteren Merge von #165 weiterhin fehlendes `origin` mit der Legacy-Defaultannahme `camera`. Daher noch keine Alarm-/Produktivfreigabe. #165 bleibt Draft bis eine gestoppte, gesicherte Stationskopie und installierte Altclients geprüft wurden. `origin` bleibt clientgeliefertes Routing-Metadatum, keine kryptografische Producer-Attestierung.
- Repository-API bestätigt weiterhin: beide Repositories öffentlich, `license=null`, Root-`LICENSE` jeweils 404; Monitor `has_pages=true`, BeeKeeper `has_pages=false`. `pages.yml` ist Verify-only ohne Deploy-Aktion; die tatsächliche Pages-Quelle bleibt unbestätigt. Kein Deployment ausgelöst.
- Keine Modellgewichte, Trainingsbilder, privaten Feldaufnahmen, GPS-Daten oder Secrets heruntergeladen/übertragen. Keine KI aktiviert. Keine physische Kamera-/Raspberry-Pi-/Dauerbetriebsabnahme oder 99-%-Erkennungsleistung nachgewiesen.


### Korrektur – verifizierter Stand 28.11.2026, 19:38 UTC

Dieser Abschnitt ersetzt frühere Statusangaben zu den aktuellen PR-Heads und Main-Revisionen.

#### Tatsächliche Hauptzweige
- Beekeeper-Monitor main: `5948c8845a1ab4b270663ed94241852307e3f6d3`.
- BeeKeeper3000 main: `c84a8fa029ca4c19521307cdcf8887df6d2468ae`.
- BeeKeeper3000 PR #163 (Symlink-/Junction-Prüfung) und PR #164 (exakte SQLite-Schemavalidierung) sind gemergt. PR #164-Main-Commit: `c84a8fa029ca4c19521307cdcf8887df6d2468ae`.

#### Herkunftsbehandlung: PR #158 ersetzt durch PR #165
- BeeKeeper3000 PR #158 wurde geschlossen, nicht gemergt.
- Aktueller Ersatz: [PR #165](https://github.com/simonthomas-ai/BeeKeeper3000/pull/165), Draft, Head `da642367fbfdd4a2ad96f252491451936e2b916e`, Basis Main `c84a8fa`, 1 Commit ahead / 0 behind.
- Auf diesem aktuellen Head erfolgreich: Quality Gates [#46175290267](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46175290267) (4/4 Jobs), Network Tests [#46175290278](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46175290278) (3/3), Bridge Security [#46175290315](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46175290315) (Linux/Windows), Windows Launcher [#46175290276](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46175290276), Supply Chain [#46175290296](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46175290296) und CodeQL [#46175290300](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46175290300).
- Die Änderungen verlangen explizite Kamera-/Manual-Herkunft, normalisieren alte POSTs ohne origin zu `legacy_unverified`, quarantänisieren diese in der Bridge, trennen lokale Medien als `local_media_unverified` und brechen mehrdeutige Outbox-Migrationen ohne Umklassifizierung atomar ab.
- Die Quell- und Bridge-Tests beweisen keine physische Kamera-Herkunft: `origin` bleibt clientgeliefertes Routing-Metadatum, keine kryptografische Producer-Attestierung. Der PR bleibt Draft bis eine gestoppte, gesicherte Stationskopie und installierte Altclients kontrolliert geprüft sind.

#### Monitor-Cross-Repository-Prüfung: PR #379 ersetzt PR #378
- Monitor PR #378 wurde geschlossen, nicht gemergt.
- Aktueller Ersatz: [PR #379](https://github.com/simonthomas-ai/Beekeeper-Monitor/pull/379), Draft, Head `e5ca40a75ae0f6475cbf0c7df946a0268af31cba`, Basis Main `5948c88`, 5 Commits ahead / 0 behind.
- Die Workflow-Pins und Assertionen verwenden den unveränderlichen BeeKeeper-PR-#165-Head `da642367fbfdd4a2ad96f252491451936e2b916e`. Der Branch wurde nach Prüfung des einzigen fehlenden Main-Commits (nur Pins auf BeeKeeper-main) mit Monitor-main zusammengeführt; der PR-Branch behält absichtlich den Draft-Partner-Pin.
- CI auf dem neuen Head: Gesamttest [#46177628638](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46177628638) – 3/3 Jobs erfolgreich; Repository-Integration [#46177628451](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46177628451), Integration Contracts [#46177628430](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46177628430) und CodeQL [#46177628441](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46177628441) erfolgreich. Der Gesamttest erzeugte keine Artefakte.
- Logs bestätigen 14 Outbox-Tests, 37 Bridge-Subtests sowie die Trennung von Kamera, manueller Beobachtung, lokalen Medien und Legacy-Quarantäne. Der Field-Dataset-Export gegen den BeeKeeper-Validator und der synthetische Roundtrip liefen erfolgreich. Keine physische Kamera, Funkhardware oder KI-Inferenz wurde geprüft.

#### Aktuelle Main-CI
- Monitor main `5948c88`: Gesamttest [#46176101024](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46176101024), Repository-Integration [#46176101021](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46176101021) und CodeQL [#46176101145](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46176101145) erfolgreich.
- BeeKeeper3000 main `c84a8fa`: Quality Gates [#46167572785](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46167572785) (4/4), Network [#46167572792](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46167572792) (3/3), CodeQL [#46167572805](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46167572805) und Supply Chain [#46167572788](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46167572788) erfolgreich.

#### Weiterhin offene Freigaben
- Monitor Pages-Metadaten zeigen `has_pages=true`; die Pages-Quelle konnte über die verbundene GitHub-Schnittstelle nicht gelesen werden. `.github/workflows/pages.yml` ist Verify-only ohne Upload-/Deploy-Aktion. Kein Deployment ausgelöst.
- Branch-Protection-Leseabfrage liefert HTTP 403; Rulesets-Abfrage liefert `[]`. Keine Schutzregeländerung versucht.
- Beide Root-`LICENSE`-Dateien fehlen (404), Repository-Metadaten melden `license=null`; BeeKeeper `LICENSES.md` bezeichnet sich selbst als vorläufiges Inventar.
- Die sechs Monitor-Modellkandidaten bleiben `rights_and_runtime_pending`; im BeeKeeper-Fähigkeitskatalog sind acht Funktionen `enabled=false` und `not_validated`. Keine Gewichte oder freigegebenen Realbild-Trainingsdaten im Main. Varroa auf Bienen und Varroa auf Klebebrettern bleiben getrennte Aufgaben.
- Impressum und Datenschutzhinweise enthalten Betreiber-/Kontaktplatzhalter. IndexedDB-/SQLite-Daten und JSON-Exporte können Fotos und GPS enthalten; die Anwendung dokumentiert keine zusätzliche anwendungsseitige Verschlüsselung.
- Es fehlen unabhängiger Feld-Holdout, fachlich geprüfte Annotationen, reale Kamera-/Raspberry-Pi-Abnahme, Dauerbetriebsprüfung und Nachweis einer 99-%-Erkennungsleistung. Software-CI-Grün ist keine KI- oder Feldfreigabe.

#### Nächster sicherer Schritt
Eine gestoppte, lokal geschützte und konsistente Stationskopie mit `camera/audit_outbox_origins.py` read-only prüfen. Bei `BLOCKED_REQUIRES_MANUAL_REVIEW` oder Fehler keine Migration starten. Danach alte Stationsclients kontrolliert testen. Erst nach dieser Hardware-/Altstationsprüfung PR #165 menschlich freigeben; anschließend Monitor-Integration auf den endgültigen BeeKeeper-main-Commit umstellen. Keine automatischen Deployments, Modell-/Datensatzdownloads oder Übermittlung privater Stationsdaten.
