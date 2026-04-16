import unittest


class EnvironmentSmokeTests(unittest.TestCase):
    def test_core_modules_import(self):
        import main  # noqa: F401
        import text_processor  # noqa: F401
        import image_generator  # noqa: F401


if __name__ == "__main__":
    unittest.main()
