"""測試兩種編輯距離演算法、回溯結果及特殊輸入。"""
import unittest
from itertools import product

from edit_distance import edit_distance_dp, edit_distance_recursive, edit_operations


class EditDistanceTests(unittest.TestCase):
    def check_pair(self, a, b, expected=None):
        distance, dp = edit_distance_dp(a, b)
        recursive, _ = edit_distance_recursive(a, b)
        self.assertEqual(distance, recursive)
        if expected is not None:
            self.assertEqual(distance, expected)
        ops = edit_operations(a, b, dp)
        self.assertEqual("".join(old for _, old, _ in ops), a)
        self.assertEqual("".join(new for _, _, new in ops), b)
        self.assertEqual(sum(action != "keep" for action, _, _ in ops), distance)

    def test_examples(self):
        for a, b, expected in (
            ("kitten", "sitting", 3), ("", "", 0), ("", "abc", 3),
            ("abc", "", 3), ("abc", "abc", 0), ("ab", "ba", 2),
            ("abc", "ab", 1), ("abc", "abcd", 1), ("abc", "axc", 1),
            ("電路", "電機", 1), ("你好", "您好", 1),
        ):
            with self.subTest(source=a, target=b):
                self.check_pair(a, b, expected)

    def test_all_short_binary_strings(self):
        words = ["".join(chars) for n in range(5) for chars in product("ab", repeat=n)]
        for a in words:
            for b in words:
                self.check_pair(a, b)

    def test_recursion_budget(self):
        with self.assertRaises(RuntimeError):
            edit_distance_recursive("aaa", "bbb", max_calls=2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
