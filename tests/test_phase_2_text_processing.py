import unittest

from text_processor import (
    enhance_prompt,
    get_prompt_engine_status,
    process_narrative,
    segment_text,
)


class TextProcessingTests(unittest.TestCase):
    def test_segment_text_handles_abbreviations(self):
        text = "Dr. Smith met Acme Inc. in the U.K. The company loved the product."
        segments = segment_text(text)
        self.assertEqual(
            segments,
            ["Dr. Smith met Acme Inc. in the U.K.", "The company loved the product."],
        )

    def test_segment_text_clause_fallback_normalizes_leading_conjunctions(self):
        text = (
            "The team adopted our AI platform, automated content creation, "
            "and celebrated improved retention."
        )
        segments = segment_text(text)
        self.assertEqual(
            segments,
            [
                "The team adopted our AI platform",
                "Automated content creation",
                "Celebrated improved retention.",
            ],
        )

    def test_prompt_engine_reports_fallback_without_ollama_cli(self):
        status = get_prompt_engine_status()
        self.assertIn("available", status)
        self.assertIn("label", status)
        self.assertIn(status["engine"], {"ollama", "fallback"})

    def test_enhance_prompt_returns_style_specific_text(self):
        prompt = enhance_prompt(
            "The sales team automated their workflow and celebrated the growth.",
            "watercolor",
        )
        self.assertIn("watercolor", prompt.lower())

    def test_process_narrative_returns_sentence_prompt_pairs(self):
        results = process_narrative(
            "Acme struggled with engagement. The team adopted our platform. Sales improved.",
            "cinematic",
        )
        self.assertEqual(len(results), 3)
        self.assertTrue(all("sentence" in item and "prompt" in item for item in results))


if __name__ == "__main__":
    unittest.main()
