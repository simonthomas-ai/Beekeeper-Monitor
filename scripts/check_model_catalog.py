#!/usr/bin/env python3
"""Offline-only model inventory contract: never downloads or deserializes weights."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "models" / "candidates.json"
REPO_PATTERN = r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+"
HEX40_PATTERN = r"[0-9a-f]{40}"
ALLOWED_TASKS = {"hornet_detection", "varroa_sticky_board", "varroa_on_bee"}
PENDING_STATUS = "rights_and_runtime_pending"
EXECUTION_FIELDS = {"enabled", "active", "inference_enabled", "deployable"}
TOP_LEVEL_FIELDS = {"schema_version", "status", "models"}
MODEL_FIELDS = {
    "id", "task", "upstream", "commit", "path", "bytes", "git_blob",
    "format", "review_status", "license_evidence",
}


def validate(data):
    if not isinstance(data, dict):
        raise ValueError("Model catalog must be a JSON object")
    if set(data) != TOP_LEVEL_FIELDS:
        raise ValueError("Model catalog has unknown or missing top-level fields")
    if type(data.get("schema_version")) is not int or data.get("schema_version") != 2:
        raise ValueError("Unsupported model catalog schema")
    if data.get("status") != "candidates_only_no_execution":
        raise ValueError("Model catalog must be explicitly non-deployable")
    models = data.get("models")
    if not isinstance(models, list) or not models:
        raise ValueError("No models")

    ids = set()
    tasks = set()
    rows = []
    for model in models:
        if not isinstance(model, dict):
            raise ValueError("Each model candidate must be an object")
        if set(model) != MODEL_FIELDS:
            raise ValueError("Model candidate has unknown or missing fields")
        mid = model.get("id")
        if not isinstance(mid, str) or not re.fullmatch(r"[a-z0-9-]+", mid) or mid in ids:
            raise ValueError("Invalid or duplicate model ID")
        ids.add(mid)

        upstream = model.get("upstream")
        if not isinstance(upstream, str) or not re.fullmatch(REPO_PATTERN, upstream):
            raise ValueError("Invalid upstream repository")

        path = model.get("path")
        if (
            not isinstance(path, str)
            or not path
            or path.startswith("/")
            or chr(92) in path
            or chr(0) in path
            or any(part in ("", ".", "..") for part in path.split("/"))
        ):
            raise ValueError("Unsafe model path")

        fmt = model.get("format")
        if not isinstance(fmt, str) or fmt not in ("onnx", "pt") or not path.endswith("." + fmt):
            raise ValueError("Unrecognized model format")
        if type(model.get("bytes")) is not int or not 0 < model["bytes"] < 500_000_000:
            raise ValueError("Invalid model size")
        if not isinstance(model.get("git_blob"), str) or not re.fullmatch(HEX40_PATTERN, model["git_blob"]):
            raise ValueError("Missing Git blob fingerprint")

        commit = model.get("commit")
        if not isinstance(commit, str) or not re.fullmatch(HEX40_PATTERN, commit):
            raise ValueError("Every model candidate requires an immutable 40-character commit pin")
        if model.get("review_status") != PENDING_STATUS:
            raise ValueError("Every candidate must remain explicitly rights/runtime pending")

        evidence = model.get("license_evidence")
        required_evidence_fields = {
            "file_path", "commit", "file_blob", "observed_repository_license",
            "scope", "model_weight_rights", "training_dataset_rights",
        }
        if not isinstance(evidence, dict) or set(evidence) != required_evidence_fields:
            raise ValueError("Every candidate requires pinned repository license-file evidence")
        if evidence.get("file_path") != "LICENSE" or evidence.get("commit") != commit:
            raise ValueError("License evidence must refer to the candidate pinned upstream commit and LICENSE file")
        if not isinstance(evidence.get("file_blob"), str) or not re.fullmatch(HEX40_PATTERN, evidence["file_blob"]):
            raise ValueError("License evidence requires an immutable 40-character Git blob ID")
        observed_license = evidence.get("observed_repository_license")
        if not isinstance(observed_license, str) or not 1 <= len(observed_license.strip()) <= 240:
            raise ValueError("Observed repository license text must be a bounded non-empty description")
        if evidence.get("scope") != "repository_license_file_only":
            raise ValueError("Repository license evidence must retain its limited scope")
        if evidence.get("model_weight_rights") != "unverified" or evidence.get("training_dataset_rights") != "unverified":
            raise ValueError("Repository license evidence must not approve model weights or training datasets")
        if any(key in model for key in EXECUTION_FIELDS | {"sha256", "license_approved"}):
            raise ValueError("Candidate catalog must not contain execution or unverified approval fields")

        task = model.get("task")
        if not isinstance(task, str) or task not in ALLOWED_TASKS:
            raise ValueError("Unknown model task")
        tasks.add(task)
        rows.append((mid, task, fmt, upstream, path, commit))

    if tasks != ALLOWED_TASKS:
        raise ValueError("Required distinct model tasks missing")
    return rows


def main():
    rows = validate(json.loads(CATALOG.read_text(encoding="utf-8")))
    lines = [
        "## Gemeinsame Modellkandidaten-Prüfung (ohne Gewichtsausführung)",
        "",
        "| Modell | Aufgabe | Format | Herkunft | Commit (unveränderlich) | Status |",
        "|---|---|---|---|---|---|",
    ]
    for mid, task, fmt, upstream, path, commit in rows:
        lines.append(
            f"| {mid} | {task} | {fmt} | {upstream}: `{path}` | "
            f"`{commit[:12]}` | {PENDING_STATUS} |"
        )
    lines += [
        "",
        "**Alle Modelle bleiben gesperrt:** Keine Gewichtsdatei heruntergeladen, "
        "keine Modellbytes gehasht, keine Lizenzfreigabe, keine Inferenz und keine Feldvalidierung.",
        "Die Git-Blob-ID ist eine Git-Objekt-ID, kein SHA-256-Nachweis der Modellbytes.",
        "Ein erfolgreicher Katalogtest beweist ausschließlich die konsistente, revisionsgebundene Kandidatenregistrierung.",
        "",
    ]
    output = "\n".join(lines) + "\n"
    print(output)
    import os
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as handle:
            handle.write(output)


if __name__ == "__main__":
    main()
