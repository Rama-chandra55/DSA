import io
import json
import os
import unittest
from unittest.mock import MagicMock, patch
from urllib.error import HTTPError

import daily_solver


class GeminiFallbackTests(unittest.TestCase):
    def make_response(self, payload):
        response_text = json.dumps(payload)
        api_payload = {
            "candidates": [
                {"content": {"parts": [{"text": response_text}]}}
            ]
        }
        response = MagicMock()
        response.__enter__.return_value = response
        response.read.return_value = json.dumps(api_payload).encode("utf-8")
        return response

    def make_groq_response(self, payload):
        api_payload = {
            "choices": [
                {
                    "message": {"content": json.dumps(payload)},
                    "finish_reason": "stop",
                }
            ]
        }
        response = MagicMock()
        response.__enter__.return_value = response
        response.read.return_value = json.dumps(api_payload).encode("utf-8")
        return response

    def test_timeout_moves_to_next_model_without_waiting(self):
        response = self.make_response({"skip": False, "code": "class Solution:\n    pass"})
        with (
            patch.object(daily_solver, "KEY", "test-key"),
            patch.object(daily_solver, "MODEL", "primary-model"),
            patch.object(daily_solver, "GEMINI_RUN_DEADLINE", None),
            patch.dict(
                os.environ,
                {
                    "GEMINI_FALLBACK_MODEL": "fallback-model",
                    "GEMINI_SECONDARY_FALLBACK_MODEL": "secondary-model",
                },
            ),
            patch.object(
                daily_solver,
                "urlopen",
                side_effect=[TimeoutError("simulated timeout"), response],
            ) as mocked_urlopen,
        ):
            result = daily_solver.gemini(
                "test prompt",
                timeout=2,
                max_total_seconds=10,
            )

        self.assertEqual("class Solution:\n    pass", result["code"])
        self.assertEqual(2, mocked_urlopen.call_count)
        fallback_request = mocked_urlopen.call_args_list[1].args[0]
        self.assertIn("fallback-model:generateContent", fallback_request.full_url)

    def test_groq_fallback_is_used_after_gemini_outage(self):
        response = self.make_groq_response(
            {"skip": False, "code": "class Solution:\\n    pass"}
        )

        unavailable = HTTPError(
            "https://generativelanguage.googleapis.com/test",
            503,
            "Service Unavailable",
            {},
            io.BytesIO(b'{"error":{"code":503,"status":"UNAVAILABLE"}}'),
        )

        with (
            patch.object(daily_solver, "KEY", "test-key"),
            patch.object(daily_solver, "MODEL", "primary-model"),
            patch.object(daily_solver, "GEMINI_RUN_DEADLINE", None),
            patch.dict(
                os.environ,
                {
                    "GROQ_API_KEY": "test-groq-key",
                    "GROQ_MODEL": "openai/gpt-oss-120b",
                    "GEMINI_FALLBACK_MODEL": "",
                    "GEMINI_SECONDARY_FALLBACK_MODEL": "",
                    "GEMINI_TERTIARY_FALLBACK_MODEL": "",
                    "GEMINI_QUATERNARY_FALLBACK_MODEL": "",
                    "GEMINI_RETRY_ROUNDS": "2",
                },
            ),
            patch.object(
                daily_solver,
                "urlopen",
                side_effect=[unavailable, response],
            ) as mocked_urlopen,
        ):
            result = daily_solver.gemini(
                "test prompt",
                timeout=2,
                max_total_seconds=10,
            )

        self.assertEqual("class Solution:\\n    pass", result["code"])
        self.assertEqual(2, mocked_urlopen.call_count)
        fallback_request = mocked_urlopen.call_args_list[1].args[0]
        self.assertIn("api.groq.com/openai/v1/chat/completions", fallback_request.full_url)
        self.assertEqual(
            "Bearer test-groq-key",
            fallback_request.get_header("Authorization"),
        )

    def test_review_uses_small_decision_only_response(self):
        code = "class Solution:\n    def solve(self):\n        return True\n"
        problem = {
            "title": "Example",
            "id": "1",
            "content": "Return true for this example problem.",
        }
        with patch.object(
            daily_solver,
            "gemini",
            return_value={"approved": True, "issues": []},
        ) as mocked_gemini:
            reviewed = daily_solver.review(problem, code)

        self.assertEqual(code, reviewed)
        self.assertEqual(512, mocked_gemini.call_args.kwargs["max_output_tokens"])
        self.assertEqual(30, mocked_gemini.call_args.kwargs["timeout"])

    def test_review_rejects_unverified_solution(self):
        code = "class Solution:\n    def solve(self):\n        return True\n"
        problem = {
            "title": "Example",
            "id": "1",
            "content": "Return true for this example problem.",
        }
        with patch.object(
            daily_solver,
            "gemini",
            return_value={
                "approved": False,
                "issues": ["An edge case is not handled."],
            },
        ):
            with self.assertRaisesRegex(
                RuntimeError, "An edge case is not handled"
            ):
                daily_solver.review(problem, code)


    def test_all_models_retry_after_transient_503_and_succeed(self):
        response = self.make_response(
            {"skip": False, "code": "class Solution:\n    pass"}
        )

        def unavailable():
            return HTTPError(
                "https://generativelanguage.googleapis.com/test",
                503,
                "Service Unavailable",
                {},
                io.BytesIO(b'{"error":{"code":503,"status":"UNAVAILABLE"}}'),
            )

        with (
            patch.object(daily_solver, "KEY", "test-key"),
            patch.object(daily_solver, "MODEL", "primary-model"),
            patch.object(daily_solver, "GEMINI_RUN_DEADLINE", None),
            patch.dict(
                os.environ,
                {
                    "GEMINI_FALLBACK_MODEL": "fallback-model",
                    "GEMINI_SECONDARY_FALLBACK_MODEL": "secondary-model",
                    "GEMINI_TERTIARY_FALLBACK_MODEL": "",
                    "GEMINI_QUATERNARY_FALLBACK_MODEL": "",
                    "GEMINI_RETRY_ROUNDS": "2",
                    "GEMINI_RETRY_BACKOFF_SECONDS": "1",
                },
            ),
            patch.object(
                daily_solver,
                "urlopen",
                side_effect=[
                    unavailable(),
                    unavailable(),
                    unavailable(),
                    response,
                ],
            ) as mocked_urlopen,
            patch.object(daily_solver.time, "sleep") as mocked_sleep,
        ):
            result = daily_solver.gemini(
                "test prompt",
                timeout=2,
                max_total_seconds=20,
            )

        self.assertEqual("class Solution:\n    pass", result["code"])
        self.assertEqual(4, mocked_urlopen.call_count)
        mocked_sleep.assert_called_once_with(1)
        retried_request = mocked_urlopen.call_args_list[3].args[0]
        self.assertIn("primary-model:generateContent", retried_request.full_url)

    def test_all_models_fail_after_configured_retry_rounds(self):
        def unavailable():
            return HTTPError(
                "https://generativelanguage.googleapis.com/test",
                503,
                "Service Unavailable",
                {},
                io.BytesIO(b'{"error":{"code":503,"status":"UNAVAILABLE"}}'),
            )

        with (
            patch.object(daily_solver, "KEY", "test-key"),
            patch.object(daily_solver, "MODEL", "primary-model"),
            patch.object(daily_solver, "GEMINI_RUN_DEADLINE", None),
            patch.dict(
                os.environ,
                {
                    "GEMINI_FALLBACK_MODEL": "fallback-model",
                    "GEMINI_SECONDARY_FALLBACK_MODEL": "",
                    "GEMINI_TERTIARY_FALLBACK_MODEL": "",
                    "GEMINI_QUATERNARY_FALLBACK_MODEL": "",
                    "GEMINI_RETRY_ROUNDS": "2",
                    "GEMINI_RETRY_BACKOFF_SECONDS": "1",
                },
            ),
            patch.object(
                daily_solver,
                "urlopen",
                side_effect=[unavailable(), unavailable(), unavailable(), unavailable()],
            ) as mocked_urlopen,
            patch.object(daily_solver.time, "sleep") as mocked_sleep,
        ):
            with self.assertRaisesRegex(RuntimeError, "after 2 round"):
                daily_solver.gemini(
                    "test prompt",
                    timeout=2,
                    max_total_seconds=20,
                )

        self.assertEqual(4, mocked_urlopen.call_count)
        mocked_sleep.assert_called_once_with(1)


    def test_from_imports_validate_the_module_not_the_imported_symbol(self):
        code = (
            "from collections import defaultdict, deque\n"
            "from typing import List\n"
            "class Solution:\n"
            "    def solve(self):\n"
            "        return defaultdict(list)\n"
        )
        self.assertEqual(code.strip(), daily_solver.validate_code(code))

    def test_third_party_from_imports_are_still_rejected(self):
        code = (
            "from sortedcontainers import SortedList\n"
            "class Solution:\n"
            "    pass\n"
        )
        with self.assertRaisesRegex(
            RuntimeError, "approved Python standard-library imports"
        ):
            daily_solver.validate_code(code)


    def test_invalid_generated_code_gets_one_regeneration(self):
        problem = {
            "title": "Example",
            "id": "1",
            "content": "Return true for this example problem.",
        }
        invalid = {"skip": False, "code": "def solve():\n    return True"}
        valid = {
            "skip": False,
            "code": "class Solution:\n    def solve(self):\n        return True",
        }

        with patch.object(
            daily_solver,
            "gemini",
            side_effect=[invalid, valid],
        ) as mocked_gemini:
            result, code = daily_solver.generate_valid_solution(
                problem,
                "2026-11-24",
            )

        self.assertIs(valid, result)
        self.assertEqual(
            "class Solution:\n    def solve(self):\n        return True",
            code,
        )
        self.assertEqual(2, mocked_gemini.call_count)
        self.assertIn(
            "previous response failed local Python validation",
            mocked_gemini.call_args_list[1].args[0],
        )


    def test_review_rejection_triggers_targeted_repair_and_re_review(self):
        problem = {
            "title": "Example",
            "id": "1",
            "content": "Return true for this example problem.",
        }
        original_code = (
            "class Solution:\n"
            "    def solve(self):\n"
            "        return None\n"
        )
        repaired_code = (
            "class Solution:\n"
            "    def solve(self):\n"
            "        return True\n"
        )
        original = {"skip": False, "code": original_code}
        repaired = {"skip": False, "code": repaired_code}

        with (
            patch.object(
                daily_solver,
                "generate_valid_solution",
                return_value=(original, original_code),
            ),
            patch.object(
                daily_solver,
                "review",
                side_effect=[
                    RuntimeError(
                        "The AI review did not approve the solution: "
                        "missing collections import; rolling hash collision risk"
                    ),
                    repaired_code,
                ],
            ) as mocked_review,
            patch.object(
                daily_solver,
                "gemini",
                return_value=repaired,
            ) as mocked_gemini,
            patch.dict(os.environ, {"AI_REVIEW_REPAIR_ATTEMPTS": "2"}),
        ):
            result, reviewed_code = daily_solver.generate_reviewed_solution(
                problem,
                "2026-11-25",
            )

        self.assertIs(repaired, result)
        self.assertEqual(repaired_code, reviewed_code)
        self.assertEqual(2, mocked_review.call_count)
        mocked_gemini.assert_called_once()
        repair_prompt = mocked_gemini.call_args.args[0]
        self.assertIn("missing collections import", repair_prompt)
        self.assertIn("rolling hash collision risk", repair_prompt)
        self.assertIn(original_code, repair_prompt)


    def test_review_repair_retries_when_model_returns_skip(self):
        problem = {
            "title": "Smallest Unique Subarray",
            "id": "3934",
            "content": "Find the minimum length of a unique subarray.",
        }
        original_code = (
            "class Solution:\n"
            "    def solve(self):\n"
            "        return None\n"
        )
        repaired_code = (
            "class Solution:\n"
            "    def solve(self):\n"
            "        return True\n"
        )
        original = {"skip": False, "code": original_code}
        skipped = {"skip": True, "code": ""}
        repaired = {"skip": False, "code": repaired_code}

        with (
            patch.object(
                daily_solver,
                "generate_valid_solution",
                return_value=(original, original_code),
            ),
            patch.object(
                daily_solver,
                "review",
                side_effect=[
                    RuntimeError(
                        "The AI review did not approve the solution: "
                        "rolling hash collision risk"
                    ),
                    repaired_code,
                ],
            ) as mocked_review,
            patch.object(
                daily_solver,
                "gemini",
                side_effect=[skipped, repaired],
            ) as mocked_gemini,
            patch.dict(os.environ, {"AI_REVIEW_REPAIR_ATTEMPTS": "2"}),
        ):
            result, reviewed_code = daily_solver.generate_reviewed_solution(
                problem,
                "2026-11-25",
            )

        self.assertIs(repaired, result)
        self.assertEqual(repaired_code, reviewed_code)
        self.assertEqual(2, mocked_review.call_count)
        self.assertEqual(2, mocked_gemini.call_count)
        retry_prompt = mocked_gemini.call_args_list[1].args[0]
        self.assertIn("skip=true is not acceptable", retry_prompt)
        self.assertIn("suffix array with Kasai LCP", retry_prompt)


    def test_verified_daily_challenge_skip_tries_next_model(self):
        skipped = self.make_response({"skip": True, "code": ""})
        valid = self.make_response(
            {"skip": False, "code": "class Solution:\\n    pass"}
        )

        with (
            patch.object(daily_solver, "KEY", "test-key"),
            patch.object(daily_solver, "MODEL", "primary-model"),
            patch.object(daily_solver, "GEMINI_RUN_DEADLINE", None),
            patch.dict(
                os.environ,
                {
                    "GEMINI_FALLBACK_MODEL": "fallback-model",
                    "GEMINI_SECONDARY_FALLBACK_MODEL": "",
                    "GEMINI_TERTIARY_FALLBACK_MODEL": "",
                    "GEMINI_QUATERNARY_FALLBACK_MODEL": "",
                    "GEMINI_RETRY_ROUNDS": "1",
                },
            ),
            patch.object(
                daily_solver,
                "urlopen",
                side_effect=[skipped, valid],
            ) as mocked_urlopen,
        ):
            result = daily_solver.gemini(
                "verified daily challenge",
                timeout=2,
                max_total_seconds=10,
                allow_skip=False,
            )

        self.assertFalse(result["skip"])
        self.assertEqual(2, mocked_urlopen.call_count)
        fallback_request = mocked_urlopen.call_args_list[1].args[0]
        self.assertIn("fallback-model:generateContent", fallback_request.full_url)


    def test_alternative_solution_is_allowed_to_skip(self):
        problem = {
            "title": "Example",
            "id": "1",
            "content": "Return true for this example problem.",
        }
        skipped = {"skip": True, "code": ""}

        with patch.object(
            daily_solver,
            "gemini",
            return_value=skipped,
        ) as mocked_gemini:
            result, code = daily_solver.generate_valid_solution(
                problem,
                "2026-11-28",
                alternative=True,
            )

        self.assertIs(skipped, result)
        self.assertIsNone(code)
        self.assertTrue(mocked_gemini.call_args.kwargs["allow_skip"])


    def test_long_lines_are_style_warnings_not_validation_failures(self):
        expression = " + ".join(["1"] * 60)
        code = (
            "class Solution:\\n"
            "    def solve(self):\\n"
            "        return " + expression
        )

        self.assertGreater(len(code.splitlines()[2]), 100)
        self.assertEqual(code, daily_solver.validate_code(code))


if __name__ == "__main__":
    unittest.main()
