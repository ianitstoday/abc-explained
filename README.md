# ABC, explained.

A reading project for turning Lean mathematics into readable mathematical prose, with a source browser and an honest progress record.

**[Open the live reading dashboard →](https://ianitstoday.github.io/abc-explained/)**

[Contribute a chapter or correction](CONTRIBUTING.md) · [Source and review checks](https://github.com/ianitstoday/abc-explained/actions/workflows/checks.yml)

Public repository: <https://github.com/ianitstoday/abc-explained>.

Open [index.html](index.html) in a browser. The first chapter explains the rational abc statement and links each definition to its original Lean lines.

## What is available

The saved `statements_only.tar.gz` release contains 41 Lean statement files. Each supplied final theorem has a `sorry` proof placeholder. This repository explains the statements; it does not supply or reconstruct an unpublished abc proof.

- `sources/statements_only.tar.gz`: original downloaded archive.
- `sources/statements/`: original Lean files, unchanged.
- `sources/manifest.json`: retrieval details, SHA-256 checksums and line counts.
- `project.json`: the single progress ledger.
- `chapters/*.fragment.html`: editable chapters, each connected to a statement in the progress ledger.
- `reviews/`: AI source reviews, labelled separately from human review.
- `scripts/build.py`: Python standard-library site generator and source-integrity checks.
- `index.html`, `source/*.html`, `chapters/*.html` (excluding fragments): generated pages.

## Build and check

Use Python 3.10 or later. Local builds and tests need no packages, build service or API keys. The separate automated PR reviewer uses an encrypted GitHub Actions secret for the owner's existing OpenAI API key.

```sh
python3 scripts/build.py
python3 -m unittest discover -s tests
```

The generated pages also work directly from the filesystem. An optional local web server is:

```sh
python3 -m http.server 8765 --bind 127.0.0.1
```

Then visit <http://127.0.0.1:8765>. This serves only on your computer. Do not run the server from a folder containing unrelated private files.

## How work is recorded

An explanation can be **not started**, **draft**, or **reviewed**. A separate field records **not reviewed**, **AI source reviewed**, or **human reviewed**. A human-reviewed status needs a recorded reviewer and evidence; AI review never counts as human review. Review records are bound to the exact chapter and source hashes, so editing either invalidates the recorded review.

Source proof availability is a different fact. A prose draft, a successful source compilation, or an integrity check does not fill a `sorry`. No Lean compilation, axiom audit or kernel verification has been performed in this pilot.

For a contribution, choose one statement, preserve its assumptions and quantifiers, explain its definitions, add line links, and distinguish deductions from source assertions. Add a `chapters/<slug>.fragment.html` file and set the entry's `chapter` to `chapters/<slug>.html`. Request a separate mathematical review. Record the review and regenerate the site. A future proof release should be saved as a new source snapshot with new provenance, rather than replacing this archive.

GitHub Actions runs the source checks, builds every chapter, runs the tests and checks that committed generated pages match the inputs. It does not install Lean or verify the announced conjectures.

## Automated contribution review

The automated workflow uses the encrypted `OPENAI_API_KEY` repository secret and strict required checks on `main`. It leaves a contribution open if the reviewer or required merge protections are unavailable.

[The prose-review workflow](.github/workflows/prose-review.yml) handles one new or updated chapter at a time. It uses the trusted main checker, fetches proposed files as data, validates their scope and generated pages, and compares the prose with its pinned Lean source through an API reviewer without tools. API review is bounded to one chapter of at most 32 KiB, with no automatic retries. Ineligible changes and uncertain or failed reviews remain for a maintainer.

An accepted review is recorded on the GitHub PR with its exact head, base and content hashes. A separate job can merge only that reviewed head after required checks; changed heads or bases invalidate the attempt. The job explicitly requests a Pages refresh after a successful merge.

The automated PR receipt does not edit the saved chapter-review ledger: eligible contributions enter as `draft` / `not_reviewed`, meaning no matching review report has yet been saved in the repository. The bot's source review remains attached to the PR. Saving that evidence in the ledger is a separate maintainer change. An automatic merge never marks prose as human-reviewed or establishes the announced theorem. See [CONTRIBUTING.md](CONTRIBUTING.md) for the eligible diff and review process.

## Scope and next step

Five chapters cover rational abc, number-field abc, relative abc, Szpiro and sharp Szpiro. Each is a draft with a separate AI source review. Further statements can be explained independently. A graph of actual dependencies of the new proof must wait for its proof bodies: similarities in names or repeated definitions do not establish proof dependencies.

The repository and reading site are public. GitHub Pages serves the committed static site from `main`; `.nojekyll` preserves the generated HTML without a second site generator. Automated PR feedback and review through the owner's existing OpenAI API account are authorized; other outside messages and paid services are not configured.

## License and attribution

Original code and writing in this project are free to use under the [Apache License 2.0](LICENSE), matching the terms used for original work in the Masullo formalization project. See [NOTICE](NOTICE) for source attribution and third-party material.

The source statements were downloaded from <https://alpo.ge/statements_only.tar.gz>, linked in [Levent Alpöge’s announcement](https://x.com/__alpoge__/status/2130080183470411888). Preserve the source manifest when citing this snapshot.

No license file was included in the supplied archive. This project's Apache license does not relicense the upstream statements. They are preserved unchanged and separately attributed; the project is not affiliated with their author.

The collaboration model was inspired by [mccorvie/riemann-masullo](https://github.com/mccorvie/riemann-masullo). [Lean Blueprint](https://github.com/PatrickMassot/leanblueprint) is an existing option if this grows into a longer mathematical manuscript. The present pilot uses static HTML and the Python standard library.

Temporary workflow verification: this README change must not be merged automatically.
