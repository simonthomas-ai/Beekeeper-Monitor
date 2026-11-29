#!/usr/bin/env python3
"""Resolve a curated priority taxon list against the Catalogue of Life XR via GBIF.

Results are taxonomy candidates, not proof of European presence or model training.
The generated CSV carries checklist attribution separately from the project's
curated seed-list rights status.
"""
import argparse
import csv
import json
import time
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

CHECKLIST = "7ddf754f-d193-4cc9-b351-99906754a03b"
API = "https://api.gbif.org/v2/species/match"

# Dataset-level attribution for the pinned GBIF checklist. This does not grant
# rights to the project's separately curated input CSV, images, or model data.
CHECKLIST_PROVENANCE = {
    "checklist_key": CHECKLIST,
    "checklist_title": "Catalogue of Life Extended Release",
    "checklist_release": "2026-08-26 XR",
    "checklist_doi": "10.48580/dgyy9",
    "checklist_license": "CC BY 4.0",
    "checklist_license_url": "https://creativecommons.org/licenses/by/4.0/",
    "checklist_source_url": f"https://www.gbif.org/dataset/{CHECKLIST}",
    "checklist_citation": (
        "Bánki, O., Roskov, Y., Döring, M., Ower, G., Hernández Robles, D. R., "
        "Plata Corredor, C. A., Stjernegaard Jeppesen, T., Örn, A., Pape, T., "
        "Hobern, D., Garnett, S., Little, H., DeWalt, R. E., Miller, J., "
        "Orrell, T., Aalbu, J., Abbott, J., Abreu, C., Acero P, A., et al. "
        "(2026). Catalogue of Life (2026-08-26 XR). Catalogue of Life "
        "Foundation, Amsterdam, Netherlands. https://doi.org/10.48580/dgyy9"
    ),
    "seed_list_rights_status": "undeclared_pending_review",
    "seed_list_license": "not_declared",
}


def match(name):
    url = API + "?" + urlencode({"scientificName": name, "checklistKey": CHECKLIST})
    req = Request(url, headers={"User-Agent": "VespaGuard-taxonomy-audit/1.0"})
    with urlopen(req, timeout=30) as response:
        result = json.load(response)
    usage = result.get("usage") or {}
    return {
        "matched_name": usage.get("canonicalName", ""),
        "taxon_key": str(usage.get("key", "")),
        "taxon_status": usage.get("status", ""),
        "match_type": result.get("matchType", ""),
        "issues": ";".join(map(str, result.get("issues") or [])),
    }


def audit_rows(rows, pause=0.3):
    """Match rows and attach dataset attribution without conflating seed rights."""
    output = []
    for source_row in rows:
        row = dict(source_row)
        try:
            resolved = match(row["scientific_name"])
            row.update(resolved)
            row["review_status"] = (
                "NEEDS_REVIEW"
                if not resolved["taxon_key"] or resolved["issues"]
                else "MATCHED_NOT_VERIFIED"
            )
        except Exception as exc:
            row.update(
                {
                    "matched_name": "",
                    "taxon_key": "",
                    "taxon_status": "",
                    "match_type": "",
                    "issues": str(exc),
                    "review_status": "API_ERROR",
                }
            )
        row.update(CHECKLIST_PROVENANCE)
        output.append(row)
        time.sleep(pause)
    return output


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="training/european-apiary-priority-taxa.csv")
    parser.add_argument("--output", default="training/european-apiary-taxonomy-audit.csv")
    parser.add_argument("--pause", type=float, default=0.3)
    args = parser.parse_args()
    if args.pause < 0:
        parser.error("--pause must be nonnegative")
    with open(args.input, newline="", encoding="utf-8") as source:
        rows = list(csv.DictReader(source))
    if not rows:
        raise SystemExit("Empty taxonomy seed")
    output = audit_rows(rows, pause=args.pause)
    fields = list(output[0])
    path = Path(args.output)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as target:
        writer = csv.DictWriter(target, fieldnames=fields)
        writer.writeheader()
        writer.writerows(output)
    print(
        f"Audited {len(output)} priority taxa. GBIF checklist attribution is included; "
        "all entries still require expert review for European distribution and image rights."
    )
    if any(row["review_status"] == "API_ERROR" for row in output):
        raise SystemExit("Taxonomy API errors occurred; review output")


if __name__ == "__main__":
    main()
