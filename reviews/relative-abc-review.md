# Relative abc chapter: independent source review

Verdict: **GO as a source-faithful prose draft.** No correction required in this reviewed version. This verdict does not establish the truth of the source's unproved inequalities.

- Reviewer: Codex AI agent `/root/abc_pilot_chapter`, reviewing another agent's chapter.
- Reviewed at: 2026-12-08T16:09:19.848488+00:00.
- Source: `sources/statements/AbcInequalityRelative.lean`.
- Source SHA-256: `1f5db0c4b60c98dcf3234e2df9cbca36893712fb734c7824cb16da05e023b185`.
- Fragment: `chapters/relative-abc.fragment.html`.
- Fragment SHA-256: `5be7b5cd4fc6e2ee0259031166a8ed5b53b61bbc9e77770b734e30a8184265e2`.

## Checked against the source

1. **Absolute normalizations (lines 14–18, 27–28):** the height and logarithmic radical divide by `[F : Q]`; the base-field discriminant term divides by `[k : Q]`. The prose correctly distinguishes finite-prime support from multiplicity, and uses the absolute ideal norm as the residue-field cardinality.
2. **Relative field quantifiers (lines 25–28):** for a fixed relative-degree parameter `r`, both `k` and `F` vary over number fields with a specified `k`-algebra structure on `F`, subject to `finrank k F = r`; the element then varies with `x != 0, 1`. The prose does not replace this with a single fixed field or confuse the relative degree with the radical notation.
3. **Relative constants (lines 35–36):** with `M = ((r + 3)!)^160 * (n + 2)^2`, the source uses `C = 2^(2^M)` and `E = 2^M`. The chapter gives these exact constants and keeps the remaining dependence on the base field visible.
4. **All-field quantifiers (lines 43–48):** `AllFieldsAt` uses one `A, B, C, E` across all eligible fields and elements. The two families quantify over every natural `t`; their constants do not vary with the selected field. The explicit `(1 + log [F : Q])^E` term is preserved.
5. **Right-associated powers (lines 54–57):** slope two uses `C = 2^((4096 * (t + 1))^864)` and fixed `E = 2^60`. It is not `(2^(4096 * (t + 1)))^864`. Slope one uses `B = E = 2^(2^13 * (t + 2))` and `C = 2^(2^(2^16 * (t + 2)))`. The chapter's table and definitions of `u, v` agree.
6. **Coefficient tradeoff:** slope-two radical and discriminant coefficients are both `2 + 1/(t + 1)`. Slope one has radical coefficient `1 + 1/(t + 1)` and the separate explicit discriminant coefficient above. The chapter asserts no unproved equivalence or implication between the families.
7. **Conjunction and proof status (lines 61–70):** `Statement` asserts the relative family together with both all-degree families. Its terminal theorem is `:= sorry`. The chapter preserves this boundary and makes no compilation, complete-proof or human-review claim.

## Mechanical checks

- Source SHA-256 matches the pinned source manifest.
- All nine source references target the correct file and valid line numbers.
- Fragment heading IDs are unique.
- No document wrapper, scripts or styles appear in the chapter fragment.

No Lean compilation, independent kernel replay or human expert review was performed. This review checks the prose against the supplied declarations; it does not reconstruct their missing proofs.
