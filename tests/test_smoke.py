import unittest

from app import app


class HeroicNetworkSmokeTests(unittest.TestCase):
    def setUp(self):
        app.config.update(TESTING=True)
        self.client = app.test_client()

    def test_health_endpoint(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["status"], "ok")

    def test_home_page_loads(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Heroic", response.data)

    def test_marketplace_page_loads(self):
        response = self.client.get("/marketplace")
        self.assertEqual(response.status_code, 200)


if __name__ == "__main__":
    unittest.main()
