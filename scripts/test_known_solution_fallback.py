from itertools import product
import os
import unittest
from unittest.mock import patch

import daily_solver


PROBLEM_3872 = {
    "id": "3872",
    "title": "Longest Arithmetic Sequence After Changing At Most One Element",
    "slug": "longest-arithmetic-sequence-after-changing-at-most-one-element",
    "content": "Replace at most one element and find the longest arithmetic subarray.",
}

PROBLEM_3964 = {
    "id": "3964",
    "title": "Minimum Lights to Illuminate a Road",
    "slug": "minimum-lights-to-illuminate-a-road",
    "content": (
        "Existing bulbs at index i with lights[i] > 0 illuminate the inclusive "
        "range max(0, i - lights[i]) through min(n - 1, i + lights[i]). "
        "An additional bulb at j illuminates max(0, j - 1) through "
        "min(n - 1, j + 1). Return the minimum additional bulbs needed."
    ),
}


def longest_arithmetic_length(values):
    best = 1
    for start in range(len(values)):
        for end in range(start + 1, len(values)):
            if end - start == 1:
                best = max(best, 2)
                continue
            difference = values[start + 1] - values[start]
            if all(
                values[index] - values[index - 1] == difference
                for index in range(start + 2, end + 1)
            ):
                best = max(best, end - start + 1)
    return best


def brute_force_with_one_change(values):
    best = longest_arithmetic_length(values)
    for index in range(len(values)):
        for replacement in range(-15, 19):
            changed = list(values)
            changed[index] = replacement
            best = max(best, longest_arithmetic_length(changed))
    return best


