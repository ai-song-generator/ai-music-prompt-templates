"""Exercise the listening kit from outside the checkout, including release mode."""

import csv
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import catalog

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "examples/prepare_listening.py"
SCENES = {
    "acoustic-folk": ("verse two", "verse one"),
    "emotional-piano": ("doubles the top notes", "answers each phrase"),
    "jazz-podcast": ("a short muted trumpet call", "one muted trumpet note"),
    "lofi-instrumental": ("guitar melody", "guitar chords"),
    "chiptune-puzzle": ("pickup into loop A", "short rest before loop A"),
    "rnb-neo-soul": ("light harmonies", "hummed chorus reply"),
}


class ListeningSessionTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.output = self.root / "test session"

    def run_cli(self, *args, script=SCRIPT, exit_code=0):
        result = subprocess.run(
            [sys.executable, "-I", "-B", str(script), self.output.name, *args],
            cwd=self.root,
            capture_output=True,
            timeout=10,
        )
        self.assertEqual(result.returncode, exit_code, result.stderr)
        self.assertNotIn(b"Traceback", result.stderr)
        return result

    def check_files(self, rounds):
        self.assertEqual({f.name for f in self.output.iterdir()}, {"observations.csv", "key.json"})
        data = json.loads((self.output / "key.json").read_text(encoding="utf-8"))
        self.assertEqual(data["status"], "planned")
        self.assertEqual(data["catalog_version"], catalog.VERSION)
        tracks = data["tracks"]
        with (self.output / "observations.csv").open(encoding="utf-8", newline="") as source:
            header, *rows = csv.reader(source)
        self.assertEqual(header, ["code", "template_id", "status", "time", "cue", "notes"])
        self.assertEqual(len(rows), 12 * rounds)
        self.assertCountEqual([r[0] for r in rows], list(tracks))
        templates = {t["id"]: t for t in catalog.load("templates/genres.json")["genres"]}
        edits = catalog.load("examples/edits.json")
        expected = {(scene, i, side) for scene in SCENES for i in range(1, rounds + 1) for side in "AB"}
        for row in rows:
            code, scene = row[:2]
            self.assertRegex(code, r"^T[0-9]{3}$")
            self.assertEqual(row[2:], [""] * 4)
            entry = tracks[code]
            self.assertEqual(scene, entry["template_id"])
            side = entry["side"]
            expected.remove((scene, entry["round"], side))
            fields = catalog.draft_fields(templates[scene], edits[scene], variation=side.lower())
            fields["instrumental"] = fields.get("instrumental") == "true"
            self.assertEqual(entry["editor"], fields)
            self.assertIn(SCENES[scene]["AB".index(side)], fields["prompt"])
        self.assertFalse(expected)

    def test_one_pair_per_scene_by_default(self):
        self.assertIn(b"12 planned inputs", self.run_cli().stdout)
        self.check_files(1)

    def test_two_rounds_with_only_release_downloads(self):
        script = self.root / SCRIPT.name
        script.write_bytes(SCRIPT.read_bytes())
        (self.root / "catalog.json").write_bytes((ROOT / "dist/catalog.json").read_bytes())
        self.run_cli("--rounds", "2", "--catalog", "catalog.json", script=script)
        self.check_files(2)

    def test_existing_notes_are_never_replaced(self):
        self.run_cli()
        notes = self.output / "observations.csv"
        notes.write_text("private observation", encoding="utf-8")
        before = {f.name: f.read_bytes() for f in self.output.iterdir()}
        self.assertIn(b"new directory", self.run_cli(exit_code=2).stderr)
        self.assertEqual({f.name: f.read_bytes() for f in self.output.iterdir()}, before)

    def test_invalid_rounds_or_missing_variation_leave_no_session(self):
        for value in ("0", "3", "many"):
            self.run_cli("--rounds", value, exit_code=2)
            self.assertFalse(self.output.exists())
        data = catalog.load("dist/catalog.json")
        row = next(row for row in data["templates"] if row["id"] == "acoustic-folk")
        invalid = self.root / "incomplete.json"
        for variation in ("", row["editor"]["prompt"], None):
            row["variation"] = variation
            invalid.write_text(json.dumps(data), encoding="utf-8")
            self.run_cli("--catalog", invalid.name, exit_code=2)
            self.assertFalse(self.output.exists())
