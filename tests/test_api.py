import unittest

from qwen3_korean_guard.api.server import create_app


class ApiTests(unittest.TestCase):
    def test_routes_exist(self):
        app = create_app()
        paths = {route.path for route in app.routes}
        self.assertIn("/health", paths)
        self.assertIn("/prepare", paths)


if __name__ == "__main__":
    unittest.main()
