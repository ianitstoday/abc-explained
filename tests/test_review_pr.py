"""Trusted PR data validation, race guards and merge boundaries."""

from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import base64
import hashlib
import importlib
import json
import os
import shutil
import sys
import unittest


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
automation = importlib.import_module("review_pr")


class ProsePRTests(unittest.TestCase):
    def setUp(self):
        self.project = json.loads((ROOT / "project.json").read_text())
        self.fragment = "chapters/rational-abc.fragment.html"
        self.chapter = "chapters/rational-abc.html"

    def proposal(self):
        project = deepcopy(self.project)
        entry = next(e for e in project["statements"] if e["id"] == "AbcInequalityRationals")
        entry.update(explanation="draft", review="not_reviewed")
        blobs = {self.fragment: (ROOT / self.fragment).read_bytes(),
                 self.chapter: (ROOT / self.chapter).read_bytes(),
                 "project.json": json.dumps(project).encode()}
        with TemporaryDirectory() as directory:
            root = Path(directory) / "site"
            shutil.copytree(ROOT, root, ignore=shutil.ignore_patterns(".git", "__pycache__"))
            (root / "project.json").write_bytes(blobs["project.json"])
            automation.site.build(root)
            blobs["index.html"] = (root / "index.html").read_bytes()
        return blobs

    def test_accepts_exact_draft_reset_and_preserves_review_history(self):
        blobs = self.proposal()
        self.assertEqual(automation.validate_changes(self.project, blobs),
                         ("AbcInequalityRationals", self.fragment, self.chapter))
        automation.candidate_build(blobs)

    def test_new_chapter_can_register_one_known_source(self):
        project = deepcopy(self.project)
        entry = next(e for e in project["statements"] if e["id"] == "EffectiveRoth")
        entry.update(chapter="chapters/roth.html", explanation="draft", review="not_reviewed")
        blobs = {"chapters/roth.fragment.html": b"<h1>Roth draft</h1>",
                 "chapters/roth.html": b"generated later", "project.json": json.dumps(project).encode()}
        self.assertEqual(automation.validate_changes(self.project, blobs)[0], "EffectiveRoth")

    def test_source_code_other_chapters_and_review_forgery_are_held(self):
        for path in ["scripts/build.py", "sources/statements/AbcInequalityRationals.lean",
                     ".github/workflows/checks.yml", "reviews/forged.md", "chapters/another.html"]:
            with self.subTest(path=path):
                blobs = self.proposal()
                blobs[path] = b"changed"
                with self.assertRaises(automation.Hold):
                    automation.validate_changes(self.project, blobs)
        for mutate in [lambda p: p["reviews"].clear(),
                       lambda p: p["statements"][0].update(title="Forged title"),
                       lambda p: p["statements"][1].update(review="human_reviewed"),
                       lambda p: p.update(scope="Proof verified")]:
            blobs = self.proposal()
            project = json.loads(blobs["project.json"])
            mutate(project)
            blobs["project.json"] = json.dumps(project).encode()
            with self.assertRaises(automation.Hold):
                automation.validate_changes(self.project, blobs)

    def test_duplicate_json_keys_are_held(self):
        blobs = self.proposal()
        blobs["project.json"] = blobs["project.json"].replace(b'{', b'{"name":"forged",', 1)
        with self.assertRaisesRegex(automation.Hold, "Duplicate"):
            automation.validate_changes(self.project, blobs)

    def test_active_markup_size_and_missing_generated_page_are_held(self):
        for fragment in [b'<svg/onload="alert(1)">', b"x" * 32769, b"<p>text\x00</p>"]:
            blobs = self.proposal()
            blobs[self.fragment] = fragment
            with self.assertRaises(ValueError):
                automation.validate_changes(self.project, blobs)
        blobs = self.proposal()
        del blobs[self.chapter]
        with self.assertRaises(automation.Hold):
            automation.validate_changes(self.project, blobs)

    def test_generated_page_cannot_smuggle_different_content(self):
        blobs = self.proposal()
        blobs[self.chapter] += b"<script>alert(1)</script>"
        with self.assertRaisesRegex(automation.Hold, "Generated pages"):
            automation.candidate_build(blobs)

    def test_trusted_build_rejects_nonexistent_source_anchor(self):
        blobs = self.proposal()
        blobs[self.fragment] += b'<p><a href="../source/AbcInequalityRationals.html#L99999">Source</a></p>'
        with self.assertRaisesRegex(ValueError, "Missing source anchor"):
            automation.candidate_build(blobs)

    def test_symlink_executable_deletion_and_hidden_script_are_held_before_blob_fetch(self):
        path = self.fragment
        for old, new in [({}, {path: {"mode": "120000", "type": "blob"}}),
                         ({}, {path: {"mode": "100755", "type": "blob"}}),
                         ({path: {"mode": "100644", "type": "blob"}}, {}),
                         ({}, {"scripts/evil.py": {"mode": "100644", "type": "blob"}})]:
            with patch.object(automation, "tree", side_effect=[old, new]), \
                    patch.object(automation, "github") as api:
                with self.assertRaises(automation.Hold):
                    automation.changed_blobs("a" * 40, "b" * 40)
                api.assert_not_called()

    def test_blob_identity_is_bound_to_the_git_tree(self):
        raw = b"<p>exact bytes</p>"
        oid = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
        entry = {"mode": "100644", "type": "blob", "sha": oid, "size": len(raw)}
        response = {"content": base64.b64encode(raw).decode(), "encoding": "base64", "size": len(raw)}
        with patch.object(automation, "tree", side_effect=[{}, {self.fragment: entry}]), \
                patch.object(automation, "github", return_value=response):
            self.assertEqual(automation.changed_blobs("a" * 40, "b" * 40)[self.fragment], raw)
        response["content"] = base64.b64encode(b"same length WRONG").decode()
        with patch.object(automation, "tree", side_effect=[{}, {self.fragment: entry}]), \
                patch.object(automation, "github", return_value=response):
            with self.assertRaises(automation.Hold):
                automation.changed_blobs("a" * 40, "b" * 40)

    def test_head_and_base_races_are_held(self):
        for head, base in [("changed", "base"), ("head", "changed")]:
            with self.assertRaises(automation.Hold):
                automation.same_commits({"head": {"sha": head}, "base": {"sha": base}}, "head", "base")

    def test_merge_requires_strict_enforced_branch_checks(self):
        rules = [{"type": "deletion"}, {"type": "non_fast_forward"},
                 {"type": "required_status_checks", "parameters": {
                     "strict_required_status_checks_policy": True,
                     "do_not_enforce_on_create": False,
                     "required_status_checks": [{"context": "reading-site", "integration_id": 15368}]}}]
        rules = [{**r, "ruleset_id": automation.RULESET_ID, "ruleset_source_type": "Repository",
                  "ruleset_source": automation.REPO} for r in rules]
        self.assertTrue(automation.protection_is_strict(rules))
        for index in range(3):
            self.assertFalse(automation.protection_is_strict(rules[:index] + rules[index + 1:]))
        changed = deepcopy(rules)
        changed[2]["parameters"]["strict_required_status_checks_policy"] = False
        self.assertFalse(automation.protection_is_strict(changed))
        changed = [{**r, "ruleset_id": 999} for r in rules]
        self.assertFalse(automation.protection_is_strict(changed))
        changed = deepcopy(rules)
        changed[2]["parameters"]["required_status_checks"][0]["integration_id"] = 999
        self.assertFalse(automation.protection_is_strict(changed))
        self.assertFalse(automation.protection_is_strict(None))

    def test_merge_posts_exact_head_then_explicitly_requests_pages_build(self):
        head, base = "a" * 40, "b" * 40
        protection = [{"type": "deletion"}, {"type": "non_fast_forward"},
                      {"type": "required_status_checks", "parameters": {
                          "strict_required_status_checks_policy": True,
                          "do_not_enforce_on_create": False,
                          "required_status_checks": [{"context": "reading-site", "integration_id": 15368}]}}]
        protection = [{**r, "ruleset_id": automation.RULESET_ID, "ruleset_source_type": "Repository",
                       "ruleset_source": automation.REPO} for r in protection]
        for state in ("clean", "unstable", "has_hooks"):
            pr = {"head": {"sha": head}, "base": {"sha": base}, "mergeable_state": state}
            with self.subTest(state=state), \
                    patch.dict(os.environ, {"PR_NUMBER": "7", "REVIEWED_HEAD": head, "REVIEWED_BASE": base}), \
                    patch.object(automation, "git_sha", return_value=base), \
                    patch.object(automation, "pull", return_value=pr), \
                    patch.object(automation, "github", side_effect=[protection, {"merged": True}, {"status": "queued"}]) as api:
                automation.merge()
            self.assertEqual(api.call_args_list[1].args[1]["sha"], head)
            self.assertIn("/rules/branches/main", api.call_args_list[0].args[0])
            self.assertEqual(api.call_args_list[1].kwargs["method"], "PUT")
            self.assertTrue(api.call_args_list[2].args[0].endswith("/pages/builds"))

        with patch.dict(os.environ, {"PR_NUMBER": "7", "REVIEWED_HEAD": head, "REVIEWED_BASE": base}), \
                patch.object(automation, "git_sha", return_value=base), \
                patch.object(automation, "pull", return_value=pr), \
                patch.object(automation, "github", side_effect=[protection, automation.APIError("GitHub request failed (HTTP 405)")]) as api:
            with self.assertRaises(automation.APIError):
                automation.merge()
        self.assertEqual(api.call_count, 2)  # A server-rejected merge cannot publish the site.

    def test_failed_or_incomplete_review_never_approves(self):
        with TemporaryDirectory() as directory:
            candidate = Path(directory) / "candidate.json"
            verdict = Path(directory) / "verdict.json"
            candidate.write_text(json.dumps({"head": "a" * 40, "base": "b" * 40, "pr": 7}))
            with patch.dict(os.environ, {"CANDIDATE_PATH": str(candidate), "VERDICT_PATH": str(verdict)}), \
                    patch.object(automation, "pull", return_value={"head": {"sha": "a" * 40}, "base": {"sha": "b" * 40}}), \
                    patch.object(automation, "output") as out, patch.object(automation, "set_status") as status:
                automation.report()
            out.assert_called_once_with(approved="false")
            self.assertEqual(status.call_args.args[1], "failure")


if __name__ == "__main__":
    unittest.main()
