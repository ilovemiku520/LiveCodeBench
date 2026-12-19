import json
import unittest

from lcb_runner.evaluation.compute_code_generation_metrics import check_correctness


class CallBasedEntryPointTest(unittest.TestCase):
    def grade(self, name, code, args, expected):
        case = {
            "fn_name": name,
            "inputs": ["\n".join(json.dumps(arg) for arg in args)],
            "outputs": [json.dumps(expected)],
        }
        return check_correctness(
            {"input_output": json.dumps(case)}, code, timeout=5, debug=False
        )[0]

    def test_preamble_is_not_a_submission(self):
        for name, code, args, expected in [
            ("add", "", [2, 3], 5),
            ("median", "pass", [[1, 5, 3]], 3),
            ("sum", "def unrelated(): pass", [[2, 3]], 5),
        ]:
            with self.subTest(name=name):
                self.assertEqual(self.grade(name, code, args, expected), [-4])

    def test_submission_can_bind_an_imported_name(self):
        for code in [
            "def add(a, b): return sum([a, b])",
            "from operator import add",
            "add = add",
            "def add(a, b): return reduce(globals()['operator'].add, [a, b])",
            "add = lambda a, b: a + b",
            "class Solution:\n    def add(self, a, b): return add(a, b)",
        ]:
            with self.subTest(code=code):
                self.assertEqual(self.grade("add", code, [2, 3], 5), [True])
