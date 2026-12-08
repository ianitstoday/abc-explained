# Rational abc chapter review

Outcome: **AI source review passed; no required mathematical corrections found.**

Reviewed at 2026-12-08T04:52:42.362867+00:00. This is independent AI
inspection of the draft against its source, not human expert review and not
verification of the announced abc claim.

## Reviewed files

- Chapter: [`chapters/rational-abc.fragment.html`](../chapters/rational-abc.fragment.html)
- Chapter SHA-256: `549efca36f325ae648dae037ffb0fcdf4cd0a229c385b0cf003f66c0523a8560`
- Source: [`AbcInequalityRationals.lean`](../sources/statements/AbcInequalityRationals.lean)
- Source SHA-256: `3272d992967acfe7799c9d401e6b77ae1fe6ff5dc43827cfd61ddfb9d7e8f1af`

The source hash still matches the preserved manifest. The chapter has 7
source links; every named file and line anchor refers to this 51-line source.
This check did not test generated-page navigation.

## Findings

No blocking or nonblocking mathematical findings. The following points were
checked explicitly:

1. Positive natural `a,b`, `gcd(a,b)=1`, and `a+b=c` are the precise
   hypotheses of lines 17–18. The text correctly derives positivity of `c`.
2. The radical counts each prime once. `1+8=9`, `72=2^3*3^2` and radical 6
   are correct and are presented as an illustration rather than evidence for
   the universal claim.
3. `n` ranges over all natural numbers, including zero. The exponent increment
   `1/(n+1)` is interpreted as real division.
4. The recursive tower is expanded correctly as
   `K_n = 2^(2^(2^(12*n+90)))`; the displayed nested superscripts preserve this
   grouping.
5. `K_n` is fixed before the triple varies. It depends on `n` and not on the
   triple. The exponent examples 2 and 3/2 are correct.
6. The deduction to an arbitrary positive real epsilon is explicitly
   conditional. Choosing a reciprocal exponent no larger than epsilon and
   using radical at least 1 is sufficient. The displayed inequality chain
   is valid because `K_n` is positive.
7. The chapter claims the supplied explicit bounds would imply the usual
   all-epsilon bound. It does **not** incorrectly assert that the usual
   existential-constant abc statement supplies these particular constants.
8. The final `sorry` is identified as a missing proof. The chapter does not
   claim to recover an unpublished proof, to have compiled the file, or to
   have received human expert review.

## Boundary of acceptance

This review accepts the draft's fidelity to the supplied rational statement
and its conditional deduction, at the chapter hash above. It does not establish
that the source claim is true. No Lean compilation, axiom audit, kernel replay
or human mathematical review was performed. The rest of the 41-file archive
was not mathematically reviewed as part of this chapter check.
