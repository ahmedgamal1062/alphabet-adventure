from html.parser import HTMLParser
from string import ascii_uppercase
import unittest

from app import app


class AlphabetCards(HTMLParser):
    def __init__(self):
        super().__init__()
        self.letters = []

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if "letter-card" in attributes.get("class", "").split():
            self.letters.append(attributes.get("data-letter"))


class AlphabetPageTests(unittest.TestCase):
    def test_home_shows_every_letter_once_in_order(self):
        response = app.test_client().get("/")
        self.assertEqual(response.status_code, 200)
        cards = AlphabetCards()
        cards.feed(response.get_data(as_text=True))
        cards.close()
        self.assertEqual(cards.letters, list(ascii_uppercase))
