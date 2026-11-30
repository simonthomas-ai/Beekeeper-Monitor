# VespaGuard – Live-Audit 30.11.2026, 02:38 CET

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
