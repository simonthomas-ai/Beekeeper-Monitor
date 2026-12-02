# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Beekeeper3000-Mitwirkende
"""Tests für apps/tools/stage_web.py. Eigene kleine Repositories in temporären Ordnern (reine Testdaten)."""
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "apps" / "tools"))
import stage_web  # noqa: E402

PAGES = """\
jobs:
  verify-only:
    steps:
      - name: Stage public PWA files only
        run: |
          mkdir -p _site
          cp index.html impressum.html datenschutz.html app.js manifest.webmanifest sw.js _site/
          mkdir -p _site/models
          cp models/candidates.json _site/models/
          mkdir -p _site/review
          cp review/index.html _site/review/index.html
          touch _site/.nojekyll
"""
SW = "const FILES=['./','./index.html','./app.js','./manifest.webmanifest','./models/candidates.json'];\n"
LEGAL_OK = "<p>Verein Muster e. V., Beispielweg 1, 12345 Beispielstadt</p>"
LEGAL_PLACEHOLDER = "<p>Name: [NOCH ZU BESTÄTIGEN]</p>"


def make_repo(root, legal=LEGAL_OK, index_extra="", sw=SW, pages=PAGES):
    files = {
        ".github/workflows/pages.yml": pages,
        "index.html": '<!doctype html><a href="./impressum.html">I</a><a href="./review/index.html">R</a>'
                      '<script src="./app.js"></script><a href="https://example.org/x">e</a><a href="#top">t</a>'
                      + index_extra,
        "impressum.html": '<a href="./">zurück</a>' + legal,
        "datenschutz.html": '<a href="./#abschnitt">zurück</a>' + legal,
        "app.js": "'use strict';",
        "manifest.webmanifest": "{}",
        "sw.js": sw,
        "models/candidates.json": "[]",
        "review/index.html": '<a href="../index.html">start</a>',
        "review/photos.html": "NICHT veröffentlichen",
        "training/secret.csv": "geheim",
    }
    for rel, text in files.items():
        path = Path(root) / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


class ParsePagesStage(unittest.TestCase):
    def test_directory_and_file_targets(self):
        plan = stage_web.parse_pages_stage(PAGES)
        self.assertEqual(plan["index.html"], "index.html")
        self.assertEqual(plan["models/candidates.json"], "models/candidates.json")
        self.assertEqual(plan["review/index.html"], "review/index.html")
        self.assertNotIn(".nojekyll", plan)
        self.assertEqual(len(plan), 8)

    def test_rename_target(self):
        plan = stage_web.parse_pages_stage("run: |\n  cp a/start.html _site/index.html\n")
        self.assertEqual(plan, {"index.html": "a/start.html"})

    def test_multiple_sources_for_file_target_rejected(self):
        with self.assertRaises(stage_web.StageError):
            stage_web.parse_pages_stage("cp a.html b.html _site/c.html\n")

    def test_option_rejected(self):
        with self.assertRaises(stage_web.StageError):
            stage_web.parse_pages_stage("cp -r docs _site/\n")

    def test_without_cp_lines_rejected(self):
        with self.assertRaises(stage_web.StageError):
            stage_web.parse_pages_stage("echo nichts\n")

    def test_duplicate_destination_rejected(self):
        with self.assertRaises(stage_web.StageError):
            stage_web.parse_pages_stage("cp a/x.js _site/\ncp b/x.js _site/\n")


