"""Multilingual search and voice filters in the public CLI."""

import io
import json
import subprocess
import sys
import unittest
from contextlib import redirect_stdout
from types import SimpleNamespace

import catalog


class SearchIntentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = catalog.load("templates/genres.json")["genres"]
        cls.edits = catalog.load("examples/edits.json")

    def results(self, query, **filters):
        options = dict(
            query=query,
            id=None,
            similar_to=None,
            bpm=None,
            mood=None,
            instrument=None,
            voice=None,
            use=None,
            format="json",
        )
        args = SimpleNamespace(**{**options, **filters})
        with redirect_stdout(io.StringIO()) as output:
            catalog.find(self.rows, self.edits, args)
        return json.loads(output.getvalue())

    def test_voice_terms_match_the_structured_category(self):
        for category, terms in (
            (
                "instrumental",
                [
                    "instrumental",
                    "instrumentals",
                    "no vocals",
                    "with no vocals",
                    "sin voz",
                    "纯音乐",
                    "没有人声",
                    "沒有人聲",
                    "ボーカルなし",
                ],
            ),
            ("vocal", ["vocal", "vocals", "with vocals", "con voces", "人声", "歌あり"]),
        ):
            expected = [r["id"] for r in self.rows if self.edits[r["id"]]["voice"] == category]
            for term in terms:
                with self.subTest(term=term):
                    self.assertEqual([row["id"] for row in self.results(term)], expected)

    def test_vocal_free_aliases_select_instrumentals(self):
        expected = {row["id"] for row in self.results("without vocals")}
        self.assertTrue(expected)
        for term in ("vocal-free", "vocal free", "不要人声", "不带人声"):
            for voice in (None, "instrumental"):
                with self.subTest(term=term, voice=voice):
                    self.assertEqual({row["id"] for row in self.results(term, voice=voice)}, expected)

        self.assertEqual(
            {row["id"] for row in self.results("vocal-free piano")},
            {row["id"] for row in self.results("piano without vocals")},
        )
        self.assertEqual(catalog.query_parts("vocal freedom"), (["freedom"], {"vocal"}))

    def test_combined_voice_and_topic(self):
        expected = self.results("piano", voice="instrumental")
        self.assertTrue(expected)
        for term in (
            "instrumental piano",
            "piano without vocals",
            "piano with no vocals",
            "Piano sin voz",
            "piano純音樂",
        ):
            with self.subTest(term=term):
                self.assertEqual(self.results(term), expected)
        self.assertEqual(self.results("no vocals", voice="vocal"), [])
        self.assertEqual(self.results("vocal instrumental"), [])
        self.assertEqual(
            self.results("piano", id="emotional-piano", bpm=68), self.results("piano", id="emotional-piano")
        )

    def test_exact_aliases_survive_voice_selection(self):
        for query in ("ベースボーカル", "bajo vocal", "人声打击乐", "无伴奏合唱"):
            with self.subTest(query=query):
                hits = self.results(query)
                self.assertEqual(hits[0]["id"], "a-cappella")
                self.assertTrue(all(hit["voice"] == "vocal" for hit in hits))

    def test_published_aliases_find_their_own_template(self):
        for row in self.rows:
            key = row["id"]
            note = self.edits[key]
            for alias in note.get("aliases", []):
                with self.subTest(template=key, alias=alias):
                    hits = self.results(alias, id=key)
                    self.assertEqual([hit["id"] for hit in hits], [key])

    def test_normalization_preserves_distinct_sounds_and_word_boundaries(self):
        self.assertEqual(catalog.words("ﾋﾟｱﾉ"), catalog.words("ピアノ"))
        self.assertNotEqual(catalog.words("ピアノ"), catalog.words("ビアノ"))
        self.assertEqual(catalog.words("PÓDCAST"), catalog.words("po\u0301dcast"))
        self.assertEqual(catalog.words("PÓDCAST"), ["podcast"])
        self.assertEqual(catalog.words("８０s钢琴"), ["80s", "钢琴"])
        self.assertEqual(catalog.query_parts("instrumentalist"), (["instrumentalist"], set()))

    def test_script_compounds_require_every_part(self):
        row = next(r for r in self.rows if r["id"] == "pop")
        note = {**self.edits[row["id"]], "aliases": ["钢琴", "播客", "ピアノ", "映画", "acústica"]}
        for term in ("钢琴播客", "钢琴 播客", "映画ピアノ", "ﾋﾟｱﾉ 映画", "ACUSTICA", "póp钢琴"):
            with self.subTest(term=term):
                self.assertGreater(catalog.relevance(row, note, catalog.words(term)), 0)
        for term in ("钢琴播出", "映画ビアノ", "acust", "popcorn"):
            with self.subTest(term=term):
                self.assertEqual(catalog.relevance(row, note, catalog.words(term)), 0)

    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, "-I", "-B", str(catalog.ROOT / "catalog.py"), "find", *args],
            encoding="utf-8",
            capture_output=True,
            timeout=20,
        )

    def test_real_aliases_in_the_cli(self):
        for query, expected in (
            ("钢琴", "emotional-piano"),
            ("ピアノ", "emotional-piano"),
            ("播客", "jazz-podcast"),
            ("ポッドキャスト", "jazz-podcast"),
            ("pódcast", "jazz-podcast"),
            ("电影钢琴", "emotional-piano"),
            ("婚礼小提琴", "chamber-waltz"),
            ("ポッドキャストジャズ", "jazz-podcast"),
            ("dúo de folk", "folk-duet"),
        ):
            with self.subTest(query=query):
                result = self.run_cli("--query", query, "--format", "json")
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(json.loads(result.stdout)[0]["id"], expected)

    def test_suggestions_stay_out_of_json(self):
        result = self.run_cli("--query", "vocal-free", "--voice", "vocal")
        self.assertEqual(result.returncode, 1)
        self.assertIn("--voice", result.stderr)
        self.assertFalse(result.stdout)
        result = self.run_cli("--query", "vocal-free", "--voice", "vocal", "--format", "json")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "[]\n")
        self.assertFalse(result.stderr)
        result = self.run_cli("--instrument", "钢琴")
        self.assertIn("--query", result.stderr)
        result = self.run_cli("--bpm", "99999")
        self.assertIn("--bpm", result.stderr)
