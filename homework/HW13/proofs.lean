-- HW13：ChatGPT 協助撰寫的 Lean 4 教學例子。
theorem implication_demo (P Q : Prop) (hp : P) (h : P → Q) : Q := by
  exact h hp

theorem and_swap_demo (P Q : Prop) : P ∧ Q → Q ∧ P := by
  intro h
  exact And.intro h.right h.left

theorem trans_demo (P Q R : Prop) (hpq : P → Q) (hqr : Q → R) :
    P → R := by
  intro hp
  exact hqr (hpq hp)

theorem arithmetic_demo : (2 : Nat) + 3 = 5 := by
  rfl

theorem zero_add_demo (n : Nat) : 0 + n = n := by
  induction n with
  | zero => rfl
  | succ n ih =>
    simp only [Nat.add_succ, ih]

#print axioms implication_demo
#print axioms and_swap_demo
#print axioms trans_demo
#print axioms arithmetic_demo
#print axioms zero_add_demo
