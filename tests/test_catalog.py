import hashlib
import json
import re
import subprocess
import sys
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
        self.plans = catalog.load("examples/listening.json")

    def test_public_catalog(self):
        catalog.validate(self.data, self.edits)
        catalog.validate_plans(self.data, self.edits, self.plans)
        self.assertEqual({note["voice"] for note in self.edits.values()}, set(catalog.VOICES))

    def test_release_compatibility(self):
        # Generated once from v1.0.0 genres.json and the published Markdown URLs.
        rows = {row["id"]: row for row in self.rows}
        for key, digest in catalog.load("tests/v1.0.0.sha256.json").items():
            with self.subTest(key=key):
                row = rows[key]
                value = json.dumps(row, sort_keys=True) + "\n" + catalog.draft_url(row)
                self.assertEqual(hashlib.sha256(value.encode()).hexdigest(), digest)

    def test_independent_of_count_id_and_wording(self):
        row = {**self.rows[-1], "id": "another", "vocals": "instruments alone",
               "example_prompt": "A cello at 132 BPM."}
        note = {"before": "Quiet walk", "voice": "instrumental", "use": "A walk",
                "featured": True, "edit": "Delay the cello."}
        catalog.validate({**self.data, "genres": [row]}, {"another": note})
        self.assertEqual(catalog.draft_fields(row, note)["instrumental"], "true")
        note["voice"] = "vocal"
        self.assertNotIn("instrumental", catalog.draft_fields(row, note))

    def test_duplicate_id(self):
        self.rows.append(self.rows[0])
        with self.assertRaisesRegex(ValueError, "duplicate id"):
            catalog.validate(self.data, self.edits)

    def test_duplicate_json_key(self):
        with self.assertRaisesRegex(ValueError, "Duplicate JSON field"):
            catalog.unique_object([("voice", "vocal"), ("voice", "instrumental")])

    def test_bad_editorial_notes(self):
        key = self.rows[0]["id"]
        for change in [{"use": " "}, {"voice": "yes"}, {"voice": True}, {"featured": True},
                       {"before": self.rows[0]["example_prompt"].split(".")[0]},
                       {"draft": {"prompt": "110 BPM."}}, {"draft": {}}, {"style": "Pop"}]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                catalog.validate(self.data, {**self.edits, key: {**self.edits[key], **change}})
        del self.edits[key]
        with self.assertRaisesRegex(ValueError, "editorial note"):
            catalog.validate(self.data, self.edits)

    def test_bad_template_fields(self):
        for field, invalid in [
            ("recommended_structure", ["Intro", " "]), ("name", "line\nbreak"),
            ("moods", []), ("vocals", " "), ("instruments", "piano"),
            ("name", "unclosed]("), ("name", "A | B"),
            ("bpm_range", "0-140"), ("bpm_range", "140-118"),
            ("bpm_range", "72-80"), ("example_prompt", "No tempo."),
            ("example_prompt", "118 BPM or 120 BPM."),
        ]:
            with self.subTest(field=field, value=invalid), self.assertRaises(ValueError):
                rows = [{**self.rows[0], field: invalid}, *self.rows[1:]]
                catalog.validate({**self.data, "genres": rows}, self.edits)

    def test_utf16_boundaries(self):
        for field, limit in (("style", 100), ("title", 30), ("prompt", 200)):
            with self.subTest(field=field):
                text = "x" * (limit - 2) + "\U0001F3B5"
                note = {"voice": "vocal", "draft": {field: text}}
                self.assertEqual(catalog.draft_fields(self.rows[1], note)[field], text)
                note["draft"][field] += "x"
                with self.assertRaisesRegex(ValueError, f"{limit} UTF-16"):
                    catalog.draft_url(self.rows[1], note)

    def test_invalid_urls(self):
        for change in [{"title": " "}, {"prompt": "zero\x00"}, {"mode": "lyrics"},
                       {"style": " trailing "}, {"instrumental": "yes"}, {"prompt": "\ud800"}]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                catalog.draft_url(self.rows[0], {"voice": "vocal", "draft": change})
        with self.assertRaises(ValueError):
            catalog.draft_url({"id": "bad#?&"}, {"voice": "vocal"})

    def test_url_escaping(self):
        text = "R&B + 100% #1 / café? (hi)"
        note = {"voice": "vocal", "draft": {"style": text, "title": text}}
        parts = urlsplit(catalog.draft_url({"id": "test", "example_prompt": text}, note))
        self.assertEqual(parse_qs(parts.fragment.split("?")[1]),
                         {"mode": ["idea"], "prompt": [text], "title": [text], "style": [text]})

    def test_published_links_round_trip(self):
        page = (catalog.ROOT / "examples/try.md").read_text(encoding="utf-8")
        self.assertEqual(page, catalog.examples(self.rows, self.edits))
        links = re.findall(r"\[Open [^\]]+ example\]\(([^)]+)\)", page)
        self.assertEqual(len(links), len(self.rows))
        self.assertEqual(len(set(links)), len(links))
        for row, link in zip(self.rows, links):
            key = row["id"]
            with self.subTest(id=key):
                note = self.edits[key]
                parts = urlsplit(link)
                self.assertEqual((parts.scheme, parts.netloc, parts.path),
                                 ("https", "songbounce.com", "/ai-music-generator"))
                self.assertEqual(parse_qs(parts.query, keep_blank_values=True), {
                    "utm_source": ["github"], "utm_medium": ["referral"],
                    "utm_campaign": ["open_tools"], "utm_content": ["prompt_" + key],
                })
                fragment, payload = parts.fragment.split("?")
                self.assertEqual(fragment, "draft")
                expected = {"mode": "idea", "prompt": row["example_prompt"], **note.get("draft", {})}
                if note["voice"] == "instrumental":
                    expected["instrumental"] = "true"
                self.assertEqual(parse_qs(payload, keep_blank_values=True),
                                 {k: [v] for k, v in expected.items()})
                self.assertIn("> " + row["example_prompt"], page)
                self.assertIn(note["before"], page)

    def test_readme_matches_catalog(self):
        text = (catalog.ROOT / "README.md").read_text(encoding="utf-8")
        row = next(r for r in self.rows if self.edits[r["id"]].get("featured"))
        self.assertEqual(text, catalog.readme(text, self.rows))
        self.assertEqual(text.count("#draft?"), 1)
        self.assertIn(catalog.draft_url(row), text)
        self.assertIn(" → ".join(row["recommended_structure"]), text)
        self.assertIn(row["example_prompt"], text)

    def test_plans_are_unrun_and_controlled(self):
        experiments = self.plans["experiments"]
        self.assertEqual({p["variable"] for p in experiments},
                         {"instrumental", "tempo", "arrangement", "prompt-detail"})
        for plan in experiments:
            for change in [{"status": "finished"}, {"results": "winner"}, {"template_id": "missing"},
                           {"b": plan["a"]}, {"b": {**plan["b"], "style": "another"}},
                           {"a": {**plan["a"], "prompt": plan["a"]["prompt"] + " Add drums."}},
                           {"a": {**plan["a"], "instrumental": 1}}]:
                with self.subTest(plan=plan["id"], change=change), self.assertRaises(ValueError):
                    plans = {**self.plans, "experiments": [{**plan, **change}]}
                    catalog.validate_plans(self.data, self.edits, plans)

    @unittest.skipUnless(fastjsonschema, "Install requirements-dev.txt to test the schemas")
    def test_catalog_schema(self):
        check = fastjsonschema.compile(catalog.load("templates/genres.schema.json"))
        check(self.data)
        for change in [{"id": "Bad ID"}, {"moods": []}, {"unknown": 1},
                       {"recommended_structure": [" "]}, {"example_prompt": "No tempo."}]:
            with self.subTest(change=change), self.assertRaises(fastjsonschema.JsonSchemaException):
                check({**self.data, "genres": [{**self.rows[0], **change}]})

    @unittest.skipUnless(fastjsonschema, "Install requirements-dev.txt to test the schemas")
    def test_edit_schema(self):
        check = fastjsonschema.compile(catalog.load("examples/edits.schema.json"))
        check(self.edits)
        note = next(iter(self.edits.values()))
        for change in [{"voice": "choir"}, {"use": " "}, {"draft": {"title": "x" * 31}},
                       {"draft": {"style": "x" * 101}}, {"extra": "x"}]:
            with self.subTest(change=change), self.assertRaises(fastjsonschema.JsonSchemaException):
                check({"sample": {**note, **change}})

    @unittest.skipUnless(fastjsonschema, "Install requirements-dev.txt to test the schemas")
    def test_listening_schema(self):
        check = fastjsonschema.compile(catalog.load("examples/listening.schema.json"))
        check(self.plans)
        plan = self.plans["experiments"][0]
        for change in [{"a": {}}, {"status": "completed"}, {"results": []}, {"variable": "unknown"},
                       {"a": {**plan["a"], "instrumental": "true"}}]:
            with self.subTest(change=change), self.assertRaises(fastjsonschema.JsonSchemaException):
                check({**self.plans, "experiments": [{**plan, **change}]})


