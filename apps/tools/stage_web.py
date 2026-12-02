#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Beekeeper3000-Mitwirkende
"""Stellt die Dateien der PWA für die App-Pakete zusammen (Android, Windows, macOS, Linux).

Die Dateiliste ist NICHT neu erfunden, sondern wird aus dem Schritt „Stage public PWA files only“ des Workflows
.github/workflows/pages.yml gelesen. Die Apps enthalten damit genau die Dateien, die das Repository überhaupt zur
Veröffentlichung vorsieht – keine Kandidatengalerien, keine Originalbilder, keine Forschungsdaten.

Prüfungen (fail-closed):
  * jede Quelldatei existiert, kein Pfad verlässt das Repository
  * jeder lokale Verweis (href/src) in den HTML-Seiten und jeder Eintrag der Service-Worker-Liste liegt in der Nutzlast
  * Rechtstexte: Enthalten impressum.html oder datenschutz.html noch Platzhalter (dieselbe Regel wie in pages.yml),
    ist nur ein ENTWURF-Build erlaubt; mit --release bricht das Skript ab.

Ausgabe: <out>/ (Dateibaum) und <out>/payload-manifest.json (Pfad, Größe, SHA-256, Modus, Quell-Commit).
"""
import argparse
import hashlib
import json
import posixpath
import re
import shlex
import shutil
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path

LEGAL_PAGES = ("impressum.html", "datenschutz.html")
# Dieselben Muster wie im Schritt „Enforce completed legal notices before any future publication“ in pages.yml.
PLACEHOLDER_BRACKETS = re.compile(r"\[[^\]]+\]")
PLACEHOLDER_PHRASES = re.compile(
    r"MUSTER\s*/\s*PLATZHALTER|Angaben noch unvollständig|Angaben sind derzeit unvollständig", re.IGNORECASE)


class StageError(Exception):
    pass


def parse_pages_stage(workflow_text):
    """Liest aus pages.yml alle `cp … _site/…`-Anweisungen und liefert {Zielpfad: Quellpfad} (POSIX, relativ)."""
    staged = {}
    for raw in workflow_text.splitlines():
        line = raw.strip()
        if not line.startswith("cp "):
            continue
        try:
            tokens = shlex.split(line, comments=True)
        except ValueError as error:
            raise StageError(f"cp-Zeile nicht lesbar: {line!r} ({error})")
        if len(tokens) < 3 or tokens[0] != "cp":
            continue
        target = tokens[-1]
        if not (target == "_site" or target.startswith("_site/")):
            continue
        sources = tokens[1:-1]
        rel_target = target[len("_site"):].lstrip("/")
        directory_target = target.endswith("/") or target == "_site"
        if not directory_target and len(sources) != 1:
            raise StageError(f"Mehrere Quellen für eine Zieldatei: {line!r}")
        for source in sources:
            if source.startswith("-"):
                raise StageError(f"Option in cp-Zeile nicht unterstützt: {line!r}")
            dest = posixpath.join(rel_target, posixpath.basename(source)) if directory_target else rel_target
            if dest in staged and staged[dest] != source:
                raise StageError(f"Zielpfad doppelt belegt: {dest}")
            staged[dest] = source
    if not staged:
        raise StageError("Keine cp-Anweisungen nach _site/ in pages.yml gefunden")
    return staged


def safe_relative(path):
    pure = posixpath.normpath(path)
    if pure.startswith("/") or pure == ".." or pure.startswith("../") or "\\" in path or "\x00" in path:
        raise StageError(f"Unsicherer Pfad: {path!r}")
    return pure


