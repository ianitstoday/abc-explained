# Sharp Szpiro chapter: independent source review

Verdict: **GO as a source-faithful prose draft.** The mathematical formulas and reviewed interpretations match the source. The initial local-weight branch wording has been corrected.

- Reviewer: Codex AI agent `/root/abc_pilot_chapter`, reviewing another author's chapter.
- Reviewed at: 2026-12-08T16:33:06.436031+00:00.
- Source: `sources/statements/SzpiroConjectureSharp.lean`.
- Source SHA-256: `b70a5b2689a0cc40611d3385f46158032b4e5c8c126905b7c6dcf4f3c2863bd9`.
- Fragment: `chapters/sharp-szpiro.fragment.html`.
- Fragment SHA-256: `f4e5e28f330c896daafa56a0533889106edc490589d735bed68e44540b66e836`.

## Finding corrected

The initial draft's second local-weight branch omitted the priority of the preceding zero case. Source lines 60–63 enter the second test only after ruling out `minDiscOrd = 0`. The corrected fragment now preserves that priority explicitly:

> otherwise 1 if a model attaining that discriminant condition also has c4 failing divisibility at order 1;

Removing this exact insertion reproduces the initially reviewed fragment byte for byte (SHA-256 `87c47a46f674fed3061895f283b7bf886bf48c899895ed67e543d51df8daa646`). No source change or further prose correction is required. The existing `integerConstant(n + 5)` reference is accurate and links to its source definition.

## Other checks passed

1. **Three number-field bounds:** source lines 112–128 give the common right side with coefficient `6 + 1/(m + 1)` and left sides `logMinDisc`, normalized logarithmic height of `jInv`, and `naiveCurveHeight`. The chapter retains the exact embedding sum in the latter and the degree normalization of the height.
2. **Common field constant:** source lines 236–239 give `C(d,m) = 7 * 2^(2^M) + 72`, where `M = ((d + 3)!)^160 * (36m + 42)^2`. The displayed nested powers, `+42`, outer factor 7 and final 72 are correct. Constants are fixed independently of the selected field and curve.
3. **Rational parameters:** source lines 31 and 243–245 give epsilon `1/(n + 6)` and `K = tower(3, 12n + 150)`. The chapter's `integerConstant(n + 5)` is the same value. The `sizeRoot` expression retains its leading factor 6 and denominator `2(1 - 5epsilon)`; that denominator is positive for every natural n.
4. **Invariant maximum:** source line 246 uses `max(max(|c4|^3, c6^2), 1728|Delta|)` with right side `B^12`. The chapter's three-entry maximum agrees.
5. **Area and height conventions:** source lines 89–95 define `curveArea = 2 * integral_C ||twoCubic||^(-1)` and `faltingsHeightInt = -(1/2) * log(curveArea)` after mapping the integer model to C. The prose gives these exact formulas without claiming agreement with another Faltings-height normalization or asserting a proof of analytic properties.
6. **Local index:** source lines 221–232 use `AddSubgroup.closure`, meaning the algebraically generated subgroup, and its group index. The prose does not confuse this with topological closure and does not assert agreement with classical Tamagawa numbers.
7. **Every positive k:** source line 247 universally quantifies natural k with `1 <= k` and uses `(2k)^(2^k) * B^(12/k)` with real quotient `12/k`. The chapter preserves the quantifier, exponent nesting and real quotient.
8. **Interpretation and proof boundary:** the custom conductor tests are not asserted to be identified with the full classical conductor. Namespace names are not treated as proof dependencies. The source theorem ends in `sorry`, and the chapter makes no Lean-compilation or human-review claim.

## Mechanical checks

- The source SHA-256 matches the pinned manifest.
- All 16 source links point to the intended file and valid line numbers.
- Heading IDs are unique; the fragment contains no document wrapper, scripts or styles.
- The corrected fragment differs from the initially reviewed version only by the required branch-priority word.

This is an AI source-fidelity review. No Lean compilation, independent kernel replay or human expert review was performed. It does not establish the truth of the asserted bounds.
