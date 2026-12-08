"""Review one prose-only PR using trusted main code; never check out PR code."""

from copy import deepcopy
from hashlib import sha1, sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener
import base64
import json
import os
import re
import shutil
import subprocess
import sys
import time

import build as site
from ai_review import ReviewError, review as source_review, validate_result
from prose_html import validate_fragment


ROOT = Path(__file__).resolve().parents[1]
REPO = "ianitstoday/abc-explained"
REPO_ID = 1488706934
RULESET_ID = 29035530
CONTEXT = "AI prose source review"
SHA = re.compile(r"[0-9a-f]{40}")
FRAGMENT = re.compile(r"chapters/[a-z0-9-]+\.fragment\.html")


class Hold(ValueError):
    """A contribution needs an update or a maintainer's decision."""


class APIError(RuntimeError):
    pass


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def github(path, data=None, method=None):
    # Neither tokens nor API error bodies belong in public runner logs.
    token = os.environ.get("GITHUB_TOKEN")
    if not token or not path.startswith("/"):
        raise APIError("GitHub credentials or API path unavailable")
    request = Request(
        "https://api.github.com" + path,
        data=json.dumps(data).encode() if data is not None else None,
        headers={"Authorization": "Bearer " + token,
                 "Accept": "application/vnd.github+json", "User-Agent": "abc-prose-review",
                 "Content-Type": "application/json"},
        method=method,
    )
    try:
        with build_opener(NoRedirect).open(request, timeout=30) as response:
            raw = response.read(3_000_001)
        if len(raw) > 3_000_000:
            raise APIError("GitHub response exceeded the limit")
        return json.loads(raw) if raw else {}
    except HTTPError as error:
        raise APIError(f"GitHub request failed (HTTP {error.code})") from None
    except (URLError, TimeoutError, json.JSONDecodeError):
        raise APIError("GitHub request failed") from None


def git_sha():
    return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()


def output(**values):
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as stream:
            for name, value in values.items():
                stream.write(f"{name}={value}\n")


def pr_number():
    value = os.environ.get("PR_NUMBER", "")
    if not re.fullmatch(r"[1-9][0-9]{0,7}", value):
        raise Hold("A valid pull request number is required")
    return int(value)


def pull(number):
    pr = github(f"/repos/{REPO}/pulls/{number}")
    if (pr["state"] != "open" or pr["draft"] or pr["base"]["ref"] != "main"
            or pr["base"]["repo"]["id"] != REPO_ID):
        raise Hold("Automatic review requires an open, non-draft PR targeting main")
    if not all(SHA.fullmatch(pr[side]["sha"]) for side in ("head", "base")):
        raise Hold("Invalid commit identity")
    return pr


def tree(commit):
    result = github(f"/repos/{REPO}/git/trees/{commit}?recursive=1")
    if result.get("truncated"):
        raise Hold("The full Git tree could not be read")
    return {e["path"]: e for e in result["tree"] if e["type"] != "tree"}


def changed_blobs(base, head):
    old, new = tree(base), tree(head)
    paths = {p for p in old.keys() | new.keys() if old.get(p) != new.get(p)}
    if not 1 <= len(paths) <= 4:
        raise Hold("Automatic review accepts one chapter and its generated files")
    if any(p not in new or new[p]["mode"] != "100644" or new[p]["type"] != "blob" for p in paths):
        raise Hold("Removed files, symlinks and executable files need maintainer review")
    if any(not (FRAGMENT.fullmatch(p) or re.fullmatch(r"chapters/[a-z0-9-]+\.html", p)
                or p in {"project.json", "index.html"}) for p in paths):
        raise Hold("Changes outside chapter prose and registration need maintainer review")
    blobs = {}
    for path in paths:
        if new[path].get("size", 0) > 131072:
            raise Hold("A proposed file is too large for automatic review")
        blob = github(f"/repos/{REPO}/git/blobs/{new[path]['sha']}")
        raw = base64.b64decode(blob["content"], validate=False)
        if len(raw) > 131072 or blob.get("encoding") != "base64":
            raise Hold("A proposed file is too large or has unsupported encoding")
        identity = sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
        if identity != new[path]["sha"] or len(raw) != blob["size"]:
            raise Hold("Invalid blob response")
        blobs[path] = raw
    return blobs


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise Hold("Duplicate JSON keys are not accepted")
        result[key] = value
    return result


