import json
import unittest
from pathlib import Path

from markupsafe import escape

from app import app


class SightWordsPageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = Path(__file__).parents[1] / "data" / "sight_words.json"
        cls.cards = json.loads(path.read_text(encoding="utf-8"))

    def setUp(self):
        self.client = app.test_client()

    def test_unique_words_with_learning_content(self):
        words = {card["word"].strip().casefold() for card in self.cards}
        self.assertEqual(len(words), 997)
        self.assertEqual(len(words), len(self.cards))
        self.assertNotIn("", words)
        self.assertTrue({"hill", "everyone", "yourself", "week", "million", "park"} <= words)
        for card in self.cards:
            content = card["description"].strip()
            self.assertGreaterEqual(len(content.split()), 2, card)
            self.assertFalse(content.startswith(("Try using", "Look for “")), card)

    def test_all_pages_in_order_and_navigation(self):
        for page in range(1, 11):
            with self.subTest(page=page):
                response = self.client.get(f"/sight-words/{page}")
                self.assertEqual(response.status_code, 200)
                html = response.get_data(as_text=True)
                self.assertIn(f"Page {page} of 10", html)
                self.assertEqual(html.count('class="sight-word-card"'), 100 if page < 10 else 97)
                self.assertIn('href="#page-navigation"', html)
                self.assertIn('id="page-navigation"', html)
                for target in (page - 1, page + 1):
                    link = f'href="/sight-words/{target}"'
                    self.assertEqual(link in html, 1 <= target <= 10)
                offset = (page - 1) * 100
                for card in self.cards[offset:offset + 100]:
                    word = escape(card["word"])
                    self.assertIn(f'aria-label="Read aloud: {word}"', html)
                    self.assertIn(f'data-word="{word}" data-description="{escape(card["description"])}"', html)

    def test_invalid_pages(self):
        for suffix in ("0", "-1", "11", "abc"):
            self.assertEqual(self.client.get("/sight-words/" + suffix).status_code, 404)

    def test_entry_and_sound_controls(self):
        self.assertIn(b'href="/sight-words/"', self.client.get("/").data)
        html = self.client.get("/sight-words/").data
        self.assertIn(b'id="sound-toggle"', html)
        self.assertIn(b'/static/js/sight_words.js', html)
        self.assertEqual(html.count(b'class="read-word-button"'), 100)


if __name__ == "__main__":
    unittest.main()
