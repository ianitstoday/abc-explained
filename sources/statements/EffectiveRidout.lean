import Mathlib

set_option autoImplicit false
set_option relaxedAutoImplicit false
set_option maxSynthPendingDepth 3
set_option linter.unusedVariables false

namespace EffectiveRidout

noncomputable section

namespace Arithmetic.Roth

open MvPolynomial

def coefficientNorm (f : Polynomial ℤ) : ℝ := ∑ i ∈ f.support, |(f.coeff i : ℝ)|

end Arithmetic.Roth

end

noncomputable section

namespace Arithmetic.Roth

open MvPolynomial

def logSum (S : Finset ℕ) : ℝ := ∑ l ∈ S, Real.log l

def RidoutBound (d : ℕ) (ε C : ℝ) : Prop :=
  ∀ f : Polynomial ℤ, f.natDegree = d → Irreducible (f.map (Int.castRingHom ℚ)) →
    ∀ α : ℝ, Polynomial.aeval α f = 0 → ∀ S : Finset ℕ, (∀ l ∈ S, l.Prime) →
      ∀ x y : ℤ, x ≠ 0 → 0 < y → IsCoprime x y → C * (1 + Real.log (coefficientNorm f) + logSum S) ≤ Real.log y →
        (y : ℝ) ^ (-2 - ε) < |α - x / y| * ∏ l ∈ S, ((padicNorm l (x : ℚ) * padicNorm l (y : ℚ) : ℚ) : ℝ)

def RidoutWith (C : ℕ → ℕ → ℕ) : Prop := ∀ d t : ℕ, 2 ≤ d → RidoutBound d (1 / ((t : ℝ) + 1)) (C d t)

end Arithmetic.Roth

end

namespace Arithmetic.Roth

def ridoutExplicit (d t : ℕ) : ℕ := 2 ^ ((d + t + 2) ^ (2 * d + 4) ^ (24 * (t + 1) ^ 2 + 2) + 2) ^ 16000

def ridoutWith_explicit : Prop := RidoutWith ridoutExplicit

end Arithmetic.Roth

def Statement : Prop :=
  Arithmetic.Roth.ridoutWith_explicit

theorem statement : Statement := sorry

end EffectiveRidout
