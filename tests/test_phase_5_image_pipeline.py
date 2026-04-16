import os
import unittest

from PIL import Image

import image_generator


class DummyResult:
    def __init__(self):
        self.images = [Image.new("RGB", (32, 32), "white")]


class DummyPipe:
    def __call__(self, **kwargs):
        self.last_kwargs = kwargs
        return DummyResult()


class ImagePipelineTests(unittest.TestCase):
    def test_device_detection_returns_supported_value(self):
        self.assertIn(image_generator._get_device(), {"cpu", "cuda", "mps"})

    def test_generate_image_saves_png_with_mock_pipeline(self):
        original_pipeline = image_generator._pipeline
        try:
            image_generator._pipeline = DummyPipe()
            filename = image_generator.generate_image("test prompt", output_dir="static/images")
            self.assertTrue(filename.endswith(".png"))
            self.assertTrue(os.path.exists(os.path.join("static", "images", filename)))
        finally:
            image_generator._pipeline = original_pipeline


if __name__ == "__main__":
    unittest.main()