class SearchTests(unittest.TestCase):
    def search(self, *args, status=0):
        result = subprocess.run([sys.executable, "-I", "-B", str(catalog.ROOT / "catalog.py"), "find", *args],
                                text=True, capture_output=True, cwd=catalog.ROOT / "examples")
        self.assertEqual(result.returncode, status, result.stderr)
        return result.stdout

    def test_intersection_and_inclusive_tempo(self):
        for bpm in ("80", "100"):
            hits = json.loads(self.search("--bpm", bpm, "--mood", "WARM", "--instrument", "trump",
                                          "--voice", "instrumental", "--use", "Podcast", "--format", "json"))
            self.assertEqual(len(hits), 1)
            self.assertEqual(hits[0]["draft"]["instrumental"], "true")
            self.assertEqual(hits[0]["url"], catalog.draft_url(hits[0]))

    def test_copy_url_and_no_matches(self):
        row = catalog.load("templates/genres.json")["genres"][0]
        self.assertEqual(self.search("--id", row["id"], "--format", "copy"), row["example_prompt"] + "\n")
        self.assertEqual(self.search("--id", row["id"], "--format", "url"), catalog.draft_url(row) + "\n")
        self.assertEqual(self.search("--id", "missing", "--format", "json"), "[]\n")
        self.assertEqual(self.search("--id", "missing", status=1), "")
        self.assertEqual(self.search("--bpm", "0", status=2), "")


if __name__ == "__main__":
    unittest.main()
