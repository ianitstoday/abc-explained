"""Integrity and honesty checks for the generated reading site."""

from copy import deepcopy
from pathlib import Path
from string import Template
from tempfile import TemporaryDirectory
import importlib.util
from hashlib import sha256
import json
import shutil
import unittest


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("site_build", ROOT / "scripts/build.py")
site = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(site)


class ReadingSiteTests(unittest.TestCase):
    def copy_inputs(self, root):
        for name in ["sources", "reviews", "chapters"]:
            shutil.copytree(ROOT / name, root / name)
        shutil.copy(ROOT / "project.json", root / "project.json")

    def test_all_pinned_sources_have_their_supplied_placeholders(self):
        manifest, project, texts = site.read_inputs()
        self.assertEqual(len(texts), 41)
        self.assertEqual(len(project["statements"]), 41)
        self.assertEqual(manifest["archive_sha256"], "8320c39d8c43ba74d4ba5d3b2e3bb87a6340764d1c2e5d923d3f99f848636796")
        self.assertIn("theorem statement : Statement := sorry", texts["AbcInequalityRationals"])

    def test_changed_source_or_archive_is_rejected(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            self.copy_inputs(root)
            path = root / "sources/statements/AbcInequalityRationals.lean"
            original = path.read_bytes()
            path.write_bytes(original.replace(b":= sorry", b":= by trivial"))
            with self.assertRaisesRegex(ValueError, "differs from archive"):
                site.read_inputs(root)
            path.write_bytes(original)
            archive = root / "sources/statements_only.tar.gz"
            archive.write_bytes(archive.read_bytes() + b"changed")
            with self.assertRaisesRegex(ValueError, "archive checksum"):
                site.read_inputs(root)

    def test_ai_review_cannot_mark_prose_human_reviewed(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            self.copy_inputs(root)
            project = deepcopy(json.loads((ROOT / "project.json").read_text()))
            entry = next(e for e in project["statements"] if e["id"] == "AbcInequalityRationals")
            entry["explanation"] = "reviewed"
            entry["review"] = "ai_source_reviewed"
            (root / "project.json").write_text(json.dumps(project))
            with self.assertRaisesRegex(ValueError, "require recorded human review"):
                site.read_inputs(root)

    def test_review_does_not_follow_a_changed_chapter(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            self.copy_inputs(root)
            project_path = root / "project.json"
            project = json.loads(project_path.read_text())
            statement = "AbcInequalityRationals"
            entry = next(e for e in project["statements"] if e["id"] == statement)
            entry.update(chapter="chapters/test-review-binding.html", explanation="draft", review="ai_source_reviewed")
            chapter = root / "chapters/test-review-binding.fragment.html"
            chapter.write_text("<h1>Test-only chapter fixture</h1><p>Original fixture prose.</p>")
            evidence = root / "reviews/test-review-binding.md"
            evidence.write_text("Test-only synthetic evidence fixture; this is not a real prose review.")
            project["reviews"] = [r for r in project["reviews"] if r["statement"] != statement]
            project["reviews"].append({
                "statement": statement,
                "kind": "ai_source_reviewed",
                "reviewer": "TEST-ONLY synthetic reviewer",
                "reviewed_at": "2000-01-01T00:00:00+00:00",
                "path": evidence.relative_to(root).as_posix(),
                "source_sha256": sha256((root / "sources/statements/AbcInequalityRationals.lean").read_bytes()).hexdigest(),
                "chapter_sha256": sha256(chapter.read_bytes()).hexdigest(),
            })
            project_path.write_text(json.dumps(project))
            site.read_inputs(root)
            chapter.write_text(chapter.read_text() + "<p>Unreviewed addition.</p>")
            with self.assertRaisesRegex(ValueError, "Review status needs an evidence file"):
                site.read_inputs(root)

    def test_review_is_bound_to_its_own_chapter(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            self.copy_inputs(root)
            project_path = root / "project.json"
            project = json.loads(project_path.read_text())
            entry = next(e for e in project["statements"] if e["id"] == "EffectiveRoth")
            entry.update(chapter="chapters/second.html", explanation="draft", review="ai_source_reviewed")
            (root / "chapters/second.fragment.html").write_text("<h1>A different chapter</h1>")
            record = deepcopy(project["reviews"][0])
            record.update(statement="EffectiveRoth", source_sha256=sha256((root / "sources/statements/EffectiveRoth.lean").read_bytes()).hexdigest())
            project["reviews"].append(record)
            project_path.write_text(json.dumps(project))
            with self.assertRaisesRegex(ValueError, "matching this chapter and source"):
                site.read_inputs(root)

    def test_chapter_paths_cannot_leave_the_chapter_directory(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            self.copy_inputs(root)
            project_path = root / "project.json"
            project = json.loads(project_path.read_text())
            entry = next(e for e in project["statements"] if e["id"] == "AbcInequalityRationals")
            entry["chapter"] = "chapters/../../outside.html"
            project_path.write_text(json.dumps(project))
            with self.assertRaisesRegex(ValueError, "Invalid chapter path"):
                site.read_inputs(root)

    def test_broken_source_line_links_are_rejected(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            target = root / "source.html"
            target.write_text('<p id="L15">source</p>')
            index = root / "index.html"
            index.write_text('<a href="source.html#L49">missing line</a>')
            with self.assertRaisesRegex(ValueError, "Missing source anchor"):
                site.check_local_links(root, [index, target])
            index.write_text('<a href="source.html#L15">existing line</a>')
            site.check_local_links(root, [index, target])

    def test_source_code_is_escaped_for_display(self):
        body = site.source_body("Example", '<script>alert("test")</script>', {"path": "sources/statements/Example.lean", "sha256": "0" * 64})
        self.assertNotIn("<script>", body)
        self.assertIn("&lt;script&gt;", body)
        self.assertIn('id="L1"', body)

    def test_template_navigation_resolves_for_nested_pages(self):
        template = Template((ROOT / "templates/page.html").read_text())
        rendered = site.page(template, "Title <escaped>", '<h1 id="chapter">Chapter</h1>', "../")
        self.assertIn("Title &lt;escaped&gt;", rendered)
        self.assertIn('href="../assets/site.css"', rendered)
        self.assertIn('href="../chapters/rational-abc.html"', rendered)

    def test_generated_site_has_all_source_pages_and_valid_links(self):
        project = json.loads((ROOT / "project.json").read_text())
        chapters = [ROOT / e["chapter"] for e in project["statements"] if e["chapter"]]
        pages = [ROOT / "index.html", *chapters]
        pages.extend(sorted((ROOT / "source").glob("*.html")))
        self.assertEqual(len(pages), 42 + len(chapters))
        site.check_local_links(ROOT, pages)


if __name__ == "__main__":
    unittest.main()
