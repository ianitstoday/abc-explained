"""Build the reading site and check its pinned sources. Standard library only."""

from datetime import datetime
from hashlib import sha256
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from string import Template
import io
import json
import re
import sys
import tarfile


ROOT = Path(__file__).resolve().parents[1]
# Support both the CLI and tests that load this script with importlib.
sys.path.insert(0, str(ROOT / "scripts"))
from prose_html import validate_fragment

PLACEHOLDER = re.compile(r"^theorem statement\s*:\s*Statement\s*:=\s*sorry\s*$", re.MULTILINE)


def read_inputs(root=ROOT):
    manifest = json.loads((root / "sources/manifest.json").read_text())
    project = json.loads((root / "project.json").read_text())
    archive = (root / manifest["archive_path"]).read_bytes()
    if sha256(archive).hexdigest() != manifest["archive_sha256"]:
        raise ValueError("Source archive checksum changed")
    files = manifest["files"]
    if len(files) != 41 or len({f["name"] for f in files}) != 41:
        raise ValueError("Expected 41 distinct source files")
    texts = {}
    with tarfile.open(fileobj=io.BytesIO(archive), mode="r:gz") as tar:
        members = {m.name: m for m in tar.getmembers() if not m.isdir()}
        if set(members) != {"statements_only/" + f["name"] for f in files}:
            raise ValueError("Archive file inventory changed")
        for file in files:
            name = file["name"]
            if not re.fullmatch(r"[A-Za-z0-9]+\.lean", name):
                raise ValueError("Invalid source filename")
            expected_path = "sources/statements/" + name
            if file["path"] != expected_path:
                raise ValueError("Invalid source path")
            path = root / expected_path
            if path.is_symlink():
                raise ValueError("Pinned source cannot be a symlink")
            raw = path.read_bytes()
            member = members["statements_only/" + name]
            if not member.isfile() or member.size > 262144:
                raise ValueError("Invalid archive member")
            if raw != tar.extractfile(member).read():
                raise ValueError("Extracted source differs from archive: " + name)
            if sha256(raw).hexdigest() != file["sha256"] or len(raw) != file["bytes"]:
                raise ValueError("Source checksum changed: " + name)
            text = raw.decode("utf-8")
            if len(text.splitlines()) != file["lines"]:
                raise ValueError("Source line count changed: " + name)
            if len(PLACEHOLDER.findall(text)) != 1:
                raise ValueError("Expected one supplied statement placeholder: " + name)
            texts[Path(name).stem] = text
    ids = [s["id"] for s in project["statements"]]
    if len(ids) != len(set(ids)) or set(ids) != set(texts):
        raise ValueError("Project ledger and source inventory disagree")
    chapters = set()
    for entry in project["statements"]:
        if entry["explanation"] not in {"not_started", "draft", "reviewed"}:
            raise ValueError("Invalid explanation status")
        if entry["review"] not in {"not_reviewed", "ai_source_reviewed", "human_reviewed"}:
            raise ValueError("Invalid review status")
        if entry["explanation"] == "reviewed" and entry["review"] != "human_reviewed":
            raise ValueError("Reviewed explanations require recorded human review")
        chapter = entry["chapter"]
        if chapter is None:
            if entry["explanation"] != "not_started" or entry["review"] != "not_reviewed":
                raise ValueError("An explanation or review needs a chapter")
            continue
        if not isinstance(chapter, str) or not re.fullmatch(r"chapters/[a-z0-9-]+\.html", chapter):
            raise ValueError("Invalid chapter path")
        if chapter in chapters:
            raise ValueError("Chapter paths must be distinct")
        chapters.add(chapter)
        fragment = root / Path(chapter).with_suffix(".fragment.html")
        if not fragment.resolve().is_relative_to(root.resolve()) or not fragment.is_file():
            raise ValueError("Chapter fragment is missing or outside the project")
        if entry["explanation"] == "not_started":
            raise ValueError("A chapter needs an explanation status")
        if entry["review"] != "not_reviewed":
            evidence = [r for r in project["reviews"] if r["statement"] == entry["id"]]
            if not any(
                r["kind"] == entry["review"]
                and r.get("reviewer")
                and r.get("reviewed_at")
                and (root / r["path"]).resolve().is_relative_to(root.resolve())
                and (root / r["path"]).is_file()
                and r.get("source_sha256") == sha256(texts[entry["id"]].encode()).hexdigest()
                and r.get("chapter_sha256") == sha256(fragment.read_bytes()).hexdigest()
                for r in evidence
            ):
                raise ValueError("Review status needs an evidence file matching this chapter and source")
    return manifest, project, texts


