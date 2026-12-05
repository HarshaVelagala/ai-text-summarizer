import unittest
from unittest.mock import Mock

import requests

from app_helpers import (
    build_gemini_request,
    build_summary_messages,
    compute_summary_stats,
    gemini_error_message,
    parse_gemini_response,
    request_gemini_json,
    validate_plagiarism_result,
    validate_summary_input,
    validate_summary_result,
)


class SummaryValidationTests(unittest.TestCase):
    def test_rejects_invalid_summary_shape(self):
        with self.assertRaises(ValueError):
            validate_summary_result({"short": ["not", "a", "string"]}, "short")

    def test_accepts_bullet_summary(self):
        result = {"bullets": ["Point one", "Point two", "Point three"]}
        self.assertIs(validate_summary_result(result, "bullets"), result)

    def test_rejects_a_summary_that_copies_the_input_opening(self):
        source = "The city council approved a new public transit plan after months of review."
        result = {"short": source}
        with self.assertRaisesRegex(ValueError, "repeated the beginning"):
            validate_summary_result(result, "short", source)

    def test_rejects_incomplete_short_summary(self):
        with self.assertRaisesRegex(ValueError, "incomplete"):
            validate_summary_result({"short": "The council approved the plan"}, "short")

    def test_requires_distinct_source_grounded_takeaway_entries(self):
        result = {
            "takeaways": [
                "Transit service will expand.",
                "Transit service will expand.",
                "Hospital access will improve.",
            ]
        }
        with self.assertRaisesRegex(ValueError, "duplicate"):
            validate_summary_result(result, "takeaways")


class SummaryPromptTests(unittest.TestCase):
    def test_full_source_is_preserved_for_short_300_1000_word_and_multitopic_inputs(self):
        paragraph = (
            "The council approved a transit plan after public hearings. "
            "The plan adds evening service and improves access to hospitals."
        )
        texts = [
            " ".join([paragraph] * 5),
            " ".join([paragraph] * 16),
            " ".join([paragraph] * 53),
            " ".join([paragraph] * 53) + (
                " In a separate topic, the city also expanded library hours and funded "
                "a river restoration project. Those decisions were adopted independently."
            ),
        ]
        expected_word_ranges = [(50, 120), (280, 320), (950, 1050), (1000, 1100)]
        for text, word_range in zip(texts, expected_word_ranges):
            with self.subTest(word_count=len(text.split())):
                self.assertGreaterEqual(len(text.split()), word_range[0])
                self.assertLessEqual(len(text.split()), word_range[1])
                messages = build_summary_messages(text, "short")
                self.assertEqual(messages[0]["role"], "system")
                self.assertIn(text, messages[1]["content"])
                self.assertIn("entire source", messages[0]["content"])

    def test_takeaways_prompt_requires_source_support_and_no_repetition(self):
        messages = build_summary_messages("Source passage.", "takeaways")
        instructions = messages[0]["content"].lower()
        self.assertIn("explicitly supported", instructions)
        self.assertIn("do not repeat ideas", instructions)


class SummaryInputTests(unittest.TestCase):
    def test_rejects_empty_or_too_short_input(self):
        for value in ("", "    ", "only four words here"):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    validate_summary_input(value)

    def test_rejects_non_text_input(self):
        with self.assertRaisesRegex(ValueError, "must be text"):
            validate_summary_input(None)

    def test_accepts_long_input_without_truncating_it(self):
        text = " ".join(["A complete source sentence describes the issue and its impact."] * 100)
        self.assertEqual(validate_summary_input(text), text)

    def test_rejects_input_over_limit(self):
        with self.assertRaisesRegex(ValueError, "under"):
            validate_summary_input("word " * 10_001, max_chars=50_000)


