import Mathlib

set_option autoImplicit false
set_option relaxedAutoImplicit false
set_option maxSynthPendingDepth 3
set_option linter.unusedVariables false

namespace EffectiveRoth

namespace ExplicitBounds.RothTheorem

def rothExplicitThreshold (e n : ℕ) : ℕ :=
  2 ^ (2 ^ 64 * (n + 1) ^ 6 * (Nat.log 2 (e * (n + 1)) + 2) ^ 5)

def rpow_lt_abs_sub_of_rothExplicitThreshold : Prop := ∀ (n : ℕ) (f : Polynomial ℤ) (hf : 2 ≤ f.natDegree)
    (hirr : Irreducible (f.map (Int.castRingHom ℚ))) (α : ℝ) (hα : Polynomial.aeval α f = 0)
    (x y : ℤ) (hy : 0 < y)
    (hC : rothExplicitThreshold f.natDegree n * (1 + Real.log (∑ i ∈ f.support, |(f.coeff i : ℝ)|)) ≤
      Real.log y),
    (y : ℝ) ^ (-2 - 1 / ((n : ℝ) + 1)) < |α - x / y|

end ExplicitBounds.RothTheorem

def Statement : Prop :=
  ExplicitBounds.RothTheorem.rpow_lt_abs_sub_of_rothExplicitThreshold

theorem statement : Statement := sorry

end EffectiveRoth
