# Number-field abc chapter review

Outcome: **GO — independent AI source review passed. No required corrections found.**

Reviewed at 2026-12-08T16:09:36.320678+00:00. Reviewer: AI agent separate
from the chapter author. This is a source-to-prose review, not human expert
review or verification of an abc proof.

## Reviewed versions

- [`chapters/number-field-abc.fragment.html`](../chapters/number-field-abc.fragment.html)
- Chapter SHA-256: `ae5659648e7cd05c5feef49f78f896fde76d4388c37a4225df7d863de87848bf`
- [`AbcInequalityFields.lean`](../sources/statements/AbcInequalityFields.lean)
- Source SHA-256: `6a7762e74cba930f011831e75bb0176ffcc625e4c64b9029047aaa6ad92db4c9`

The source hash matches the preserved manifest. All 11 chapter links point
to valid line numbers in that 89-line source. Generated-page navigation was not
part of this review.

## Checks and findings

No mathematical correctness findings requiring changes.

- **Normalization:** `h(x)` is exactly the supplied `logHeight₁ x` divided
  by `[F:Q]`. The radical is a normalized sum over nonzero prime ideals
  selected by the stated multiplicative-valuation condition, with each
  selected ideal counted once. The chapter correctly excludes infinite
  places from that radical sum.
- **Eligible elements:** the exclusions `x != 0,1` are preserved. The field
  degree is positive for actual number fields. The discussion of the
  wrapper's `d=0` case correctly treats it as having no field witness;
  it does not invent undefined real division or warn of a source failure.
- **First clause:** the constant is the three-level exponential
  `2^(2^(2^A))`, with
  `A=((d+3)!)^(80*(d+1))*(n+2)^(d+1)`. Both `d` and `n` are universally
  quantified; the constant is uniform over fields of that degree and
  eligible elements.
- **Second clause:** the constant is `2^(2^B)`, with
  `B=((d+3)!)^160*(n+2)^2`, with the same bound shape. The name
  `FixedDegree` is not misread as fixing one field or omitting the
  universal degree quantifier.
- **Third clause:** `t` is selected before all number fields and elements.
  The chapter correctly gives `M_t=2^(2^(2^16*(t+2)))` and
  `E_t=2^(2^13*(t+2))`. It preserves the entire remainder
  `M_t*(delta(F)+(1+log d)^E_t)`, including multiplication of the
  discriminant by `M_t` rather than by `1+epsilon_t`. The HTML
  superscript nesting represents these groupings correctly.
- **Logical scope:** the chapter says all three clauses are required
  together and makes no unsupported assertion that one is proved from
  another. It does not identify these specific explicit constants with
  the weaker usual existence-of-a-constant formulation of abc.
- **Proof status:** the final `sorry` is correctly described as a missing
  proof. No compilation, completed proof or human expert acceptance is
  claimed.

## Acceptance boundary

GO applies to the fidelity of this prose at the chapter hash above. It does
not establish any of the three announced inequalities. No Lean compilation,
transitive axiom audit, kernel replay, human expert review or review of
unpublished mathematics was performed.
