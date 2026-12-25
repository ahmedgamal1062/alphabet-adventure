import json
from collections import Counter
import unittest
from pathlib import Path

from app import app

DATA_PATH = Path(__file__).parents[1] / "data" / "sight_words.json"


class SightWordsPageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with DATA_PATH.open(encoding="utf-8") as words_file:
            cls.words = [word for page in json.load(words_file)["pages"] for word in page["words"]]
        cls.page_count = (len(cls.words) + 99) // 100

    def setUp(self):
        app.config.update(TESTING=True)
        self.client = app.test_client()

    def test_dataset_has_only_the_repeated_source_word(self):
        duplicates = {word: count for word, count in Counter(self.words).items() if count > 1}
        self.assertEqual(duplicates, {"every": 2})

    def test_first_page_has_100_cards_and_next_link(self):
        response = self.client.get("/sight-words/1")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data.count(b'class="sight-word-card"'), 100)
        self.assertIn(b"Next page", response.data)
        self.assertIn(b"Page 1 of", response.data)

    def test_last_page_has_remaining_words_and_no_next_link(self):
        response = self.client.get(f"/sight-words/{self.page_count}")
        self.assertEqual(response.status_code, 200)
        expected = len(self.words) - (self.page_count - 1) * 100
        self.assertEqual(response.data.count(b'class="sight-word-card"'), expected)
        self.assertIn(b'aria-disabled="true">Next page', response.data)
        self.assertNotIn(f'href="/sight-words/{self.page_count + 1}"'.encode(), response.data)
        self.assertIn(b"Previous page", response.data)

    def test_page_out_of_range_returns_404(self):
        self.assertEqual(self.client.get("/sight-words/0").status_code, 404)
        self.assertEqual(self.client.get(f"/sight-words/{self.page_count + 1}").status_code, 404)

    def test_sound_toggle_and_read_aloud_controls_are_present(self):
        response = self.client.get("/sight-words/1")
        self.assertIn(b'id="sound-toggle"', response.data)
        self.assertIn(b'class="read-word-button"', response.data)
        script_response = self.client.get("/static/js/sight_words.js")
        try:
            self.assertIn(b"speechSynthesis", script_response.data)
        finally:
            script_response.close()

    def test_home_page_links_to_sight_words(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"/sight-words/", response.data)


if __name__ == "__main__":
    unittest.main()
