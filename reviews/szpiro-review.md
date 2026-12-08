# Szpiro chapter review

Outcome: **GO — independent AI source review passed. No required corrections remain.**

Reviewed at 2026-12-08T16:33:26.105286+00:00. Reviewer: AI agent separate
from the chapter author. This is source-to-prose review only.

## Reviewed versions

- [`chapters/szpiro.fragment.html`](../chapters/szpiro.fragment.html)
- Chapter SHA-256: `4cd03a345723558fd170dfb201275de40bdea2cc351190f9d1e9553be4e798ff`
- [`SzpiroConjecture.lean`](../sources/statements/SzpiroConjecture.lean)
- Source SHA-256: `5b263260bd27c4c5df723b5ad31f7bdfaf741e150e8454b59d168a8b76e0c77d`

The source hash matches the frozen manifest. All 21 source links name
valid line numbers within the preserved 195-line source.

## Findings

### Corrected: value-group notation

The first review identified plain `exp` as ambiguous. The revised chapter
retains `v.valuation F x <= WithZero.exp (-n)` and explicitly explains that
`WithZero.exp` is value-group notation, not the real exponential function.
The clarification matches source lines 39–40. An inverse replacement check
confirmed this paragraph correction is the only change from the prior
reviewed chapter. No required findings remain.

## Checked claims

- The normalized field inequality has coefficient `6+1/(m+1)` on the
  entire sum of the supplied tame-conductor quantity and normalized field
  discriminant.
- The substituted constant is exactly
  `7*tower(100*(d+1), d+36*m+40)+72`, with the first tower argument
  denoting height.
- `ConstantComputable` is described as a separately asserted computability
  property, without a proof or a practical efficiency guarantee.
- The rational substitution is `epsilon=1/(n+6)` and
  `K=tower(3,12*n+150)`. The source quantifies over every natural `n`,
  so epsilon is at most `1/6` and the exponent denominator
  `2*(1-5*epsilon)` is positive. The displayed sizeRoot formula is correct.
- The final maximum bounds `|c4|^3`, `c6^2` and `1728*|Delta|`, viewed
  in the reals. The draft correctly avoids calling this a direct bound
  on the five Weierstrass coefficients.
- The ordered `condExp` branches 0, 1 and 2 are faithfully preserved.
  Neither these branches nor the separately defined rational Ogg/Tate-form
  conductor are asserted to equal the full classical conductor without
  additional mathematical justification.
- The candidate-set existence and finite-support limitations are disclosed
  without treating totalized Lean infima or products as undefined.
- The chapter identifies the final `sorry` and does not invent proof
  dependencies from the namespace `Corollaries`.

## Review boundary

No announced inequality is verified by this review. No Lean compilation,
transitive axiom audit, kernel replay or human expert review was performed.
Acceptance must be tied to the chapter hash above or a separately reviewed
revision.