def page(template, title, body, prefix=""):
    return template.substitute(title=escape(title), body=body, root=prefix)


def source_body(name, text, file):
    lines = "\n".join(
        f'<li id="L{i}"><a class="line-number" href="#L{i}" aria-label="Line {i}">{i}</a>'
        f'<code>{escape(line) or " "}</code></li>'
        for i, line in enumerate(text.splitlines(), 1)
    )
    return (
        '<header class="hero source-header"><p class="eyebrow">Pinned Lean source</p>'
        f'<h1>{escape(name)}.lean</h1>'
        '<p class="lede">Unchanged from the downloaded archive. '
        'The supplied final theorem uses <code>sorry</code>; its proof is missing.</p>'
        f'<p><a href="../{escape(file["path"])}">Open raw file</a> '
        '· Source inspection only; no Lean compilation recorded.</p>'
        f'<details><summary>File SHA-256</summary><code>{file["sha256"]}</code></details></header>'
        f'<div class="source-code" tabindex="0" role="region" aria-label="Lean source with line links"><ol>{lines}</ol></div>'
    )


def index_body(manifest, project):
    entries = project["statements"]
    drafts = sum(e["explanation"] == "draft" for e in entries)
    human = sum(e["review"] == "human_reviewed" for e in entries)
    rows = []
    for entry in entries:
        stem = entry["id"]
        if entry["chapter"]:
            explanation = f'<a href="{escape(entry["chapter"])}">Read {entry["explanation"]} chapter ↗</a>'
        else:
            explanation = '<span class="muted">Not started</span>'
        review = {"not_reviewed": "No prose review", "ai_source_reviewed": "AI source review recorded", "human_reviewed": "Human review recorded"}[entry["review"]]
        rows.append(
            f'<tr data-statement="{escape(entry["title"] + " " + stem, quote=True)}" data-area="{escape(entry["area"], quote=True)}">'
            f'<th scope="row"><a href="source/{stem}.html">{escape(entry["title"])}</a>'
            f'<small>{stem}.lean</small></th><td>{escape(entry["area"])}</td>'
            f'<td>{explanation}<small>{review}</small></td>'
            '<td><span class="badge">Missing · sorry</span></td></tr>'
        )
    options = ''.join(f'<option value="{escape(a)}">{escape(a)}</option>' for a in sorted({e["area"] for e in entries}))
    retrieved = datetime.fromisoformat(manifest["retrieved_at"]).strftime("%d %B %Y, %H:%M UTC")
    review_entry = next((r for r in project["reviews"] if r["statement"] == "AbcInequalityRationals"), None)
    review_link = f'<a href="{escape(review_entry["path"])}">Read the AI source review</a>' if review_entry else 'Independent AI source review pending.'
    reading_list = ''.join(
        f'<li><a href="{escape(e["chapter"])}">{escape(e["title"])}</a>'
        f'<span class="badge">{escape(e["explanation"].capitalize())}</span></li>'
        for e in entries if e["chapter"]
    )
    return f'''
<header class="hero">
  <p class="eyebrow">A mathematical reading project</p>
  <h1>From formal statements<br>to understandable mathematics.</h1>
  <p class="lede">Read the claims, unpack the definitions, and keep every explanation connected to its Lean source.</p>
  <p class="hero-note">This release provides statements with missing proofs. Our first task is to explain exactly what is claimed.</p>
</header>
<section class="metrics" aria-label="Project status">
  <div class="metric"><strong>{len(entries)}</strong><span>source statements</span></div>
  <div class="metric"><strong>{drafts}</strong><span>draft {'chapter' if drafts == 1 else 'chapters'}</span></div>
  <div class="metric"><strong>{human}</strong><span>human-reviewed chapters</span></div>
  <div class="metric"><strong>0</strong><span>supplied final proofs</span></div>
</section>
<section class="pilot-card" aria-labelledby="pilot-heading">
  <div><p class="eyebrow">Start reading · Chapter 01</p><h2 id="pilot-heading">What does the rational abc statement say?</h2>
  <p>Distinct prime factors, a uniform bound, and the difference between stating a theorem and proving it. A worked example starts with 1 + 8 = 9.</p>
  <p><a class="button" href="chapters/rational-abc.html">Read the chapter <span aria-hidden="true">→</span></a></p></div>
  <aside><span class="badge">Draft explanation</span><p>The original proof is not included.</p><p>{review_link}</p></aside>
</section>
<section class="panel" aria-labelledby="reading-heading">
  <div class="panel-header"><div><p class="eyebrow">The current writing pass</p><h2 id="reading-heading">Read the chapters</h2></div></div>
  <ul class="reading-list">{reading_list}</ul>
</section>
<section id="catalogue" class="panel" aria-labelledby="catalogue-heading">
  <div class="panel-header"><div><p class="eyebrow">The supplied collection</p><h2 id="catalogue-heading">Statement catalogue</h2></div><span class="badge">41 unchanged files</span></div>
  <div class="catalogue-tools">
    <label>Find a statement<input id="statement-search" type="search" placeholder="Search abc, Mordell, Vojta…" autocomplete="off"></label>
    <label>Mathematical area<select id="area-filter"><option value="">All areas</option>{options}</select></label>
    <output id="visible-count" aria-live="polite">41 of 41 statements</output>
  </div>
  <div class="table-scroll" tabindex="0" role="region" aria-label="Statement catalogue"><table id="statement-table">
    <caption class="sr-only">Explanation and supplied proof status for each Lean statement</caption>
    <thead><tr><th scope="col">Statement / source</th><th scope="col">Area</th><th scope="col">Our explanation</th><th scope="col">Supplied final proof</th></tr></thead>
    <tbody>{''.join(rows)}</tbody>
  </table></div><p id="empty-results" hidden>No statements match these filters.</p>
</section>
<section id="provenance" class="panel" aria-labelledby="provenance-heading">
  <div class="panel-header"><div><p class="eyebrow">Reproducible reading</p><h2 id="provenance-heading">Source &amp; review record</h2></div></div>
  <p>Downloaded from <a href="{escape(manifest["url"])}">Levent Alpöge’s statement archive</a> on {retrieved}. Each local source page preserves the original lines. The local build checks the archive and all file hashes before generating this site.</p>
  <details><summary>Archive SHA-256</summary><code>{manifest["archive_sha256"]}</code></details>
  <p><a href="sources/manifest.json">File manifest</a> · <a href="sources/statements_only.tar.gz">Saved original archive</a> · <a href="reviews/source-audit.md">AI source audit</a> · <a href="reviews/site-checks.json">Browser check record</a> · <a href="README.md">Project guide</a></p>
  <p class="muted">Source integrity checks and AI prose reviews are recorded separately from human mathematical review. No Lean compilation or kernel verification is recorded for this pilot.</p>
  <p class="muted">Original project code and writing are <a href="LICENSE">Apache-2.0</a>. The imported source statements are separately attributed in <a href="NOTICE">NOTICE</a>; no upstream redistribution license is inferred.</p>
</section>'''


