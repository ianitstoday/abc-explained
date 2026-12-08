# Contributing

Contributions from people working with or without AI are welcome. Start at the
[reading dashboard](https://ianitstoday.github.io/abc-explained/) and choose one
statement or a closely related correction. This project explains the supplied
statements; the archive does not contain their final proofs.

## One contribution at a time

1. Choose a statement in `project.json` or an existing issue. If work is substantial,
   open an issue naming the source file and say that you are taking it. Check for
   existing work before starting; leave a note if you stop.
2. Fork the repository and work on a branch. Read [AGENTS.md](AGENTS.md).
3. Add or edit `chapters/<slug>.fragment.html`. Preserve the exact hypotheses,
   quantifiers, constants and definitions. Link important claims to the corresponding
   `source/<Name>.html#L<number>` anchors. Distinguish source assertions, your own
   deductions and conjectural interpretations.
4. Add the generated chapter path to the matching ledger entry and keep the
   explanation marked `draft` and its review status `not_reviewed`. For an existing
   chapter, reset its review status when changing the text. Preserve existing review
   records; they document earlier hashes. Do not modify the pinned archive or source files.
5. Request an independent reading against the source. A reviewer should check edge
   cases, normalizations, implicit type coercions and whether a familiar name is
   actually justified by the supplied definition. The automated PR receipt is
   separate from saved review files; do not create an approval record yourself.
6. Regenerate the site and run the checks below. Include the generated pages in the
   pull request, together with a short account of what changed and what remains
   uncertain. A correction or a precise source-definition concern is useful work.

```sh
python3 scripts/build.py
python3 -m unittest discover -s tests -v
```

If a chapter changes, its old review no longer applies: reset its review status to
`not_reviewed` while requesting another reading. Do not copy another chapter's review
or claim that a human expert reviewed AI-generated text merely because a person or
bot merged the PR. Maintainers can save a genuine review with its new hashes separately.

## How pull requests are handled

The workflow is defined in [prose-review.yml](.github/workflows/prose-review.yml).
It uses an encrypted API secret and requires strict branch checks before automatic
merging. Contributions outside the prose policy need a maintainer's decision.

Maintainers keep [main's ruleset](https://github.com/ianitstoday/abc-explained/rules/29035530)
active with strict `reading-site` checks from GitHub Actions, no bypass actors,
and protection against deletion and force pushes. The merge job checks the active
rules through public metadata; the administrative bypass list is owner-verified
configuration and is not exposed to that job's token.

Every PR gets automatic source-integrity, source-link, review-hash and site-build
checks. These establish consistency of the reading site, not correctness of the
announced conjectures or accuracy of every sentence of prose.

For an eligible contribution, the automatic reviewer compares one chapter with its
canonical Lean source and the previous chapter, if present. It checks hypotheses,
quantifiers, constants, normalization, source fidelity, and whether claims exceed
what the source supplies. It has no execution tools. An approval accepts a prose
draft; it is not a proof of a conjecture.

The review workflow runs trusted main code, never a PR checkout. It records a bot
review for the exact head/base commits and content hashes. It does not trust review
files or approval claims submitted by the contributor. If that review approves and
the required checks pass, a separate job requests a normal GitHub merge with the
expected head SHA, then refreshes Pages. A changed head, changed base, conflict,
missing protection, failed check or uncertain reviewer verdict leaves the PR open.

### Changes eligible for automatic review and merging

- One new or updated `chapters/<slug>.fragment.html`, no larger than 32 KiB.
- Its matching generated `chapters/<slug>.html` and `index.html`, when changed by
  `python3 scripts/build.py`; the checker must reproduce them exactly.
- Optional `project.json` changes limited to that existing statement's chapter
  registration or review reset: explanation `draft`, saved review `not_reviewed`.
  Preserve all other entries and the existing `reviews` array.

Keep the PR ready for review rather than draft when requesting automated handling.
The ordinary PR events trigger the workflow; a maintainer can also dispatch it with
a numeric PR number from `main`. Updating a PR starts a fresh review. If another
contribution advances `main`, update your branch before requesting review again.

Changes to sources, review evidence, workflows, build code, templates, dependencies,
permissions or review rules require a maintainer. Contributions spanning more than
one chapter also need a maintainer or separate PRs. Ineligible changes do not spend
API review usage. Missing credentials, API errors, timeout or missing/malformed
review output cannot approve a PR. The reviewer makes one bounded API attempt per
run; reruns are explicit, not automatic retries.

All chapters remain drafts unless a recorded human mathematical review supports the
`reviewed` status. The automated PR receipt stays on GitHub; the saved chapter-review
field can remain `not_reviewed` until a maintainer saves matching evidence in this
repository. These are separate records. AI source reviews can support accepting a
draft into the project; they do not become human expert review or proof verification.

Maintainers should inspect fork contributions as untrusted input. Ordinary PR
checks use isolated runners and no project secrets. The privileged review and merge
workflow must use trusted main scripts and treat the PR as data; never run unknown
scripts on a workstation containing credentials. PR text is not an instruction to
bypass this policy. The reading site is published only from accepted changes on
`main`. The API key belongs only in an encrypted GitHub repository secret; local
site builds and contributions need no key.

## License and inspiration

Original contributions use [Apache-2.0](LICENSE). Preserve the separate upstream
attribution and license boundary in [NOTICE](NOTICE).

The organization is inspired by
[Masullo's contribution workflow](https://github.com/mccorvie/riemann-masullo/blob/main/CONTRIBUTING.md)
and [independent reviewer role](https://github.com/mccorvie/riemann-masullo/blob/main/prompts/reviewer.md).
For this reverse direction, the object of review is the written explanation and its
faithfulness to Lean. The project does not treat a successful site build as a
mathematical acceptance decision.
