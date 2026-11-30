#!/usr/bin/env python3
"""Schreibt einen nachvollziehbaren Bericht der autonomen Projektkontrolle."""
import csv
import os
from collections import Counter
from pathlib import Path

results = {
    "Statische App": os.getenv("STATIC_RESULT", "unknown"),
    "Browser-Tests": os.getenv("BROWSER_RESULT", "unknown"),
    "Fotokandidaten-Suche": os.getenv("DISCOVERY_RESULT", "unknown"),
}
readiness = os.getenv("READINESS_RESULT", "unknown")
readiness_labels = {
    "success": "Inventurzählung vollständig; keine Modell-, Genauigkeits- oder Feldfreigabe",
    "failure": "BLOCKIERT — Echtdatensatz-/Provenienzbestand unvollständig oder inkonsistent",
    "skipped": "nicht ausgeführt",
    "cancelled": "abgebrochen",
}
readiness_label = readiness_labels.get(
    readiness, f"unbekannter Status ({readiness}); Modellfreigabe bleibt gesperrt"
)
lines = [
    "# Beekeeper-Monitor: autonome Projektkontrolle",
    "",
    "Geplante wöchentliche oder manuelle Prüfung; keine Aussage zur Produktivreife.",
    "",
]
for name, result in results.items():
    lines.append(f"- {name}: **{result}**")
lines.extend([
    f"- KI-Datenbereitschaft (separate Freigabesperre): **{readiness_label}**",
    "",
])
path = Path("training/inaturalist-review-queue.csv")
if path.exists():
    with path.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    counts = Counter(row["species_candidate"] for row in rows)
    licenses = Counter(row["license"] for row in rows)
    lines.extend(["", f"## Quellenkandidaten: {len(rows)} / 1000 (UNGEPRÜFT)", ""])
    for name in ("Vespa velutina", "Vespa crabro", "Vespula vulgaris",
                 "Vespula germanica", "Apis mellifera", "Bombus terrestris", "Bombus lapidarius"):
        lines.append(f"- {name}: {counts[name]}")
    lines.extend(["", "Lizenzmetadaten:"])
    for name, count in sorted(licenses.items()):
        lines.append(f"- {name}: {count}")
else:
    lines.extend(["", "**Keine CSV-Datei mit Fotokandidaten vorhanden.**"])
lines.extend([
    "",
    "Keine Bilder heruntergeladen oder freigegeben, kein KI-Modell trainiert und keine Erkennungsgenauigkeit zertifiziert.",
    "Ein erfolgreiches Inventar bedeutet nur, dass Zählwerte und Provenienzeinträge vorhanden sind; es ist keine Modellvalidierung.",
    "KI-Bereitschaft ist eine separate Freigabesperre und folgt niemals aus grüner Software-CI.",
    "Diese Steuerung führt keine automatischen Merges durch und versendet keine Nachrichten.",
])
report = "\n".join(lines) + "\n"
print(report)
summary = os.getenv("GITHUB_STEP_SUMMARY")
if summary:
    with open(summary, "a", encoding="utf-8") as output:
        output.write(report)
