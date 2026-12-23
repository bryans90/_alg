-- HW14: ChatGPT-assisted Lambda Calculus in Lean 4.
-- This file requires local compilation with Lean 4; not compiled here.
namespace Lambda

inductive Term where
  | var : Nat → Term
  | lam : Term → Term
  | app : Term → Term → Term
  deriving Repr, DecidableEq

open Term

-- Raise indices that are free relative to the cutoff.
def lift (t : Term) (cutoff amount : Nat) : Term :=
  match t with
  | var i => if i ≥ cutoff then var (i + amount) else var i
  | lam b => lam (lift b (cutoff + 1) amount)
  | app f x => app (lift f cutoff amount) (lift x cutoff amount)

-- Replace index depth and remove the eliminated binder.
def substRemove (t : Term) (depth : Nat) (arg : Term) : Term :=
  match t with
  | var i =>
    if i == depth then lift arg 0 depth
    else if i > depth then var (i - 1)
    else var i
  | lam b => lam (substRemove b (depth + 1) arg)
  | app f x => app (substRemove f depth arg) (substRemove x depth arg)

-- Leftmost-outermost (normal-order) beta reduction, including under lambdas.
def step (t : Term) : Option Term :=
  match t with
  | var _ => none
  | lam b =>
    match step b with
    | some b' => some (lam b')
    | none => none
  | app f x =>
    match f with
    | lam b => some (substRemove b 0 x)
    | _ =>
      match step f with
      | some f' => some (app f' x)
      | none =>
        match step x with
        | some x' => some (app f x')
        | none => none

-- Store every intermediate term; fuel limits the number of reductions.
def reduceTrace (fuel : Nat) (t : Term) : List Term :=
  match fuel with
  | 0 => [t]
  | n + 1 =>
    match step t with
    | none => [t]
    | some t' => t :: reduceTrace n t'

def render (t : Term) : String :=
  match t with
  | var i => toString i
  | lam b => "(λ." ++ render b ++ ")"
  | app f x => "(" ++ render f ++ " " ++ render x ++ ")"

def showTrace (fuel : Nat) (t : Term) : List String :=
  (reduceTrace fuel t).map render

def identity : Term := lam (var 0)
def constant : Term := lam (lam (var 1))
def omegaPart : Term := lam (app (var 0) (var 0))
def omega : Term := app omegaPart omegaPart
def churchZero : Term := lam (lam (var 0))
def churchOne : Term := lam (lam (app (var 1) (var 0)))
def churchTwo : Term := lam (lam (app (var 1) (app (var 1) (var 0))))
def churchSucc : Term :=
  lam (lam (lam (app (var 1) (app (app (var 2) (var 1)) (var 0)))))

-- Expected concrete results checked by definitional equality.
example : step (app identity (var 0)) = some (var 0) := by rfl
example : step (app constant (var 0)) = some (lam (var 1)) := by rfl
example : step (app (lam (lam (var 0))) (var 0)) = some (lam (var 0)) := by rfl
example : step (app (lam (var 1)) (var 0)) = some (var 0) := by rfl
example : step omega = some omega := by rfl
example : step churchTwo = none := by rfl

-- The following print the complete traces up to normalization or fuel.
#eval showTrace 10 (app identity (var 0))
#eval showTrace 10 (app (app constant (var 0)) (var 1))
#eval showTrace 10 (app churchSucc churchOne)
#eval showTrace 4 omega

end Lambda
