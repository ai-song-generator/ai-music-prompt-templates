import csv
import hashlib
import io
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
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
        rows = {row["id"]: row for row in self.rows}
        for tag, count in (("v1.0.0", 8), ("v1.1.0", 16), ("v1.2.0", 40)):
            digests = catalog.load(f"tests/{tag}.sha256.json")
            self.assertEqual(len(digests), count)
            for key, digest in digests.items():
                with self.subTest(tag=tag, key=key):
                    row = rows[key]
                    value = json.dumps(row, sort_keys=True) + "\n" + catalog.draft_url(row)
                    self.assertEqual(hashlib.sha256(value.encode()).hexdigest(), digest)

    def test_independent_of_count_id_and_wording(self):
        # Never borrow a public row. Its range, mood and position can all change.
        row = {
            "id": "another",
            "name": "Cello",
            "vocals": "instruments alone",
            "example_prompt": "A cello at 90 BPM.",
            "bpm_range": "80-100",
            "moods": ["quiet"],
            "instruments": ["cello"],
            "recommended_structure": ["Theme"],
        }
        note = {
            "before": "Quiet walk",
            "voice": "instrumental",
            "use": "A walk",
            "edit": "Delay the cello.",
        }
        edits = {**self.edits, "another": note}
        for order in [self.rows + [row], [row] + list(reversed(self.rows))]:
            data = {**self.data, "genres": order}
            catalog.validate(data, edits)
            catalog.validate_plans(data, edits, self.plans)
            bundle = catalog.document(order, edits)
            self.assertEqual(len(bundle["templates"]), len(order))
            self.assertIn(catalog.draft_url(row, note), catalog.examples(order, edits))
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
        key = "pop"
        row = next(r for r in self.rows if r["id"] == key)
        for change in [
            {"use": " "},
            {"voice": "yes"},
            {"voice": True},
            {"featured": "yes"},
            {"before": row["example_prompt"].split(".")[0]},
            {"draft": {"prompt": "110 BPM."}},
            {"draft": {}},
            {"style": "Pop"},
        ]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                catalog.validate(self.data, {**self.edits, key: {**self.edits[key], **change}})
        del self.edits[key]
        with self.assertRaisesRegex(ValueError, "editorial note"):
            catalog.validate(self.data, self.edits)

    def test_featured_count(self):
        for value in (True, False):
            with self.assertRaises(ValueError):
                catalog.validate(self.data, {k: {**n, "featured": value} for k, n in self.edits.items()})

    def test_notes_for_alternate_ideas(self):
        row = next(r for r in self.rows if r["id"] == "pop")
        for field, value in [
            ("aliases", []),
            ("aliases", ["Drums", "drums"]),
            ("aliases", "song"),
            ("why", ""),
            ("fix", "note\nmore"),
            ("variation", "Quiet music"),
            ("variation", "110 BPM. Different tempo."),
            ("variation", "118 BPM. " + "x" * 192),
            ("variation", row["example_prompt"]),
            ("variation", self.edits["pop"]["draft"]["prompt"].upper()),
        ]:
            with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                catalog.validate(self.data, {**self.edits, "pop": {**self.edits["pop"], field: value}})

    def test_bad_template_fields(self):
        original = next(r for r in self.rows if r["id"] == "pop")
        for field, invalid in [
            ("recommended_structure", ["Intro", " "]),
            ("name", "line\nbreak"),
            ("recommended_structure", ["[Chorus]"]),
            ("moods", ["Warm", "warm"]),
            ("moods", []),
            ("vocals", " "),
            ("instruments", "piano"),
            ("name", "unclosed]("),
            ("name", "A | B"),
            ("bpm_range", "0-140"),
            ("bpm_range", "140-118"),
            ("bpm_range", "72-80"),
            ("example_prompt", "No tempo."),
            ("example_prompt", "118 BPM or 120 BPM."),
        ]:
            with self.subTest(field=field, value=invalid), self.assertRaises(ValueError):
                rows = [{**r, field: invalid} if r is original else r for r in self.rows]
                catalog.validate({**self.data, "genres": rows}, self.edits)

    def test_utf16_boundaries(self):
        row = next(r for r in self.rows if r["id"] == "rnb-neo-soul")
        for field, limit in (("style", 100), ("title", 30), ("prompt", 200)):
            with self.subTest(field=field):
                text = "x" * (limit - 2) + "\U0001f3b5"
                note = {"voice": "vocal", "draft": {field: text}}
                self.assertEqual(catalog.draft_fields(row, note)[field], text)
                note["draft"][field] += "x"
                with self.assertRaisesRegex(ValueError, f"{limit} UTF-16"):
                    catalog.draft_url(row, note)

    def test_invalid_urls(self):
        for change in [
            {"title": " "},
            {"prompt": "zero\x00"},
            {"mode": "lyrics"},
            {"style": " trailing "},
            {"instrumental": "yes"},
            {"prompt": "\ud800"},
        ]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                catalog.draft_url(self.rows[0], {"voice": "vocal", "draft": change})
        with self.assertRaises(ValueError):
            catalog.draft_url({"id": "bad#?&"}, {"voice": "vocal"})

    def test_url_escaping(self):
        text = "R&B + 100% #1 / café? (hi)"
        note = {"voice": "vocal", "draft": {"style": text, "title": text}}
        parts = urlsplit(catalog.draft_url({"id": "test", "example_prompt": text}, note))
        self.assertEqual(
            parse_qs(parts.fragment.split("?")[1]),
            {"mode": ["idea"], "prompt": [text], "title": [text], "style": [text]},
        )

    def test_published_links_round_trip(self):
        page = (catalog.ROOT / "examples/try.md").read_text(encoding="utf-8")
        self.assertEqual(page, catalog.examples(self.rows, self.edits))
        links = re.findall(r"\[A\]\(([^)]+)\)", page)
        self.assertEqual(len(links), len(self.rows))
        self.assertEqual(len(set(links)), len(links))
        for row, link in zip(self.rows, links):
            key = row["id"]
            with self.subTest(id=key):
                note = self.edits[key]
                parts = urlsplit(link)
                self.assertEqual(
                    (parts.scheme, parts.netloc, parts.path),
                    ("https", "songbounce.com", "/ai-music-generator"),
                )
                self.assertEqual(
                    parse_qs(parts.query, keep_blank_values=True),
                    {
                        "utm_source": ["github"],
                        "utm_medium": ["referral"],
                        "utm_campaign": ["open_tools"],
                        "utm_content": ["prompt_" + key],
                    },
                )
                fragment, payload = parts.fragment.split("?")
                self.assertEqual(fragment, "draft")
                expected = {"mode": "idea", "prompt": row["example_prompt"], **note.get("draft", {})}
                if note["voice"] == "instrumental":
                    expected["instrumental"] = "true"
                self.assertEqual(
                    parse_qs(payload, keep_blank_values=True), {k: [v] for k, v in expected.items()}
                )
                self.assertIn(f"(#template-{key})", page)
                self.assertEqual(page.count(f'<a name="template-{key}"></a>'), 1)
                entry = page.split(f'<a name="template-{key}"></a>', 1)[1].split("<a name=", 1)[0]
                self.assertIn(note["before"], entry)
                for field in ("why", "fix", "edit"):
                    if field in note:
                        self.assertIn(note[field], entry)
                for value in (expected["prompt"], note.get("variation", expected["prompt"])):
                    self.assertIn(f"```text\n{value}\n```", entry)

    def test_draft_variants(self):
        page = (catalog.ROOT / "examples/try.md").read_text(encoding="utf-8")
        rows = [row for row in self.rows if "variation" in self.edits[row["id"]]]
        links = re.findall(r"\[B\]\(([^)]+)\)", page)
        self.assertEqual(len(rows), len(links))
        self.assertEqual(len(links), len(set(links)))
        for row, link in zip(rows, links):
            key = row["id"]
            note = self.edits[key]
            with self.subTest(key=key):
                a = urlsplit(catalog.draft_url(row, note))
                b = urlsplit(link)
                self.assertEqual(link, catalog.draft_url(row, note, variation="b"))
                self.assertEqual(b[:3], a[:3])
                self.assertEqual(b.query, a.query + "_b")
                self.assertTrue(b.fragment.startswith("draft?"))
                before = parse_qs(a.fragment[6:], keep_blank_values=True)
                after = parse_qs(b.fragment[6:], keep_blank_values=True)
                self.assertNotEqual(before["prompt"], after["prompt"])
                self.assertEqual(after, {**before, "prompt": [note["variation"]]})
        note = {**self.edits["pop"]}
        del note["variation"]
        for variant in ("b", "", "missing"):
            with self.assertRaises(ValueError):
                catalog.draft_url(rows[0], note, variation=variant)

    def test_arrangement_plan_agrees_with_catalog(self):
        plan = next(p for p in self.plans["experiments"] if p["id"] == "shaker-entry")
        self.assertIn("verse two", plan["a"]["prompt"])
        self.assertIn("verse one", plan["b"]["prompt"])
        reversed_pair = {**plan, "a": plan["b"], "b": plan["a"]}
        with self.assertRaises(ValueError):
            catalog.validate_plans(self.data, self.edits, {**self.plans, "experiments": [reversed_pair]})

    def test_readme_matches_catalog(self):
        text = (catalog.ROOT / "README.md").read_text(encoding="utf-8")
        row = next(r for r in self.rows if self.edits[r["id"]].get("featured"))
        self.assertEqual(text, catalog.readme(text, self.rows))
        self.assertEqual(text.count("#draft?"), 1)
        self.assertIn(catalog.draft_url(row), text)
        self.assertIn(" → ".join(row["recommended_structure"]), text)
        self.assertIn(row["example_prompt"], text)

    def test_malformed_listening_plan_data(self):
        plan = self.plans["experiments"][0]
        for value in (None, [], {"id": []}, {**plan, "template_id": []}, {**plan, "id": 0}):
            with self.subTest(value=value), self.assertRaises(ValueError):
                catalog.validate_plans(self.data, self.edits, {**self.plans, "experiments": [value]})

    def test_plans_are_unrun_and_controlled(self):
        experiments = self.plans["experiments"]
        self.assertEqual(
            {p["variable"] for p in experiments}, {"instrumental", "tempo", "arrangement", "prompt-detail"}
        )
        for plan in experiments:
            for change in [
                {"status": "finished"},
                {"results": "winner"},
                {"template_id": "missing"},
                {"b": plan["a"]},
                {"b": {**plan["b"], "style": "another"}},
                {"a": {**plan["a"], "prompt": plan["a"]["prompt"] + " Add drums."}},
                {"a": {**plan["a"], "instrumental": 1}},
            ]:
                with self.subTest(plan=plan["id"], change=change), self.assertRaises(ValueError):
                    plans = {**self.plans, "experiments": [{**plan, **change}]}
                    catalog.validate_plans(self.data, self.edits, plans)

    @unittest.skipUnless(fastjsonschema, "Install requirements-dev.txt to test the schemas")
    def test_catalog_schema(self):
        check = fastjsonschema.compile(catalog.load("templates/genres.schema.json"))
        check(self.data)
        for change in [
            {"id": "Bad ID"},
            {"moods": []},
            {"unknown": 1},
            {"recommended_structure": [" "]},
            {"example_prompt": "No tempo."},
        ]:
            with self.subTest(change=change), self.assertRaises(fastjsonschema.JsonSchemaException):
                check({**self.data, "genres": [{**self.rows[0], **change}]})

    @unittest.skipUnless(fastjsonschema, "Install requirements-dev.txt to test the schemas")
    def test_edit_schema(self):
        check = fastjsonschema.compile(catalog.load("examples/edits.schema.json"))
        check(self.edits)
        note = next(iter(self.edits.values()))
        for change in [
            {"voice": "choir"},
            {"aliases": ["repeat", "repeat"]},
            {"aliases": ["  "]},
            {"variation": "Quiet music"},
            {"variation": "120 BPM " + "x" * 193},
            {"why": ""},
            {"fix": False},
            {"use": " "},
            {"draft": {"title": "x" * 31}},
            {"draft": {"style": "x" * 101}},
            {"extra": "x"},
        ]:
            with self.subTest(change=change), self.assertRaises(fastjsonschema.JsonSchemaException):
                check({"sample": {**note, **change}})

    @unittest.skipUnless(fastjsonschema, "Install requirements-dev.txt to test the schemas")
    def test_listening_schema(self):
        check = fastjsonschema.compile(catalog.load("examples/listening.schema.json"))
        check(self.plans)
        plan = self.plans["experiments"][0]
        for change in [
            {"a": {}},
            {"status": "completed"},
            {"results": []},
            {"variable": "unknown"},
            {"a": {**plan["a"], "instrumental": "true"}},
        ]:
            with self.subTest(change=change), self.assertRaises(fastjsonschema.JsonSchemaException):
                check({**self.plans, "experiments": [{**plan, **change}]})