class _Refs(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.refs = []

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if name in ("href", "src") and value:
                self.refs.append(value)


def local_reference(value, page):
    """Gibt den Zielpfad (relativ zur Wurzel der Nutzlast) für lokale Verweise zurück, sonst None."""
    value = value.strip()
    if not value or value.startswith(("#", "mailto:", "tel:", "data:", "javascript:", "blob:")):
        return None
    if re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", value) or value.startswith("//"):
        return None  # absolute Adresse (https:, http:, …) – kein lokaler Verweis
    value = value.split("#", 1)[0].split("?", 1)[0]
    if not value:
        return None
    base = posixpath.dirname(page)
    joined = posixpath.join(base, value)
    if value.endswith("/"):
        joined = posixpath.join(joined, "index.html")
    return posixpath.normpath(joined)


def service_worker_files(sw_text):
    match = re.search(r"const FILES=\[(.*?)\];", sw_text, re.S)
    if not match:
        raise StageError("sw.js: FILES-Liste nicht gefunden")
    return re.findall(r"['\"]\./([^'\"]*)['\"]", match.group(1))


def check_payload(out_dir):
    """Liefert eine Liste von Fehlertexten (leer = in Ordnung)."""
    errors = []
    files = {p.relative_to(out_dir).as_posix() for p in out_dir.rglob("*") if p.is_file()}
    for page in sorted(f for f in files if f.endswith(".html")):
        parser = _Refs()
        parser.feed((out_dir / page).read_text(encoding="utf-8"))
        for ref in parser.refs:
            target = local_reference(ref, page)
            if target is not None and target not in files:
                errors.append(f"{page}: Verweis auf fehlende Datei {ref!r} (→ {target})")
    if "sw.js" in files:
        for entry in service_worker_files((out_dir / "sw.js").read_text(encoding="utf-8")):
            target = entry or "index.html"
            if target not in files:
                errors.append(f"sw.js: Eintrag ./{entry} fehlt in der Nutzlast")
    for needed in ("index.html", "manifest.webmanifest", "app.js"):
        if needed not in files:
            errors.append(f"Pflichtdatei fehlt: {needed}")
    return errors


def legal_placeholders(out_dir):
    found = []
    for name in LEGAL_PAGES:
        path = out_dir / name
        if not path.is_file():
            found.append(f"{name}: Datei fehlt")
            continue
        text = path.read_text(encoding="utf-8")
        brackets = PLACEHOLDER_BRACKETS.findall(text)
        if brackets:
            found.append(f"{name}: {len(brackets)} Platzhalter in eckigen Klammern, z. B. {brackets[0][:60]!r}")
        if PLACEHOLDER_PHRASES.search(text):
            found.append(f"{name}: Hinweis „Angaben unvollständig/Muster“")
    return found


def source_commit(src):
    try:
        return subprocess.run(["git", "-C", str(src), "rev-parse", "HEAD"], capture_output=True, text=True,
                              check=True, timeout=20).stdout.strip()
    except Exception:
        return "unbekannt"


def stage(src, out, release=False):
    src = Path(src).resolve()
    out = Path(out).resolve()
    workflow = src / ".github" / "workflows" / "pages.yml"
    if not workflow.is_file():
        raise StageError(f"{workflow} fehlt – ohne die offizielle Dateiliste wird nichts gebaut")
    plan = parse_pages_stage(workflow.read_text(encoding="utf-8"))
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    for dest, source in sorted(plan.items()):
        safe_relative(dest)
        safe_relative(source)
        origin = (src / source).resolve()
        if src not in origin.parents or not origin.is_file():
            raise StageError(f"Quelldatei fehlt oder liegt außerhalb des Repositories: {source}")
        target = out / dest
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(origin, target)
    errors = check_payload(out)
    if errors:
        raise StageError("Nutzlast unvollständig:\n  " + "\n  ".join(errors))
    placeholders = legal_placeholders(out)
    if release and placeholders:
        raise StageError("RELEASE-Build abgelehnt, Rechtstexte unvollständig:\n  " + "\n  ".join(placeholders))
    entries = []
    for path in sorted(p for p in out.rglob("*") if p.is_file()):
        data = path.read_bytes()
        entries.append({"path": path.relative_to(out).as_posix(), "size": len(data),
                        "sha256": hashlib.sha256(data).hexdigest()})
    manifest = {
        "schema": 1,
        "mode": "release" if release else ("entwurf" if placeholders else "vorschau"),
        "legal_complete": not placeholders,
        "legal_findings": placeholders,
        "source_commit": source_commit(src),
        "files": entries,
    }
    (out / "payload-manifest.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False) + "\n",
                                                encoding="utf-8")
    return manifest


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--src", default=".", help="Wurzel des Beekeeper-Monitor-Repositories")
    parser.add_argument("--out", required=True, help="Ausgabeordner (wird neu angelegt)")
    parser.add_argument("--release", action="store_true", help="nur bauen, wenn die Rechtstexte vollständig sind")
    args = parser.parse_args(argv)
    try:
        manifest = stage(args.src, args.out, release=args.release)
    except StageError as error:
        shutil.rmtree(args.out, ignore_errors=True)  # kein halbfertiger Ordner, der später verwendet werden könnte
        print(f"FEHLER: {error}", file=sys.stderr)
        return 1
    print(f"Nutzlast: {len(manifest['files'])} Dateien, Modus {manifest['mode']}, Commit {manifest['source_commit'][:12]}")
    for finding in manifest["legal_findings"]:
        print(f"HINWEIS Rechtstexte: {finding}")
    if manifest["mode"] == "entwurf":
        print("ENTWURF: Impressum/Datenschutz enthalten Platzhalter – diese Pakete nicht weitergeben.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
