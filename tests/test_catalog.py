import re
import unittest
from urllib.parse import parse_qs, urlsplit

import catalog

try:
    import fastjsonschema
except ImportError:
    fastjsonschema = None


class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.data = catalog.load("templates/genres.json")
        self.rows = self.data["genres"]
        self.edits = catalog.load("examples/edits.json")

    def test_public_catalog(self):
        catalog.validate(self.data, self.edits)
        self.assertEqual(self.data["schema_version"], "1.0.0")
        self.assertEqual({row["id"] for row in self.rows}, {
            "pop", "rnb-neo-soul", "kpop-synth-pop", "acoustic-folk",
            "hip-hop-boom-bap", "country-pop", "indie-rock", "lofi-instrumental",
        })

    def test_duplicate_id(self):
        self.rows[1]["id"] = "pop"
        with self.assertRaisesRegex(ValueError, "duplicate id"):
            catalog.validate(self.data, self.edits)

    def test_missing_editorial_note(self):
        self.edits["pop"]["use"] = " "
        with self.assertRaisesRegex(ValueError, "editorial note"):
            catalog.validate(self.data, self.edits)

    def test_bad_template_fields(self):
        for field, invalid in [
            ("recommended_structure", ["Intro", " "]),
            ("moods", []), ("vocals", " "), ("instruments", "piano"),
            ("bpm_range", "0-140"), ("bpm_range", "140-118"),
            ("bpm_range", "72-80"), ("example_prompt", "No tempo."),
            ("example_prompt", "118 BPM or 120 BPM."),
        ]:
            with self.subTest(field=field, value=invalid):
                original = self.rows[0]
                self.rows[0] = {**original, field: invalid}
                with self.assertRaises(ValueError):
                    catalog.validate(self.data, self.edits)
                self.rows[0] = original

    def test_no_vocals_matches_instrumental_setting(self):
        lofi = next(r for r in self.rows if r["id"] == "lofi-instrumental")
        lofi["vocals"] = "solo voice"
        with self.assertRaisesRegex(ValueError, "vocal direction"):
            catalog.validate(self.data, self.edits)

    def test_draft_limit_is_in_utf16_units(self):
        row = {"id": "test", "example_prompt": "x" * 198 + "\U0001F3B5"}
        self.assertEqual(catalog.draft_fields(row)["prompt"], row["example_prompt"])
        row["example_prompt"] += "x"
        with self.assertRaisesRegex(ValueError, "200 characters"):
            catalog.draft_fields(row)

    def test_url_escaping(self):
        text = "R&B + 100% #1 / café?"
        parts = urlsplit(catalog.draft_url({"id": "test", "example_prompt": text}))
        self.assertEqual(parse_qs(parts.fragment.split("?")[1])["prompt"], [text])

    def test_published_links_round_trip(self):
        page = (catalog.ROOT / "examples/try.md").read_text(encoding="utf-8")
        self.assertEqual(page, catalog.examples(self.rows, self.edits))
        links = re.findall(r"\[Open [^\]]+ example\]\(([^)]+)\)", page)
        self.assertEqual(len(links), 8)
        for row, link in zip(self.rows, links):
            key = row["id"]
            with self.subTest(id=key):
                parts = urlsplit(link)
                self.assertEqual((parts.scheme, parts.netloc, parts.path),
                                 ("https", "songbounce.com", "/ai-music-generator"))
                self.assertEqual(parse_qs(parts.query, keep_blank_values=True), {
                    "utm_source": ["github"], "utm_medium": ["referral"],
                    "utm_campaign": ["open_tools"], "utm_content": ["prompt_" + key],
                })
                fragment, payload = parts.fragment.split("?")
                self.assertEqual(fragment, "draft")
                fields = parse_qs(payload, keep_blank_values=True)
                self.assertEqual(fields.pop("mode"), ["idea"])
                self.assertEqual(fields.pop("instrumental", None),
                                 ["true"] if key == "lofi-instrumental" else None)
                idea, = fields.pop("prompt")
                self.assertLessEqual(len(idea.encode("utf-16-le")), 400)
                if key == "pop":
                    self.assertEqual(fields.pop("style"), ["Upbeat modern pop"])
                    self.assertEqual(len(idea), 188)
                    idea = "Upbeat modern pop at " + idea
                self.assertEqual(idea, row["example_prompt"])
                self.assertEqual(fields, {})
                self.assertIn("> " + idea, page)

    def test_readme_matches_catalog(self):
        text = (catalog.ROOT / "README.md").read_text(encoding="utf-8")
        row = next(r for r in self.rows if r["id"] == "rnb-neo-soul")
        self.assertEqual(text, catalog.readme(text, self.rows))
        self.assertEqual(text.count("#draft?"), 1)
        self.assertIn(catalog.draft_url(row), text)
        self.assertIn(" → ".join(row["recommended_structure"]), text)
        self.assertIn(row["example_prompt"], text)

    @unittest.skipUnless(fastjsonschema, "Install requirements-dev.txt to test the schema")
    def test_json_schema(self):
        check = fastjsonschema.compile(catalog.load("templates/genres.schema.json"))
        check(self.data)
        for change in [{"id": "Bad ID"}, {"moods": []}, {"unknown": 1},
                       {"recommended_structure": [" "]}, {"example_prompt": "No tempo."}]:
            with self.subTest(change=change), self.assertRaises(fastjsonschema.JsonSchemaException):
                check({**self.data, "genres": [{**self.rows[0], **change}]})


if __name__ == "__main__":
    unittest.main()