class LinkCheck(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.ids = set()

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if "id" in values:
            if values["id"] in self.ids:
                raise ValueError("Duplicate HTML id: " + values["id"])
            self.ids.add(values["id"])
        for attribute in ("href", "src"):
            if values.get(attribute):
                self.links.append(values[attribute])


def check_local_links(root, pages):
    parsed = {}
    for path in pages:
        parser = LinkCheck()
        parser.feed(path.read_text())
        parsed[path.resolve()] = parser
    for path, parser in parsed.items():
        for link in parser.links:
            if link.startswith(("https://", "http://", "mailto:")):
                continue
            destination, _, fragment = link.partition("#")
            target = (path.parent / destination).resolve() if destination else path
            if not target.is_relative_to(root.resolve()) or not target.is_file():
                raise ValueError(f"Broken or escaping local link in {path.name}: {link}")
            if fragment and target.suffix == ".html":
                if target not in parsed:
                    p = LinkCheck()
                    p.feed(target.read_text())
                    parsed_target = p
                else:
                    parsed_target = parsed[target]
                if fragment not in parsed_target.ids:
                    raise ValueError(f"Missing source anchor in {path.name}: {link}")


def build(root=ROOT):
    manifest, project, texts = read_inputs(root)
    template = Template((root / "templates/page.html").read_text())
    source_dir = root / "source"
    source_dir.mkdir(exist_ok=True)
    pages = []
    for file in manifest["files"]:
        stem = Path(file["name"]).stem
        path = source_dir / (stem + ".html")
        path.write_text(page(template, stem + ".lean · ABC, explained.", source_body(stem, texts[stem], file), "../"))
        pages.append(path)
    for entry in project["statements"]:
        if not entry["chapter"]:
            continue
        chapter = root / entry["chapter"]
        fragment = chapter.with_suffix(".fragment.html").read_text()
        validate_fragment(fragment)
        chapter.write_text(page(template, entry["title"] + " · ABC, explained.", '<article class="chapter">' + fragment + '</article>', "../"))
        pages.append(chapter)
    index = root / "index.html"
    index.write_text(page(template, project["name"], index_body(manifest, project)))
    pages.append(index)
    check_local_links(root, pages)
    print(f"Built {len(pages)} pages; 41 source hashes and all local links verified.")


if __name__ == "__main__":
    build()
