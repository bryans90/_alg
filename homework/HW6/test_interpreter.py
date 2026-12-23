"""自動測試 Lambda Calculus 解譯器。"""
import unittest

from lambda_interpreter import App, Var, Abs, evaluate, free_vars, parse, show


class InterpreterTests(unittest.TestCase):
    def normal(self, source, expected, steps=None):
        term, count, ok = evaluate(source, trace=False)
        self.assertTrue(ok)
        self.assertEqual(term, parse(expected))
        if steps is not None:
            self.assertEqual(count, steps)

    def test_identity(self):
        self.normal(r"(\x.x) a", "a", 1)

    def test_left_associativity(self):
        self.assertEqual(parse("f a b"), App(App(Var("f"), Var("a")), Var("b")))

    def test_multiple_parameters(self):
        self.normal("(λx y.x) a b", "a", 2)

    def test_shadowing(self):
        self.normal("(λx.λx.x) a", "λx.x", 1)

    def test_capture_avoidance(self):
        term, steps, ok = evaluate("(λx.λy.x) y", trace=False)
        self.assertTrue(ok)
        self.assertEqual(term, Abs("y_1", Var("y")))
        self.assertEqual(free_vars(term), {"y"})
        self.assertEqual(steps, 1)

    def test_fresh_name_collision(self):
        self.normal("(λx.λy.x y_1) y", "λy_2.y y_1", 1)

    def test_nested_shadowing(self):
        term, _, ok = evaluate("(λx.λy.y (λy.x y)) y", trace=False)
        self.assertTrue(ok)
        self.assertEqual(free_vars(term), {"y"})
        self.assertEqual(show(term), "(λy_1.(y_1 (λy_1.(y y_1))))")

    def test_church_true(self):
        self.normal("(λp a b.p a b) (λt f.t) a b", "a", 5)

    def test_church_add(self):
        self.normal("(λm n f x.m f (n f x)) (λf x.f (f x)) (λf x.f (f (f x)))",
                    "λf x.f (f (f (f (f x))))", 6)

    def test_church_multiply(self):
        self.normal("(λm n f.m (n f)) (λf x.f (f x)) (λf x.f (f (f x)))",
                    "λf x.f (f (f (f (f (f x)))))", 7)

    def test_normal_order(self):
        self.normal("(λx.a) ((λz.z z) (λz.z z))", "a", 1)

    def test_under_lambda(self):
        self.normal("λx.(λy.y) x", "λx.x", 1)

    def test_divergence_limit(self):
        source = "(λx.x x) (λx.x x)"
        term, steps, ok = evaluate(source, max_steps=4, trace=False)
        self.assertEqual(term, parse(source))
        self.assertEqual(steps, 4)
        self.assertFalse(ok)

    def test_exact_limit(self):
        term, steps, ok = evaluate("(λx.x) a", max_steps=1, trace=False)
        self.assertEqual((term, steps, ok), (Var("a"), 1, True))

    def test_invalid_inputs(self):
        for source in ("", "λ.x", "(x", "x)", "x + y", "λx.", "λx x"):
            with self.subTest(source=source), self.assertRaises(ValueError):
                parse(source)

    def test_display_round_trip(self):
        term = parse("(λx y.x y) (λz.z)")
        self.assertEqual(parse(show(term)), term)


if __name__ == "__main__":
    unittest.main(verbosity=2)