class TrustedSolutionFallbackTests(unittest.TestCase):
    def load_solution(self):
        code = daily_solver.trusted_daily_solution(PROBLEM_3872)
        self.assertIsNotNone(code)
        namespace = {}
        exec(compile(code, "<test-trusted-solution>", "exec"), namespace)
        return code, namespace["Solution"]()

    def test_problem_3872_uses_deterministic_solution_without_gemini(self):
        with patch.object(
            daily_solver,
            "gemini",
            side_effect=AssertionError("Gemini generation should not be needed"),
        ) as mocked_gemini:
            result, code = daily_solver.generate_valid_solution(
                PROBLEM_3872,
                "2026-12-17",
            )

        self.assertTrue(result["trusted_solution"])
        self.assertEqual(code, daily_solver.validate_code(code))
        self.assertTrue(daily_solver.verify_trusted_solution(PROBLEM_3872, code))
        mocked_gemini.assert_not_called()

    def test_trusted_solution_matches_official_examples_and_edge_cases(self):
        _, solution = self.load_solution()
        cases = (
            ([9, 7, 5, 10, 1], 5),
            ([1, 2, 6, 7], 3),
            ([1, 2, 3, 4], 4),
            ([1, 1, 1, 1], 4),
            ([1, 2, 6, 7, 8], 4),
            ([1, 5, 9, 14], 4),
        )
        for nums, expected in cases:
            with self.subTest(nums=nums):
                self.assertEqual(expected, solution.longestArithmetic(nums))

    def test_trusted_solution_matches_exhaustive_brute_force(self):
        _, solution = self.load_solution()
        # For arrays of length <= 6 with values 0..3, a valid AP's
        # difference is in [-3, 3], so [-15, 18] covers every replacement.
        for length in (4, 5, 6):
            for values in product(range(4), repeat=length):
                with self.subTest(values=values):
                    self.assertEqual(
                        brute_force_with_one_change(values),
                        solution.longestArithmetic(list(values)),
                    )

    def test_ai_review_outage_uses_only_the_verified_trusted_solution(self):
        code = daily_solver.trusted_daily_solution(PROBLEM_3872)
        result = {
            "skip": False,
            "code": code,
            "trusted_solution": True,
        }
        with (
            patch.object(
                daily_solver,
                "generate_valid_solution",
                return_value=(result, code),
            ),
            patch.object(
                daily_solver,
                "review",
                side_effect=RuntimeError(
                    "Gemini request failed after 2 round(s): HTTP 503"
                ),
            ),
            patch.dict(os.environ, {"AI_REVIEW_REPAIR_ATTEMPTS": "0"}),
        ):
            reviewed_result, reviewed_code = daily_solver.generate_reviewed_solution(
                PROBLEM_3872,
                "2026-12-17",
            )

        self.assertIs(result, reviewed_result)
        self.assertEqual(code, reviewed_code)

    def test_ai_review_rejection_uses_exhaustively_verified_trusted_solution(self):
        code = daily_solver.trusted_daily_solution(PROBLEM_3872)
        result = {
            "skip": False,
            "code": code,
            "trusted_solution": True,
        }
        with (
            patch.object(
                daily_solver,
                "generate_valid_solution",
                return_value=(result, code),
            ),
            patch.object(
                daily_solver,
                "review",
                side_effect=RuntimeError(
                    "The AI review did not approve the solution: incorrect bridge logic"
                ),
            ),
            patch.dict(os.environ, {"AI_REVIEW_REPAIR_ATTEMPTS": "0"}),
        ):
            reviewed_result, reviewed_code = daily_solver.generate_reviewed_solution(
                PROBLEM_3872,
                "2026-12-17",
            )

        self.assertIs(result, reviewed_result)
        self.assertEqual(code, reviewed_code)

    def test_ai_review_rejection_is_not_bypassed_when_local_verification_fails(self):
        code = daily_solver.trusted_daily_solution(PROBLEM_3872)
        result = {
            "skip": False,
            "code": code,
            "trusted_solution": True,
        }
        with (
            patch.object(
                daily_solver,
                "generate_valid_solution",
                return_value=(result, code),
            ),
            patch.object(
                daily_solver,
                "verify_trusted_solution",
                return_value=False,
            ),
            patch.object(
                daily_solver,
                "review",
                side_effect=RuntimeError(
                    "The AI review did not approve the solution: incorrect bridge logic"
                ),
            ),
            patch.dict(os.environ, {"AI_REVIEW_REPAIR_ATTEMPTS": "0"}),
        ):
            with self.assertRaisesRegex(
                RuntimeError, "The AI review did not approve"
            ):
                daily_solver.generate_reviewed_solution(
                    PROBLEM_3872,
                    "2026-12-17",
                )

    def test_ai_review_rejection_is_not_bypassed_for_untrusted_solution(self):
        code = daily_solver.trusted_daily_solution(PROBLEM_3872)
        result = {"skip": False, "code": code}
        with (
            patch.object(
                daily_solver,
                "generate_valid_solution",
                return_value=(result, code),
            ),
            patch.object(
                daily_solver,
                "review",
                side_effect=RuntimeError(
                    "The AI review did not approve the solution: incorrect edge case"
                ),
            ),
            patch.dict(os.environ, {"AI_REVIEW_REPAIR_ATTEMPTS": "0"}),
        ):
            with self.assertRaisesRegex(
                RuntimeError, "The AI review did not approve"
            ):
                daily_solver.generate_reviewed_solution(
                    {"id": "1", "title": "Example", "content": "Example."},
                    "2026-12-17",
                )

    def test_unknown_problem_does_not_use_the_trusted_fallback(self):
        self.assertIsNone(
            daily_solver.trusted_daily_solution({
                "id": "1",
                "title": "Two Sum",
                "slug": "two-sum",
            })
        )

    def test_problem_3964_uses_deterministic_solution_without_gemini(self):
        with patch.object(
            daily_solver,
            "gemini",
            side_effect=AssertionError("Gemini generation should not be needed"),
        ) as mocked_gemini:
            result, code = daily_solver.generate_valid_solution(
                PROBLEM_3964,
                "2026-12-28",
            )

        self.assertTrue(result["trusted_solution"])
        self.assertEqual(code, daily_solver.validate_code(code))
        self.assertTrue(daily_solver.verify_trusted_solution(PROBLEM_3964, code))
        mocked_gemini.assert_not_called()

    def test_problem_3964_official_examples_and_edge_cases(self):
        code = daily_solver.trusted_daily_solution(PROBLEM_3964)
        namespace = {}
        exec(compile(code, "<test-min-lights>", "exec"), namespace)
        solution = namespace["Solution"]()

        cases = (
            ([0, 0, 0, 0], 2),
            ([0, 0, 0, 2, 0], 1),
            ([0], 1),
            ([1], 0),
            ([0, 0], 1),
            ([0, 0, 0, 0, 0], 2),
            ([0, 1, 0], 0),
            ([0, 0, 1, 0, 0], 2),
            ([2, 0, 0, 0, 0, 2], 0),
            ([0, 0, 0, 0, 1], 1),
            ([0, 0, 0, 0, 0, 0, 0], 3),
        )
        for lights, expected in cases:
            with self.subTest(lights=lights):
                self.assertEqual(expected, solution.minLights(lights))

    def test_problem_3964_matches_brute_force_for_all_small_inputs(self):
        code = daily_solver.trusted_daily_solution(PROBLEM_3964)
        self.assertTrue(daily_solver.verify_trusted_solution(PROBLEM_3964, code))

    def test_problem_3964_verified_solution_survives_false_ai_rejection(self):
        code = daily_solver.trusted_daily_solution(PROBLEM_3964)
        result = {
            "skip": False,
            "code": code,
            "trusted_solution": True,
        }
        with (
            patch.object(
                daily_solver,
                "generate_valid_solution",
                return_value=(result, code),
            ),
            patch.object(
                daily_solver,
                "review",
                side_effect=RuntimeError(
                    "The AI review did not approve the solution: greedy placement is incorrect"
                ),
            ),
            patch.dict(os.environ, {"AI_REVIEW_REPAIR_ATTEMPTS": "2"}),
        ):
            reviewed_result, reviewed_code = daily_solver.generate_reviewed_solution(
                PROBLEM_3964,
                "2026-12-28",
            )

        self.assertIs(result, reviewed_result)
        self.assertEqual(code, reviewed_code)


if __name__ == "__main__":
    unittest.main()