def validate_changes(base_project, blobs):
    fragments = [p for p in blobs if FRAGMENT.fullmatch(p)]
    if len(fragments) != 1:
        raise Hold("Submit exactly one chapter fragment")
    fragment = fragments[0]
    chapter = fragment.removesuffix(".fragment.html") + ".html"
    if set(blobs) - {fragment, chapter, "project.json", "index.html"} or chapter not in blobs:
        raise Hold("Only the chapter's generated page, index and registration may accompany it")
    raw = blobs[fragment]
    if not 1 <= len(raw) <= 32768:
        raise Hold("Chapter fragments must be between 1 byte and 32 KiB")
    text = raw.decode("utf-8")
    if any(ord(c) < 32 and c not in "\n\r\t" for c in text):
        raise Hold("Control characters are not accepted in chapter prose")
    validate_fragment(text)
    proposed = (json.loads(blobs["project.json"], object_pairs_hook=unique_object)
                if "project.json" in blobs else deepcopy(base_project))
    targets = [e for e in proposed["statements"] if e["chapter"] == chapter]
    if len(targets) != 1:
        raise Hold("Register this chapter against exactly one existing source statement")
    target = targets[0]
    expected = deepcopy(base_project)
    entries = [e for e in expected["statements"] if e["id"] == target["id"]]
    if len(entries) != 1 or entries[0]["chapter"] not in {None, chapter}:
        raise Hold("Existing chapter assignments cannot be replaced automatically")
    entries[0].update(chapter=chapter, explanation="draft", review="not_reviewed")
    if proposed != expected:
        raise Hold("Registration may only mark this chapter draft/not_reviewed; preserve all review records")
    return target["id"], fragment, chapter


def candidate_build(blobs):
    # This copies trusted main only. PR bytes can replace just the validated data paths.
    with TemporaryDirectory() as directory:
        root = Path(directory) / "site"
        shutil.copytree(ROOT, root, ignore=shutil.ignore_patterns(".git", "__pycache__"))
        for path, data in blobs.items():
            (root / path).write_bytes(data)
        site.build(root)
        pages = [root / "index.html", *root.glob("source/*.html")]
        pages.extend(p for p in root.glob("chapters/*.html") if not p.name.endswith(".fragment.html"))
        for page in pages:
            path = page.relative_to(root).as_posix()
            expected = blobs.get(path)
            if expected is None and (ROOT / path).is_file():
                expected = (ROOT / path).read_bytes()
            if page.read_bytes() != expected:
                raise Hold("Generated pages differ from the trusted main build; regenerate before submitting")


def same_commits(pr, head, base):
    if pr["head"]["sha"] != head or pr["base"]["sha"] != base:
        raise Hold("The PR or main changed; update the branch and rerun review")


def prepare():
    number = pr_number()
    pr = pull(number)
    head, base = pr["head"]["sha"], pr["base"]["sha"]
    output(eligible="false", head=head, base=base)
    try:
        if git_sha() != base:
            raise Hold("Main changed after this workflow started; rerun review")
        comparison = github(f"/repos/{REPO}/compare/{base}...{head}")
        if comparison["merge_base_commit"]["sha"] != base:
            raise Hold("Update the PR branch to current main before automatic review")
        blobs = changed_blobs(base, head)
        manifest, project, sources = site.read_inputs()
        statement, fragment, chapter = validate_changes(project, blobs)
        candidate_build(blobs)
        source = sources[statement]
        raw = blobs[fragment]
        candidate = {
            "repository_id": REPO_ID, "pr": number, "head": head, "base": base,
            "statement": statement, "fragment": fragment,
            "source_sha256": sha256(source.encode()).hexdigest(),
            "chapter_sha256": sha256(raw).hexdigest(),
            "source_text": source,
            "old_chapter": (ROOT / fragment).read_text() if (ROOT / fragment).exists() else "",
            "new_chapter": raw.decode("utf-8"),
        }
        Path(os.environ["CANDIDATE_PATH"]).write_text(json.dumps(candidate))
        output(eligible="true")
        print("Eligible prose draft; trusted build and source checks passed.")
    except Hold as error:
        print("Automatic review held: " + str(error))
    except (ValueError, KeyError, TypeError, UnicodeError):
        # Fail closed without echoing attacker-controlled parser exceptions into workflow commands.
        print("Automatic review held: changes need an update or maintainer review. See CONTRIBUTING.md.")


def review():
    candidate = json.loads(Path(os.environ["CANDIDATE_PATH"]).read_text())
    result = source_review({k: candidate[k] for k in
                            ("statement", "source_text", "old_chapter", "new_chapter")})
    Path(os.environ["VERDICT_PATH"]).write_text(json.dumps(result))