class Stage(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.src = Path(self.tmp.name) / "repo"
        self.out = Path(self.tmp.name) / "out"
        self.src.mkdir()

    def test_stages_only_listed_files(self):
        make_repo(self.src)
        manifest = stage_web.stage(self.src, self.out)
        paths = {f["path"] for f in manifest["files"]}
        self.assertIn("models/candidates.json", paths)
        self.assertNotIn("review/photos.html", paths)
        self.assertNotIn("training/secret.csv", paths)
        self.assertFalse((self.out / "training").exists())
        self.assertEqual(manifest["mode"], "vorschau")
        self.assertTrue(manifest["legal_complete"])

    def test_manifest_hashes_match_files(self):
        make_repo(self.src)
        manifest = stage_web.stage(self.src, self.out)
        for entry in manifest["files"]:
            data = (self.out / entry["path"]).read_bytes()
            self.assertEqual(entry["size"], len(data))
            self.assertEqual(entry["sha256"], hashlib.sha256(data).hexdigest())
        on_disk = json.loads((self.out / "payload-manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(on_disk, manifest)

    def test_release_refuses_placeholders(self):
        make_repo(self.src, legal=LEGAL_PLACEHOLDER)
        with self.assertRaises(stage_web.StageError) as ctx:
            stage_web.stage(self.src, self.out, release=True)
        self.assertIn("Rechtstexte unvollständig", str(ctx.exception))

    def test_draft_with_placeholders_is_marked(self):
        make_repo(self.src, legal=LEGAL_PLACEHOLDER)
        manifest = stage_web.stage(self.src, self.out)
        self.assertEqual(manifest["mode"], "entwurf")
        self.assertFalse(manifest["legal_complete"])
        self.assertTrue(manifest["legal_findings"])

    def test_phrase_placeholder_detected(self):
        make_repo(self.src, legal="<p>Angaben sind derzeit unvollständig.</p>")
        with self.assertRaises(stage_web.StageError):
            stage_web.stage(self.src, self.out, release=True)

    def test_release_with_complete_legal_pages(self):
        make_repo(self.src)
        manifest = stage_web.stage(self.src, self.out, release=True)
        self.assertEqual(manifest["mode"], "release")

    def test_broken_link_rejected(self):
        make_repo(self.src, index_extra='<a href="./gibt-es-nicht.html">x</a>')
        with self.assertRaises(stage_web.StageError) as ctx:
            stage_web.stage(self.src, self.out)
        self.assertIn("gibt-es-nicht.html", str(ctx.exception))

    def test_link_into_unstaged_file_rejected(self):
        make_repo(self.src, index_extra='<a href="./review/photos.html">x</a>')
        with self.assertRaises(stage_web.StageError):
            stage_web.stage(self.src, self.out)

    def test_service_worker_entry_missing_rejected(self):
        sw = "const FILES=['./','./index.html','./nicht-da.js'];\n"
        make_repo(self.src, sw=sw)
        with self.assertRaises(stage_web.StageError) as ctx:
            stage_web.stage(self.src, self.out)
        self.assertIn("nicht-da.js", str(ctx.exception))

    def test_source_missing_rejected(self):
        make_repo(self.src)
        (self.src / "app.js").unlink()
        with self.assertRaises(stage_web.StageError):
            stage_web.stage(self.src, self.out)

    def test_path_traversal_in_workflow_rejected(self):
        pages = PAGES + "          cp ../geheim.txt _site/\n"
        make_repo(self.src, pages=pages)
        (Path(self.tmp.name) / "geheim.txt").write_text("x", encoding="utf-8")
        with self.assertRaises(stage_web.StageError):
            stage_web.stage(self.src, self.out)

    def test_symlink_out_of_repo_rejected(self):
        make_repo(self.src)
        secret = Path(self.tmp.name) / "secret.js"
        secret.write_text("geheim", encoding="utf-8")
        (self.src / "app.js").unlink()
        (self.src / "app.js").symlink_to(secret)
        with self.assertRaises(stage_web.StageError):
            stage_web.stage(self.src, self.out)

    def test_missing_workflow_rejected(self):
        make_repo(self.src)
        (self.src / ".github/workflows/pages.yml").unlink()
        with self.assertRaises(stage_web.StageError):
            stage_web.stage(self.src, self.out)

    def test_cli_cleans_up_on_failure(self):
        make_repo(self.src, legal=LEGAL_PLACEHOLDER)
        code = stage_web.main(["--src", str(self.src), "--out", str(self.out), "--release"])
        self.assertEqual(code, 1)
        self.assertFalse(self.out.exists())

    def test_cli_draft_succeeds(self):
        make_repo(self.src, legal=LEGAL_PLACEHOLDER)
        self.assertEqual(stage_web.main(["--src", str(self.src), "--out", str(self.out)]), 0)
        self.assertTrue((self.out / "payload-manifest.json").is_file())


class LocalReference(unittest.TestCase):
    def test_cases(self):
        f = stage_web.local_reference
        self.assertIsNone(f("https://example.org/a", "index.html"))
        self.assertIsNone(f("//example.org/a", "index.html"))
        self.assertIsNone(f("mailto:a@b.de", "index.html"))
        self.assertIsNone(f("#abschnitt", "index.html"))
        self.assertIsNone(f("data:text/plain,x", "index.html"))
        self.assertEqual(f("./", "impressum.html"), "index.html")
        self.assertEqual(f("./#x", "impressum.html"), "index.html")
        self.assertEqual(f("../index.html", "review/index.html"), "index.html")
        self.assertEqual(f("./varroa.html?x=1#y", "index.html"), "varroa.html")


@unittest.skipUnless((ROOT / ".github/workflows/pages.yml").is_file(), "kein echtes Repository")
class RealRepository(unittest.TestCase):
    """Gegen den echten Repository-Stand: die Nutzlast ist genau die offiziell veröffentlichbare Menge."""

    def test_real_payload(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "payload"
            manifest = stage_web.stage(ROOT, out)
            paths = {f["path"] for f in manifest["files"]}
            workflow = (ROOT / ".github/workflows/pages.yml").read_text(encoding="utf-8")
            self.assertEqual(paths, set(stage_web.parse_pages_stage(workflow)))
            for forbidden in ("review/photos.html", "docs/", "training/", "data/", "STATUS.md"):
                self.assertFalse(any(p.startswith(forbidden) or p == forbidden for p in paths), forbidden)
            for needed in ("index.html", "app.js", "sw.js", "manifest.webmanifest", "models/candidates.json",
                           "wissen/weltlage-vespa-velutina.html", "review/index.html", "impressum.html"):
                self.assertIn(needed, paths)


if __name__ == "__main__":
    unittest.main()
