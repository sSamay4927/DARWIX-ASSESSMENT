import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

import main


class ConnectivityTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(main.app)

    def test_home_page_renders_with_prompt_engine_message(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("generateForm", response.text)
        self.assertIn("cinematic", response.text)
        self.assertIn("prompt enhancement", response.text.lower())

    def test_styles_api_returns_all_presets(self):
        response = self.client.get("/api/styles")
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertIn("cinematic", payload["styles"])
        self.assertEqual(payload["default"], "cinematic")

    def test_generate_validation_error_renders_on_empty_input(self):
        response = self.client.post("/generate", data={"narrative": "   ", "style": "cinematic"})
        self.assertEqual(response.status_code, 200)
        self.assertIn("Please enter some narrative text to visualize.", response.text)

    @patch("main.generate_image", return_value="dummy.png")
    def test_generate_route_renders_storyboard_with_mocked_images(self, _mock_generate):
        response = self.client.post(
            "/generate",
            data={
                "narrative": (
                    "Acme adopted the platform. "
                    "The sales team improved efficiency. "
                    "Customers were happier."
                ),
                "style": "invalid_style",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("Your Visual Storyboard", response.text)
        self.assertIn("/static/images/dummy.png", response.text)
        self.assertIn("Keyword Fallback", response.text)
        self.assertIn("Cinematic", response.text)


if __name__ == "__main__":
    unittest.main()
