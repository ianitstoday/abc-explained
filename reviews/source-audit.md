# Source audit: initial archive

Review type: independent AI source inspection and local byte-integrity checks.
Human expert review: not performed. Lean compilation and kernel verification: not performed.

## Frozen source

The manifest records retrieval on 2026-12-08 at 04:49:09 UTC from
<https://alpo.ge/statements_only.tar.gz>. The preserved archive contains 41 Lean files
with 7,424 lines in total. Its SHA-256 is:

```text
8320c39d8c43ba74d4ba5d3b2e3bb87a6340764d1c2e5d923d3f99f848636796
```

I independently recomputed the archive hash and its 69,913-byte size. For each of the
41 files, I checked its SHA-256, byte count and line count against
[`sources/manifest.json`](../sources/manifest.json), and compared the extracted file
byte for byte with its member in the preserved tar archive. Every check passed.
These checks establish local fidelity to the recorded download, not authorship or
mathematical correctness.

Each file contains exactly one final declaration named `statement`, and all 41 have
the exact body `theorem statement : Statement := sorry`. This is an inspection of
those named declarations, not a claim that every declaration in the archive lacks
a proof. The 41 headline conclusions have placeholders in the supplied source.
A successful build, if later obtained, would not fill those placeholders.

## Rational abc: checked interpretation

The pilot source is
[`AbcInequalityRationals.lean`](../sources/statements/AbcInequalityRationals.lean),
926 bytes, 51 lines; SHA-256
`3272d992967acfe7799c9d401e6b77ae1fe6ff5dc43827cfd61ddfb9d7e8f1af`.

- Line 15 defines the natural radical as the product of the distinct primes in
  `m.primeFactors`. Prime multiplicities do not repeat factors.
- Lines 17–18 quantify over natural numbers `a`, `b` and `c`, require `a > 0`,
  `b > 0`, `gcd(a,b) = 1` and `a+b=c`, and conclude an inequality in the real
  numbers. Positivity of `c` follows from the first two inequalities and the sum;
  no separate `c > 0` assumption is missing. Coprimality with `c` follows from
  the sum as well.
- Lines 28–30 define `tower 0 x = x` and `tower (h+1) x = 2^(tower h x)`.
  Therefore `tower 3 (12*n+90)` is `2^(2^(2^(12*n+90)))`: three nested
  exponentials, with `12*n+90` at the top.
- Line 40 quantifies over **every** natural number `n`, including zero, and fixes
  both the exponent increment and the constant: `epsilon_n = 1/(n+1)` and
  `K_n = tower 3 (12*n+90)`. Here the increment is real-valued, as required by
  `NaturalInequalityAt`; it is not truncated natural-number division.
- Lines 46–47 set the public `Statement` equal to that explicit claim. Line 49
  supplies `sorry` in place of its proof.

The example `1 + 8 = 9` satisfies the hypotheses. The distinct prime divisors of
`1*8*9 = 72` are 2 and 3, so its radical is 6. The example illustrates the
definition; it cannot establish the universal bound.

## Deduction to the usual all-epsilon inequality

The following is our mathematical deduction from the written claim, not an
argument supplied in the archive and not a Lean-checked bridge in this pilot.

Given any real `epsilon > 0`, the Archimedean property supplies a natural `n`
with `1/(n+1) <= epsilon`. For an admissible triple, let `R = rad(a*b*c)`.
The product `a*b*c` is positive, and `R >= 1`. Monotonicity of real powers for
a base at least 1 gives

```text
c <= K_n * R^(1 + 1/(n+1)) <= K_n * R^(1 + epsilon).
```

`K_n` is a positive integer depending only on `n`, hence on the selected
`epsilon`, and not on `a`, `b` or `c`. The announced claim would therefore
imply the usual statement that, for each positive epsilon, some positive
constant bounds every admissible triple. This is a conditional implication.
The usual existence statement alone does not provide the particular explicit
constants printed in this source, so the pilot must not call the two statements
equivalent without a further argument.

## Review boundary

This audit checks source fidelity and the interpretation above. It does not
verify the announced abc inequality, any of the other 40 conclusions, a toolchain
version, the imported Mathlib, or an unpublished argument. No source was modified.