class SearchTests(unittest.TestCase):
    def search(self, *args, status=0):
        result = subprocess.run(
            [sys.executable, "-I", "-B", str(catalog.ROOT / "catalog.py"), "find", *args],
            encoding="utf-8",
            capture_output=True,
            cwd=catalog.ROOT / "examples",
        )
        self.last_error = result.stderr
        self.assertEqual(result.returncode, status, result.stderr)
        return result.stdout

    def test_exact_id_filter_diagnostics(self):
        for key, flag, value, expected in (
            ("jazz-podcast", "--bpm", "79", "80 to 100 BPM"),
            ("jazz-podcast", "--bpm", "101", "80 to 100 BPM"),
            ("jazz-podcast", "--voice", "vocal", "instrumental"),
            ("pop", "--voice", "instrumental", "vocal"),
        ):
            with self.subTest(key=key, flag=flag, value=value):
                args = ("--id", key, flag, value)
                self.assertEqual(self.search(*args, status=1), "")
                for detail in (key, value, expected):
                    self.assertIn(detail, self.last_error)
                self.assertEqual(self.search(*args, "--format", "json"), "[]\n")
                self.assertEqual(self.last_error, "")
        for bpm in ("80", "100"):
            self.assertIn("88 BPM", self.search("--id", "jazz-podcast", "--bpm", bpm))
        self.assertEqual(self.search("--id", "jaz-podcast", status=1), "")
        self.assertIn("Try an ID on its own: jazz-podcast", self.last_error)

    def test_intersection_and_inclusive_tempo(self):
        for bpm in ("80", "100"):
            hits = json.loads(
                self.search(
                    "--bpm",
                    bpm,
                    "--mood",
                    "WARM",
                    "--instrument",
                    "trump",
                    "--voice",
                    "instrumental",
                    "--use",
                    "Podcast",
                    "--format",
                    "json",
                )
            )
            item = next(hit for hit in hits if hit["id"] == "jazz-podcast")
            self.assertEqual(item["draft"]["instrumental"], "true")
            self.assertEqual(item["url"], catalog.draft_url(item))

    def test_copy_url_and_no_matches(self):
        row = catalog.load("templates/genres.json")["genres"][0]
        self.assertEqual(self.search("--id", row["id"], "--format", "copy"), row["example_prompt"] + "\n")
        self.assertEqual(self.search("--id", row["id"], "--format", "url"), catalog.draft_url(row) + "\n")
        self.assertEqual(self.search("--id", "missing", "--format", "json"), "[]\n")
        self.assertEqual(self.search("--id", "missing", status=1), "")
        self.assertEqual(self.search("--bpm", "0", status=2), "")

    def test_aliases_and_combined_filters(self):
        for term, key in [
            ("Duet", "folk-duet"),
            ("RAP", "hip-hop-boom-bap"),
            ("rap beat", "hip-hop-boom-bap"),
            ("Lo-Fi", "lofi-instrumental"),
            ("lofi", "lofi-instrumental"),
            ("R&B", "rnb-neo-soul"),
            ("cinematic piano", "emotional-piano"),
        ]:
            with self.subTest(term=term):
                results = json.loads(self.search("--query", term, "--format", "json"))
                self.assertIn(key, [r["id"] for r in results])
        results = self.search("--voice", "instrumental", "--query", "jazz speech", "--format", "json")
        self.assertEqual(json.loads(results)[0]["id"], "jazz-podcast")
        self.assertEqual(
            self.search(
                "--id", "folk-duet", "--voice", "instrumental", "--query", "duet", "--format", "json"
            ),
            "[]\n",
        )
        self.assertEqual(self.search("--query", "piano nonexistent", "--format", "json"), "[]\n")
        self.assertEqual(self.search("--query", "podcas", status=1), "")
        self.assertIn("jazz-podcast", self.last_error)
        self.assertEqual(self.search("--query", "  ", status=2), "")
        self.assertEqual(self.search("--query", "...", status=1), "")
        self.assertEqual(self.search("--query", "duet", "--similar-to", "folk-duet", status=2), "")
        self.assertEqual(
            self.search("--query", "nonexistent", "--id", "folk-duet", "--format", "json"), "[]\n"
        )
        self.assertEqual(self.search("--query", "duet", "--id", "folk-duet").split()[0], "folk-duet")

    def test_search_prefers_titles_then_aliases_then_instruments(self):
        row = next(r for r in catalog.load("templates/genres.json")["genres"] if r["id"] == "pop")
        note = catalog.load("examples/edits.json")["pop"]
        query = catalog.words("flute")
        exact = catalog.relevance({**row, "name": "Flute"}, note, query)
        title = catalog.relevance({**row, "name": "Flute Trio"}, note, query)
        alias = catalog.relevance(row, {**note, "aliases": ["flute trio"]}, query)
        instrument = catalog.relevance({**row, "instruments": ["flute"]}, note, query)
        partial = catalog.relevance({**row, "instruments": ["flutes"]}, note, query)
        self.assertTrue(exact > title > alias > instrument > partial == 0)

    def test_suggestions_are_filtered_distinct_and_exclude_input(self):
        results = json.loads(self.search("--similar-to", "acoustic-folk", "--format", "json"))
        ids = {item["id"] for item in results}
        self.assertTrue(1 <= len(results) <= 3)
        self.assertEqual(len(results), len(ids))
        self.assertNotIn("acoustic-folk", ids)
        self.assertTrue(all(item["voice"] == "vocal" for item in results))
        self.assertEqual(
            self.search("--similar-to", "acoustic-folk", "--voice", "instrumental", "--format", "json"),
            "[]\n",
        )
        self.assertEqual(self.search("--similar-to", "acustic-folk", status=1), "")
        self.assertIn("acoustic-folk", self.last_error)

    def test_copy_fields_and_variant(self):
        fields = catalog.load("examples/edits.json")["pop"]
        editor = self.search("--id", "pop", "--format", "editor")
        self.assertIn("Idea: " + fields["draft"]["prompt"] + "\n", editor)
        self.assertIn("Styles: " + fields["draft"]["style"] + "\n", editor)
        self.assertIn("Instrumental: off", editor)
        b = self.search("--id", "pop", "--format", "editor", "--variation", "b")
        self.assertEqual(b, editor.replace(fields["draft"]["prompt"], fields["variation"]))
        self.assertEqual(
            self.search("--id", "pop", "--format", "copy", "--variation", "b"), fields["variation"] + "\n"
        )
        self.assertIn("Instrumental: on", self.search("--id", "lofi-instrumental", "--format", "editor"))
        self.assertEqual(self.search("--variation", "b", "--format", "json", status=2), "")
        self.assertEqual(self.search("--variation", "a", "--format", "outline", status=2), "")

    def test_url_export_matches_both_catalog_links(self):
        for pick in ("a", "b"):
            rows = catalog.load("templates/genres.json")["genres"]
            notes = catalog.load("examples/edits.json")
            selected = [r for r in rows if pick == "a" or "variation" in notes[r["id"]]]
            args = ["--variation", pick, "--format", "url"]
            if len(selected) != len(rows):
                self.assertEqual(self.search(*args, status=1), "")
                continue
            actual = self.search(*args).splitlines()
            self.assertEqual(actual, [catalog.draft_url(r, notes[r["id"]], variation=pick) for r in rows])
            if pick == "a":
                self.assertEqual(actual, self.search("--format", "url").splitlines())

    def test_outlines_keep_repeated_sections_and_refuse_ambiguous_results(self):
        expected = next(
            row["recommended_structure"]
            for row in catalog.load("templates/genres.json")["genres"]
            if row["id"] == "acoustic-folk"
        )
        result = self.search("--id", "acoustic-folk", "--format", "outline")
        self.assertEqual(result, "\n\n".join(f"[{label}]" for label in expected) + "\n")
        self.assertEqual(self.search("--id", "jazz-podcast", "--format", "outline", status=1), "")
        self.assertIn("instrumental", self.last_error)
        self.assertEqual(self.search("--format", "outline", status=1), "")
        self.assertIn("--id", self.last_error)


