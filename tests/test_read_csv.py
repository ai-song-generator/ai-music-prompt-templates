import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from examples import read_csv


class CsvExampleTests(unittest.TestCase):
    def test_nested_fields_and_blank_optional_cells(self):
        folk = read_csv.read_template("acoustic-folk")
        self.assertIn("folk acústico", folk["aliases"])
        self.assertNotIn("featured", folk)
        self.assertIs(folk["editor"]["instrumental"], False)
        self.assertIs(read_csv.read_template("jazz-podcast")["editor"]["instrumental"], True)

    def test_example_from_another_directory(self):
        command = [sys.executable, str(Path(read_csv.__file__).resolve())]
        with tempfile.TemporaryDirectory() as cwd:
            result = subprocess.run(command + ["acoustic-folk"], cwd=cwd, capture_output=True,
                                    text=True, check=True)
            self.assertEqual(result.stdout.splitlines(), [
                "Sections: Intro -> Verse 1 -> Chorus -> Verse 2 -> Chorus -> Bridge -> Final Chorus -> Outro",
                "Instrumental: false",
            ])
            missing = subprocess.run(command + ["missing-id"], cwd=cwd, capture_output=True, text=True)
            self.assertNotEqual(missing.returncode, 0)
            self.assertIn("unknown template ID: missing-id", missing.stderr)
