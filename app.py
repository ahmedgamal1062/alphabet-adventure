import json
import os
from pathlib import Path

from flask import Flask, abort, render_template


app = Flask(__name__)
PAGE_SIZE = 100
SIGHT_WORDS_PATH = Path(__file__).parent / "data" / "sight_words.json"
SIGHT_WORD_ICONS = ["📚", "🌈", "🦋", "⭐", "🐝", "☀️", "🌻", "🎈", "🐳", "🪁"]
app.config.update(
    SECRET_KEY=os.environ.get("FLASK_SECRET_KEY"),
    SESSION_COOKIE_SECURE=True,
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
)


@app.after_request
def add_security_headers(response):
    response.headers.setdefault(
        "Content-Security-Policy",
        "default-src 'self'; base-uri 'self'; object-src 'none'; "
        "frame-ancestors 'none'; form-action 'self'; script-src 'self'; "
        "style-src 'self'; img-src 'self' data:; connect-src 'self'",
    )
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    response.headers.setdefault("Cross-Origin-Opener-Policy", "same-origin")
    response.headers.setdefault("Cross-Origin-Resource-Policy", "same-origin")
    response.headers.setdefault(
        "Permissions-Policy",
        "camera=(), geolocation=(), microphone=()",
    )
    return response


LETTERS = [
    ("A", "Apple", "🍎", "a bright red apple"),
    ("B", "Bear", "🐻", "a friendly brown bear"),
    ("C", "Cat", "🐱", "a smiling orange cat"),
    ("D", "Dog", "🐶", "a playful puppy"),
    ("E", "Elephant", "🐘", "a gentle elephant"),
    ("F", "Fish", "🐟", "a colorful fish"),
    ("G", "Grapes", "🍇", "a bunch of purple grapes"),
    ("H", "House", "🏠", "a cozy house"),
    ("I", "Ice cream", "🍦", "a sweet ice cream cone"),
    ("J", "Jellyfish", "🪼", "a floating jellyfish"),
    ("K", "Kite", "🪁", "a kite flying in the wind"),
    ("L", "Lion", "🦁", "a friendly lion"),
    ("M", "Moon", "🌙", "a glowing moon"),
    ("N", "Nest", "🪺", "a bird nest"),
    ("O", "Octopus", "🐙", "a happy octopus"),
    ("P", "Panda", "🐼", "a cute panda"),
    ("Q", "Queen", "👑", "a shiny queen crown"),
    ("R", "Rainbow", "🌈", "a colorful rainbow"),
    ("S", "Sun", "☀️", "a smiling sun"),
    ("T", "Tiger", "🐯", "a striped tiger"),
    ("U", "Umbrella", "☂️", "a bright umbrella"),
    ("V", "Violin", "🎻", "a wooden violin"),
    ("W", "Whale", "🐳", "a blue whale"),
    ("X", "Xylophone", "🎼", "a musical xylophone"),
    ("Y", "Yarn", "🧶", "a ball of soft yarn"),
    ("Z", "Zebra", "🦓", "a striped zebra"),
]


@app.route("/")
def index():
    return render_template("index.html", letters=LETTERS)


@app.route("/sight-words/")
@app.route("/sight-words/<int:page>")
def sight_words(page=1):
    with SIGHT_WORDS_PATH.open(encoding="utf-8") as words_file:
        source = json.load(words_file)

    words = [word for group in source["pages"] for word in group["words"]]
    page_count = (len(words) + PAGE_SIZE - 1) // PAGE_SIZE
    if page < 1 or page > page_count:
        abort(404)

    start = (page - 1) * PAGE_SIZE
    page_words = words[start:start + PAGE_SIZE]
    icons = ["📚", "🌈", "🦋", "⭐", "🐝", "☀️", "🌻", "🎈", "🐳", "🪁"]
    cards = [
        {
            "word": word,
            "icon": icons[(start + index) % len(icons)],
            "description": f"Look for “{word}” when you read a story.",
        }
        for index, word in enumerate(page_words)
    ]
    return render_template(
        "sight_words.html",
        cards=cards,
        current_page=page,
        page_count=page_count,
        previous_page=page - 1 if page > 1 else None,
        next_page=page + 1 if page < page_count else None,
        total_words=len(words),
    )


if __name__ == "__main__":
    app.run(debug=False)