class ExportTests(unittest.TestCase):
    def setUp(self):
        self.rows = catalog.load("templates/genres.json")["genres"]
        self.edits = catalog.load("examples/edits.json")
        self.document = catalog.document(self.rows, self.edits)
        self.records = self.document["templates"]

    def test_exports_include_the_complete_editor_settings_and_notes(self):
        self.assertEqual(self.document["catalog_version"], catalog.VERSION)
        self.assertEqual(len(self.records), len(self.rows))
        for item, row in zip(self.records, self.rows):
            key = row["id"]
            note = self.edits[key]
            with self.subTest(key=key):
                self.assertEqual({k: item[k] for k in row}, row)
                self.assertEqual(
                    {k: item[k] for k in note if k != "draft"},
                    {k: v for k, v in note.items() if k != "draft"},
                )
                self.assertIs(item["editor"]["instrumental"], note["voice"] == "instrumental")
                self.assertEqual(
                    item["editor"]["prompt"], note.get("draft", {}).get("prompt", row["example_prompt"])
                )
                self.assertEqual(item["url"], catalog.draft_url(row, note))

    def test_generated_files_round_trip(self):
        outputs = catalog.generated(self.rows, self.edits)
        catalog.sync(outputs)
        self.assertEqual(json.loads(outputs["dist/catalog.json"]), self.document)
        records = [json.loads(line) for line in outputs["dist/prompts.jsonl"].splitlines()]
        self.assertEqual(records, self.records)
        sheet = csv.DictReader(io.StringIO(outputs["dist/prompts.csv"]))
        structured = {"aliases", "moods", "instruments", "recommended_structure", "editor", "featured"}
        unpacked = [
            {k: json.loads(v) if k in structured else v for k, v in row.items() if v} for row in sheet
        ]
        self.assertEqual(unpacked, self.records)

    @unittest.skipUnless(shutil.which("node"), "Install Node.js 18+ for the offline JavaScript example")
    def test_javascript_import_and_unicode_patterns(self):
        js = """
        const schema = require('./dist/catalog.schema.json')
        const data = require('./dist/catalog.json')
        const pattern = new RegExp(schema.definitions.template.properties.url.pattern, 'u')
        if (!data.templates.every(t => pattern.test(t.url))) process.exit(1)
        """
        subprocess.run(["node", "-e", js], check=True, cwd=catalog.ROOT)
        script = catalog.ROOT / "examples/read-catalog.mjs"
        result = subprocess.run(
            ["node", str(script), "84"], check=True, capture_output=True, cwd=catalog.ROOT / "tests"
        )
        expected = [
            {key: r[key] for key in ("id", "use", "editor")}
            for r in self.records
            if r["editor"]["instrumental"] and catalog.bounds(r)[0] <= 84 <= catalog.bounds(r)[1]
        ]
        self.assertEqual(json.loads(result.stdout), expected)

    def test_csv_quoting_and_formula_guard(self):
        text = 'Café, one "note"'
        record = {**self.records[0], "before": text}
        self.assertEqual(next(csv.DictReader(io.StringIO(catalog.csv_text([record]))))["before"], text)
        for value in ("=1+2", "+1", "-1", "@NOW()"):
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, "CSV"):
                catalog.csv_text([{**record, "before": value}])

    def test_missing_stale_and_repeat_writes(self):
        outputs = {"dist/demo.txt": "hello\n"}
        with tempfile.TemporaryDirectory() as tmp, patch.object(catalog, "ROOT", Path(tmp)):
            with self.assertRaisesRegex(ValueError, "stale"):
                catalog.sync(outputs)
            catalog.sync(outputs, write=True)
            with patch.object(Path, "write_bytes", side_effect=AssertionError("unexpected rewrite")):
                catalog.sync(outputs, write=True)
            (Path(tmp) / "dist/demo.txt").write_bytes(b"old")
            with self.assertRaisesRegex(ValueError, "stale"):
                catalog.sync(outputs)

    @unittest.skipUnless(fastjsonschema, "Install requirements-dev.txt to test the schemas")
    def test_download_schema(self):
        check = fastjsonschema.compile(catalog.document_schema())
        check(self.document)
        row = self.records[0]
        for field in [
            {"editor": {**row["editor"], "instrumental": "true"}},
            {"editor": {**row["editor"], "instrumental": not row["editor"]["instrumental"]}},
            {"url": "https://example.org/"},
            {"aliases": ["loop", "loop"]},
            {"variation": "No tempo"},
            {"unknown": True},
        ]:
            with self.subTest(field=field), self.assertRaises(fastjsonschema.JsonSchemaException):
                check({**self.document, "templates": [{**row, **field}]})


if __name__ == "__main__":
    unittest.main()