def set_status(head, state, description):
    github(f"/repos/{REPO}/statuses/{head}", {
        "state": state, "context": CONTEXT, "description": description,
        "target_url": f"https://github.com/{REPO}/actions/runs/{int(os.environ['GITHUB_RUN_ID'])}",
    })


def report():
    output(approved="false")
    candidate = json.loads(Path(os.environ["CANDIDATE_PATH"]).read_text())
    head, base, number = candidate["head"], candidate["base"], candidate["pr"]
    same_commits(pull(number), head, base)
    verdict_path = Path(os.environ["VERDICT_PATH"])
    if not verdict_path.is_file():
        set_status(head, "failure", "Reviewer unavailable; automatic merging is held")
        return
    result = validate_result(json.loads(verdict_path.read_text()))
    receipt = {k: candidate[k] for k in ("repository_id", "pr", "head", "base", "statement",
                                        "source_sha256", "chapter_sha256")}
    receipt.update(workflow_run=f"https://github.com/{REPO}/actions/runs/{int(os.environ['GITHUB_RUN_ID'])}",
                   result=result)
    # Escape backticks inside JSON strings so proposed text cannot close the code fence.
    record = json.dumps(receipt, indent=2, ensure_ascii=True).replace("`", "\\u0060")
    github(f"/repos/{REPO}/pulls/{number}/reviews", {
        "commit_id": head, "event": "COMMENT",
        "body": "## Automated source review\n\nAI review of a prose **draft** against the pinned Lean source. "
                "This is not human expert review or proof verification.\n\n```json\n" + record + "\n```",
    })
    approved = result["verdict"] == "approve"
    set_status(head, "success" if approved else "failure",
               "AI source review accepted this draft" if approved else "Source reviewer requests changes or a human reading")
    output(approved="true" if approved else "false")


def protection_is_strict(rules):
    if not isinstance(rules, list) or any(not isinstance(r, dict) for r in rules):
        return False
    rules = [r for r in rules if r.get("ruleset_id") == RULESET_ID
             and r.get("ruleset_source_type") == "Repository" and r.get("ruleset_source") == REPO]
    if not {"deletion", "non_fast_forward"} <= {r.get("type") for r in rules}:
        return False
    return any(
        r.get("type") == "required_status_checks"
        and r.get("parameters", {}).get("strict_required_status_checks_policy") is True
        and r.get("parameters", {}).get("do_not_enforce_on_create") is False
        and {"context": "reading-site", "integration_id": 15368}
        in r.get("parameters", {}).get("required_status_checks", [])
        for r in rules
    )


def merge():
    number = pr_number()
    head, base = os.environ["REVIEWED_HEAD"], os.environ["REVIEWED_BASE"]
    if not all(SHA.fullmatch(s) for s in (head, base)) or git_sha() != base:
        raise Hold("Review policy commit changed")
    # Active rulesets are publicly readable; classic protection requires admin visibility.
    rules = github(f"/repos/{REPO}/rules/branches/main?per_page=100")
    if not protection_is_strict(rules):
        raise Hold("Strict main branch protection is required for automatic merging")
    for attempt in range(19):
        pr = pull(number)
        same_commits(pr, head, base)
        # Nonrequired checks can include this merge job; GitHub enforces required checks atomically.
        if pr.get("mergeable_state") in {"clean", "unstable", "has_hooks"}:
            break
        if pr.get("mergeable_state") in {"behind", "dirty"}:
            raise Hold("Update the branch or resolve failed checks before merging")
        if attempt == 18:
            raise Hold("Required checks are still pending; rerun the workflow after they pass")
        time.sleep(10)
    result = github(f"/repos/{REPO}/pulls/{number}/merge", {
        "sha": head, "merge_method": "squash", "commit_title": f"Accept source-reviewed prose draft (#{number})",
    }, method="PUT")
    if not result.get("merged"):
        raise Hold("GitHub did not merge the reviewed commit")
    print("Merged the exact reviewed commit with strict branch checks.")
    # GITHUB_TOKEN merges do not start ordinary push-triggered publishing workflows.
    github(f"/repos/{REPO}/pages/builds", {}, method="POST")
    print("Requested publication of the updated reading site.")


if __name__ == "__main__":
    commands = {"prepare": prepare, "review": review, "report": report, "merge": merge}
    try:
        commands[sys.argv[1]]()
    except (Hold, APIError, ReviewError) as error:
        print("Automatic review or merging held: " + str(error), file=sys.stderr)
        sys.exit(1)