class AIResponseTests(unittest.TestCase):
    def test_parses_valid_json(self):
        response = {
            "candidates": [{
                "finishReason": "STOP",
                "content": {"parts": [{"text": '{"short":"A complete summary."}'}]},
            }]
        }
        self.assertEqual(parse_gemini_response(response), {"short": "A complete summary."})

    def test_rejects_truncated_completion(self):
        with self.assertRaisesRegex(ValueError, "cut off"):
            parse_gemini_response({
                "candidates": [{
                    "finishReason": "MAX_TOKENS",
                    "content": {"parts": [{"text": '{"short":"unfinished'}]},
                }]
            })

    def test_rejects_invalid_json_and_empty_response(self):
        with self.assertRaisesRegex(ValueError, "invalid JSON"):
            parse_gemini_response({
                "candidates": [{
                    "finishReason": "STOP",
                    "content": {"parts": [{"text": "not json"}]},
                }]
            })
        with self.assertRaisesRegex(ValueError, "empty response"):
            parse_gemini_response({"candidates": []})

    def test_builds_gemini_json_request_with_full_source(self):
        source = "The complete input has many details and must remain untruncated."
        request = build_gemini_request([
            {"role": "system", "content": "Summarize faithfully."},
            {"role": "user", "content": source},
        ])
        self.assertEqual(request["systemInstruction"]["parts"][0]["text"], "Summarize faithfully.")
        self.assertEqual(request["contents"][0]["parts"][0]["text"], source)
        self.assertEqual(request["generationConfig"]["responseMimeType"], "application/json")
        self.assertEqual(request["generationConfig"]["maxOutputTokens"], 3500)

    def test_free_tier_limit_has_explicit_no_fallback_message(self):
        message = gemini_error_message(429, {"error": {"message": "RESOURCE_EXHAUSTED"}})
        self.assertIn("free-tier", message)
        self.assertIn("will not switch", message)

    def test_api_request_uses_fixed_model_endpoint_and_api_key_header(self):
        body = {
            "candidates": [{
                "finishReason": "STOP",
                "content": {"parts": [{"text": '{"short":"A complete summary."}'}]},
            }]
        }
        post = Mock(return_value=Mock(
            status_code=200,
            ok=True,
            json=Mock(return_value=body),
        ))
        result = request_gemini_json(
            "test-key",
            "gemini-3.6-flash",
            {"contents": []},
            post_request=post,
        )
        self.assertEqual(result["short"], "A complete summary.")
        args, kwargs = post.call_args
        self.assertEqual(args[0], "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.6-flash:generateContent")
        self.assertEqual(kwargs["headers"]["x-goog-api-key"], "test-key")
        self.assertEqual(post.call_count, 1)

    def test_quota_error_does_not_retry_or_switch_provider(self):
        post = Mock(return_value=Mock(
            status_code=429,
            ok=False,
            json=Mock(return_value={"error": {"message": "RESOURCE_EXHAUSTED"}}),
        ))
        with self.assertRaisesRegex(RuntimeError, "will not switch"):
            request_gemini_json("test-key", "gemini-3.6-flash", {}, post_request=post)
        self.assertEqual(post.call_count, 1)

    def test_network_timeout_is_reported(self):
        post = Mock(side_effect=requests.Timeout)
        with self.assertRaisesRegex(RuntimeError, "timed out"):
            request_gemini_json("test-key", "gemini-3.6-flash", {}, post_request=post)
        self.assertEqual(post.call_count, 1)


class PlagiarismValidationTests(unittest.TestCase):
    def test_clamps_no_score_but_rejects_out_of_range(self):
        base = {
            "ai_likelihood_score": 120,
            "explanation": "Test",
            "flagged_phrases": [],
        }
        with self.assertRaises(ValueError):
            validate_plagiarism_result(base)

    def test_normalizes_valid_score_and_phrases(self):
        result = {
            "ai_likelihood_score": 42.8,
            "explanation": "Mixed wording",
            "flagged_phrases": [{"phrase": "in conclusion", "reason": "Generic"}],
        }
        validated = validate_plagiarism_result(result)
        self.assertEqual(validated["ai_likelihood_score"], 42)
        self.assertEqual(validated["flagged_phrases"][0]["phrase"], "in conclusion")

    def test_rejects_non_numeric_score(self):
        with self.assertRaises(ValueError):
            validate_plagiarism_result({
                "ai_likelihood_score": "high",
                "explanation": "Test",
                "flagged_phrases": [],
            })


class SummaryStatsTests(unittest.TestCase):
    def test_counts_selected_bullet_summary_and_calculates_metrics(self):
        stats = compute_summary_stats(
            {
                "short": "This ignored summary is longer.",
                "bullets": ["one two", "three"],
                "takeaways": ["also ignored"],
            },
            "one two three four five",
            "bullets",
        )
        self.assertEqual(stats["summary_words"], 3)
        self.assertEqual(stats["original_words"], 5)
        self.assertEqual(stats["compression"], 40)
        self.assertEqual(stats["original_characters"], len("one two three four five"))
        self.assertEqual(stats["summary_characters"], len("one two\nthree"))
        self.assertEqual(stats["original_reading_minutes"], 5 / 200)
        self.assertAlmostEqual(stats["time_saved_minutes"], 2 / 200)

    def test_empty_original_text_has_zero_safe_metrics(self):
        stats = compute_summary_stats({"short": ""}, "")
        self.assertEqual(stats["original_words"], 0)
        self.assertEqual(stats["compression"], 0)
        self.assertEqual(stats["time_saved_minutes"], 0)


if __name__ == "__main__":
    unittest.main()
