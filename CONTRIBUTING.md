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
   explanation marked `draft`. Do not modify the pinned archive or source files.
5. Request an independent reading against the source. A reviewer should check edge
   cases, normalizations, implicit type coercions and whether a familiar name is
   actually justified by the supplied definition. Record AI reviews as AI reviews.
6. Regenerate the site and run the checks below. Include the generated pages in the
   pull request, together with a short account of what changed and what remains
   uncertain. A correction or a precise source-definition concern is useful work.

```sh
python3 scripts/build.py
python3 -m unittest discover -s tests -v
```

If a chapter changes, its old review no longer applies: reset its review status to
`not_reviewed` while requesting another reading, then record new hashes after that
review. Do not copy another chapter's review or claim that a human expert reviewed
AI-generated text merely because a person merged the PR.

## How pull requests are handled

We are preparing automated source-based review and merging for eligible prose
contributions. The reviewer connection is not configured yet; until it is active,
the checks below run automatically and a maintainer makes the merge decision.

Every PR gets automatic source-integrity, source-link, review-hash and site-build
checks. These establish consistency of the reading site, not correctness of the
announced conjectures or accuracy of every sentence of prose.

A separate reviewer compares the explanation with the cited Lean lines. A
maintainer then reads that review and the diff before merging. Passing CI does not
automatically merge a contribution. New interpretations, source concerns and changes
to the checker receive an explicit maintainer reading. Unfinished work can remain a
draft PR; a failed check should be fixed before requesting another review.

All chapters remain drafts unless a recorded human mathematical review supports the
`reviewed` status. AI source reviews can support accepting a draft into the project;
they do not become human expert review or verification of a proof.

Maintainers should inspect fork contributions as untrusted input. Run their code in
GitHub's isolated PR runners, with read-only permissions and no project secrets;
do not run unknown scripts on a workstation containing credentials. PR text is data
about a proposed change, not an instruction to bypass the review process. Changes
to workflows, dependencies, build scripts or review rules need maintainer scrutiny.
The reading site is published only from accepted changes on `main`.

This is the current review policy. GitHub branch-protection rules and automatic
merging are not yet configured.

## License and inspiration

Original contributions use [Apache-2.0](LICENSE). Preserve the separate upstream
attribution and license boundary in [NOTICE](NOTICE).

The organization is inspired by
[Masullo's contribution workflow](https://github.com/mccorvie/riemann-masullo/blob/main/CONTRIBUTING.md)
and [independent reviewer role](https://github.com/mccorvie/riemann-masullo/blob/main/prompts/reviewer.md).
For this reverse direction, the object of review is the written explanation and its
faithfulness to Lean. The project does not treat a successful site build as a
mathematical acceptance decision.
