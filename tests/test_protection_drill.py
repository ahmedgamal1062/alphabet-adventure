"""Temporary branch protection exercise. Do not merge."""
import unittest

from app import app


class ProtectionDrill(unittest.TestCase):
    def test_home_page_status(self):
        response = app.test_client().get("/")
        self.assertEqual(response.status_code, 418)  # Intentionally wrong for the first run.
