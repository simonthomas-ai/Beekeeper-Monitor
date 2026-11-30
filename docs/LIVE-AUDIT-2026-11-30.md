# VespaGuard – Live-Audit 30.11.2026, 06:09 CET

> Dieser Abschnitt ersetzt die veralteten Statusaussagen des darunter archivierten Snapshots. Alle Aussagen beziehen sich auf die in den verlinkten GitHub-Commits und Actions-Runs verifizierten Stände.

## Aktuelle Hauptzweige

- Beekeeper-Monitor `main`: `71bbf25a36fc1eec2f54d7594f50ef95c9af6f94`.
- BeeKeeper3000 `main`: `9bc0430ab59d2ae9c966fd76fc6848fb11568979` (PR #178 wurde gemergt).
- Beide Repositories sind öffentlich. Beide Main-Branches melden `protected=false`; beide Ruleset-Listen sind leer.

## CI auf den exakten Main-Commits

### Beekeeper-Monitor – `71bbf25a`

- [Ein-Klick-Gesamttest #46331593871](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46331593871): erfolgreich.
- [Repository-Integration #46331593858](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46331593858): erfolgreich.
- [CodeQL #46331593857](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46331593857): erfolgreich.

### BeeKeeper3000 – `9bc0430a`

- [Quality Gates #46355617824](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46355617824): erfolgreich.
- [Network Tests #46355617841](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46355617841): erfolgreich.
- [Bridge Security #46355617838](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46355617838): erfolgreich.
- [Supply Chain/SBOM #46355617821](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46355617821): erfolgreich.
- [CodeQL #46355617813](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46355617813): erfolgreich.

## Herkunftsbehandlung: teilweise behoben, Producer-Vertrag noch offen

BeeKeeper PR [#178](https://github.com/simonthomas-ai/BeeKeeper3000/pull/178) ist in Main gemergt. In `network/source_events.py` wird fehlendes `origin` nun als `legacy_unverified` normalisiert. Der Source-Store setzt serverseitig `origin_explicit`; alte Journal-Zeilen ohne diesen Marker bleiben für die Bridge quarantänisiert. Der Marker beweist nur, dass das Feld im POST vorhanden war, nicht, dass eine echte Kamera oder ein vertrauenswürdiger Producer dahinterstand.

**Noch offen in BeeKeeper-Main:** `camera/outbox.py` und `camera/contracts.py` verwenden weiterhin den alten Sechs-Felder-Vertrag und erzeugen kein explizites `origin`. Die Main-Integration ist daher noch nicht auf den neuen Source-API-Vertrag umgestellt.

BeeKeeper PR [#165](https://github.com/simonthomas-ai/BeeKeeper3000/pull/165):
- aktueller Head `19516f0734c8708ee0c7a69a99f531222775e958`;
- 22 Commits voraus / 0 zurück, GitHub meldet mergeable;
- fünf aktuelle CI-Runs auf genau diesem Commit erfolgreich: [Quality Gates #46357060395](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46357060395), [Network #46357060383](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46357060383), [Supply Chain #46357060399](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46357060399), [Windows Launcher #46357060351](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46357060351), [CodeQL #46357060424](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46357060424).
- Die Kamera-Outbox verlangt explizites `origin=camera`; mehrdeutige Altzeilen werden nicht umklassifiziert und blockieren die Initialisierung fail-closed.
- Draft bleibt bis zur geordneten Stationssicherung und kontrollierten Altclientprüfung. Keine Produktionsmigration.

## Cross-Repository-Integration

Monitor Main pinnt in `cross-repo-integration.yml` und `gesamttest.yml` noch BeeKeeper-Commit `04dd0e531acc3bd63d6fa0b2ea193ad997bae8cf`, also den Stand vor PR #178.

Monitor PR [#407](https://github.com/simonthomas-ai/Beekeeper-Monitor/pull/407) aktualisiert den Pin auf aktuellen BeeKeeper-Main `9bc0430a`. Die Repository-Integration [#46356189744](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46356189744) scheiterte erwartungsgemäß: `camera/outbox.py` weist das Ereignis mit `outbox accepts only the strict source event schema` zurück. Die Fehlermeldung wurde im Joblog verifiziert; der Fix ist nicht, `origin` aus dem Vertrag zu entfernen.

Monitor PR [#397](https://github.com/simonthomas-ai/Beekeeper-Monitor/pull/397):
- aktueller Head `5c0bdc0f3c4173a8dc296c464a952e024dae422f`, 29 Commits voraus / 0 zurück;
- pinnt absichtlich auf BeeKeeper PR #165 Head `19516f0`, nicht auf BeeKeeper-Main;
- aktuelle Läufe erfolgreich: [Repository-Integration #46357270692](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46357270692), [Gesamttest #46357270710](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46357270710), [Integration Contracts #46357270693](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46357270693), [CodeQL #46357270854](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46357270854).
- Joblog bestätigt den exakten Partner-Checkout `19516f0`, 32 Source-API-Tests, 77 Integrationstests, 16 Node-Bridge-Tests, zwei HTTP-Smoke-Tests und den 205-Ereignis-Synthetic-E2E-Test.
- Das ist ein erfolgreicher PR-gegen-PR-Vertragstest, keine erfolgreiche Main-gegen-Main-Integration und kein Feldtest.

BeeKeeper PR #174 ist gegenüber aktuellem Main `9bc0430a` um einen Commit zurück und muss vor einer späteren Freigabe synchronisiert und neu getestet werden.

## Reale Kamera-/Modellintegration

BeeKeeper Issue [#172](https://github.com/simonthomas-ai/BeeKeeper3000/issues/172) bleibt offen. Der vollständige geerbte Hornet3000-C++-Quellbaum und ein realer Kamera-/Modell-Producer sind nicht in den aktuellen BeeKeeper-Source-API-Pfad eingebunden. Die Bridge-/E2E-Prüfung verwendet synthetische Metadaten und Loopback. Keine reale Kamera-Inferenz, Funkstrecke oder Raspberry-Pi-Dauerprüfung ist nachgewiesen.

## KI, Modelle und Datensatzrechte

- Monitor `models/candidates.json` enthält sechs Kandidaten; alle stehen auf `rights_and_runtime_pending`.
- Keine freigegebenen Gewichte, kein freigegebener Trainingsdatensatz und kein unabhängiger Holdout sind vorhanden.
- Der aktuelle Main-Baum enthält kein vollständiges `datasets/beekeeper/` mit Train/Val/Test, Provenienz und geprüften Annotationen.
- Der letzte ausführliche Readiness-Job auf dem vorherigen Main-Stand meldete `MODEL_STATUS=failure`, `TRAINING_STATUS=failure`, `ANNOTATIONS_STATUS=failure`; der Trainings-CLI-Log nennt das fehlende reale Dataset-Verzeichnis. Die Zähl-/Unit-Tests ersetzen keine Datenvalidierung.
- Die Modell-Lizenzprüfung vom 27.11.2026 dokumentiert nur Upstream-Repository-Lizenzdateien und Aufgabenangaben. Sie bestätigt keine Rechte an jedem Trainingsbild oder an den Gewichten. Waspinator bleibt ebenfalls ungeklärt.
- GBIF CC BY 4.0 ist nur ein Taxonomie-/Datenquellenbeleg, keine Bildlizenz.
- BeeKeeper `LICENSES.md` ist ein vorläufiges Engineering-Inventar. Beide Repositories haben keine Root-`LICENSE`; die vollständige Herkunfts-/Copyright-Kette des geerbten Hornet3000-Quellcodes ist nicht abgeschlossen.

Der Kamera-Modellselektor lädt nur den lokalen Kandidatenkatalog; alle Optionen sind deaktiviert und der Status lautet „Kein Modell aktiv“. Die lokale ONNX-Runtime enthält einen absichtlichen Fail-closed-Stub: `loadRuntime()` wirft `KI-Laufzeit nicht freigegeben`; es wird keine externe Runtime nachgeladen. Die vorhandene Runtime-Datei ist außerdem nicht Bestandteil der lokalen PWA-Vorschau-Stagingliste.\n\nKeine Modellgewichte heruntergeladen, keine Trainingsbilder übernommen, keine Inferenz aktiviert. 99-%-Erkennungsqualität ist nicht nachgewiesen.

## Deployment, Datenschutz und Governance

- Monitor-Repository-Metadaten melden `has_pages=true`. Die aktuelle `pages.yml` (Blob `abbf4174`) ist `workflow_dispatch`-Verify-only, staged lokal und enthält keinen Pages-Upload oder Deploy-Schritt. Auch `private-pwa.yml` (Blob `cfe0ae55`) staged nur auf dem ephemeren Runner und enthält keinen Artifact-Upload/Deploy. Ein Branch namens `gh-pages` existiert aktuell nicht; die Pages-Einstellungen/Quelle selbst sind über die verfügbare Verbindung nicht abrufbar, daher kann eine branchbasierte Veröffentlichung aus `main`/einem anderen Ordner nicht ausgeschlossen werden.
- Ein bekannter historischer Actions-Artefakt-Eintrag wurde erneut geprüft: Run [#45803405754](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/45803405754), Artifact `15108012720`, `vespaguard-private-pwa`, 65.655 Bytes, `expired=false`, Ablauf 03.12.2026 10:39:53 UTC. Der Inhalt wurde nicht heruntergeladen. Die ältere Inventur von 164 Artefakten (28.11.) wurde nicht vollständig wiederholt.
- Beide Main-Branches sind `protected=false`; Ruleset-Listen sind leer. Die Branch-Protection-Detailabfrage liefert HTTP 403. Keine administrativen Regeln geändert.
- IndexedDB-/SQLite-Daten sind nicht zusätzlich anwendungsseitig verschlüsselt. JSON-Exporte können Fotos, Freitext und GPS enthalten. Impressum und Datenschutzhinweise enthalten Betreiber-/Kontakt-/Rechtsgrundlagen-Platzhalter.
- Issue [#340](https://github.com/simonthomas-ai/Beekeeper-Monitor/issues/340) hält die ungeklärte Pages-Einstellung fest; Issue [#318](https://github.com/simonthomas-ai/Beekeeper-Monitor/issues/318) hält die erforderliche manuelle Altartefakt-Löschung fest.

## Nächster sicherer Schritt

1. Station geordnet stoppen; konsistente SQLite-Sicherung einschließlich WAL-/Checkpoint-Prüfung erstellen.
2. Ausschließlich die Sicherung mit `camera.audit_outbox_origins` read-only prüfen. Exitcode 2 oder 3: Upgrade stoppen.
3. Altclient-Verhalten klären; erst danach BeeKeeper PR #165 erneut prüfen und über Merge entscheiden.
4. Danach Monitor-Pin auf den endgültigen BeeKeeper-Main aktualisieren und Main-gegen-Main-E2E erneut ausführen.
5. PR #174 nach PR #178 synchronisieren und erneut testen.
6. Erst nach Producer-, Rechte-, Datenschutz- und unabhängiger Feldvalidierung über KI-/Pilotfreigabe entscheiden.

Keine Produktionsdatenbank verändert, keine privaten Fotos/Audio/GPS/Secrets übertragen, keine unfreigegebenen Modelle oder Trainingsdaten geladen, kein öffentliches Deployment ausgelöst.

---

## Historischer Auditstand – 30.11.2026, 02:38 CET

## Verifizierte Hauptzweige

- Beekeeper-Monitor `main`: `71bbf25a36fc1eec2f54d7594f50ef95c9af6f94`.
- BeeKeeper3000 `main`: `04dd0e531acc3bd63d6fa0b2ea193ad997bae8cf`.
- Beide Repositories sind öffentlich. Beide `main`-Branches melden `protected=false`.

## CI auf den exakten Main-Commits

### Beekeeper-Monitor

- [Ein-Klick-Gesamttest #46331593871](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46331593871): erfolgreich.
- [Repository-Integration #46331593858](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46331593858): erfolgreich.
- [CodeQL #46331593857](https://github.com/simonthomas-ai/Beekeeper-Monitor/actions/runs/46331593857): erfolgreich.
- Der Integrationsjob hat den exakten BeeKeeper-Main-Commit `04dd0e531acc3bd63d6fa0b2ea193ad997bae8cf` ausgecheckt. Dataset-Export/Validator-Roundtrip mit synthetischen Fixtures war erfolgreich.

### BeeKeeper3000

- [Quality Gates #46330882243](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46330882243): erfolgreich.
- [Network Tests #46330882218](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46330882218): erfolgreich.
- [CodeQL #46330882222](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46330882222): erfolgreich.
- [Supply Chain/SBOM #46330882262](https://github.com/simonthomas-ai/BeeKeeper3000/actions/runs/46330882262): erfolgreich.

## Sicherheitsblocker: fehlendes `origin` wird weiterhin zu Kamera

Auf BeeKeeper-Main enthält `network/source_events.py` weiterhin `value.get("origin", "camera")`. Der Monitor-Bridge-Mapper enthält ebenfalls einen Kamera-Default für fehlendes `origin`. Das ist nur clientgeliefertes Routing-Metadatum, keine kryptografische Producer-Attestierung.

BeeKeeper PR [#165](https://github.com/simonthomas-ai/BeeKeeper3000/pull/165) enthält die Quarantäne als `legacy_unverified`, ist aber Draft und nicht mergebar: Head `2f6ee4e07b96c724529cfba2ae58b02dc28bce03`, 11 Commits voraus / 2 zurück, `mergeable=false`. Die sechs CI-Gruppen waren auf diesem Head erfolgreich, müssen nach Synchronisierung mit den zwei jüngsten Main-Commits erneut laufen. Keine Stationssicherung und Altclientprüfung belegt; deshalb kein Merge.

## Offene Integrationslücken

- Der vollständige geerbte Hornet3000-C++-Quellbaum ist nicht im BeeKeeper-Repository vorhanden.
- Kein echter Kamera-/Modell-Producer ist automatisch mit der Source-API verbunden (siehe BeeKeeper Issue #172).
- Der Quell-API-/Bridge-E2E-Test verwendet synthetische Daten und Loopback, keine reale Station oder Funkstrecke.
- Monitor PR [#397](https://github.com/simonthomas-ai/Beekeeper-Monitor/pull/397) ist 10 Commits voraus / 2 zurück; Partnerpin noch auf PR #165.
- Monitor PR [#398](https://github.com/simonthomas-ai/Beekeeper-Monitor/pull/398) ist 23 Commits voraus / 2 zurück; Modell-Lizenzkatalog bleibt Draft.

## KI- und Datensatz-Readiness

Im aktuellen Gesamttest #46331593871 sind Software-/Browser-/Bridge-Prüfungen erfolgreich. Der separate Freigabebericht meldet jedoch:
- `MODEL_STATUS=failure`
- `TRAINING_STATUS=failure`
- `ANNOTATIONS_STATUS=failure`
- Train/Val/Test jeweils 0 Bilder und 0 Labeldateien.
- Provenienzmanifest und `training/reviewed-annotations.json` fehlen.

Der Trainings-CLI-Fehler ist ein erwartetes `FileNotFoundError` für das fehlende reale Dataset-Verzeichnis, keine erfolgreich absolvierte Trainingsprüfung. Die 23 offenen Release-Punkte bleiben bestehen. Keine 99-%-Messung, Modellinferenz oder KI-Feldfreigabe.

Alle sechs Modellkandidaten bleiben `rights_and_runtime_pending`. Repository-Lizenzdateien belegen nicht die Rechte an Gewichten oder einzelnen Trainingsbildern. GBIF CC BY 4.0 ist nur die Taxonomiequelle, keine Bildlizenz.

## Datenschutz, Sicherheit und Deployment

- Monitor `has_pages=true`; die geprüfte `pages.yml` führt nur lokale Validierung/Staging aus und enthält keinen Pages-Upload/Deploy-Schritt. Die tatsächliche Pages-Quelle ist nicht verifiziert.
- Keine Pages-Veröffentlichung oder Deployment-Aktion wurde ausgelöst.
- Beide Main-Branches sind ungeschützt (`protected=false`).
- Impressum und Datenschutzhinweise enthalten noch Platzhalter für Verantwortliche, Anschrift, Kontakt und Rechtsgrundlagen. IndexedDB-/SQLite-Daten und JSON-Exporte können Fotos/GPS enthalten und sind nicht zusätzlich anwendungsseitig verschlüsselt.
- Root-Lizenzdateien und vollständige Rechteketten für geerbten Quellcode/Modelle/Daten sind nicht abgeschlossen.

## Nächster sicherer Schritt

Eine Stationsbetreiberin/ein Stationsbetreiber muss die Station geordnet stoppen, eine konsistente SQLite-Sicherung einschließlich WAL-/Checkpoint-Prüfung erstellen und ausschließlich diese Kopie mit dem read-only Outbox-Audit prüfen. Das Audit wurde nur mit synthetischen Fixtures getestet; kein reales Stationsmedium wurde gelesen. Erst nach Altclientprüfung PR #165 synchronisieren und neu testen. Danach Monitor-Pin aktualisieren. KI und produktiver Betrieb bleiben gesperrt.

Keine privaten Stationsdaten, Fotos, Audio, GPS, Secrets, Gewichte oder Trainingsbilder übertragen. Kein Deployment.
