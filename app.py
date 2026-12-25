import json
import os
from pathlib import Path

from flask import Flask, abort, render_template


app = Flask(__name__)
PAGE_SIZE = 100
SIGHT_WORDS_PATH = Path(__file__).parent / "data" / "sight_words.json"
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
    descriptions = {
        "a": "Used before one person or thing.",
        "about": "On the subject of something.",
        "above": "In a higher place.",
        "after": "Later than something else.",
        "again": "One more time.",
        "air": "The invisible gas we breathe.",
        "animal": "A living creature, such as a dog or bird.",
        "apple": "A round fruit that can be red, green, or yellow.",
        "around": "On every side or in a nearby place.",
        "away": "At a different place.",
        "back": "The part behind you, or a return to a place.",
        "because": "Used to explain why something happened.",
        "before": "Earlier than something else.",
        "between": "In the space separating two things.",
        "big": "Large in size.",
        "bird": "An animal with feathers and wings.",
        "book": "Pages with words or pictures to read.",
        "boy": "A male child.",
        "bring": "To carry something with you.",
        "built": "Made by putting parts together.",
        "can": "Able to do something.",
        "car": "A vehicle that carries people on roads.",
        "city": "A large town where many people live.",
        "come": "To move toward someone or somewhere.",
        "day": "The time when it is light outside.",
        "did": "The past form of “do.”",
        "dog": "A friendly animal that can be a pet.",
        "down": "Toward a lower place.",
        "each": "Every one in a group, one at a time.",
        "eat": "To take food into your body.",
        "even": "Used to show something surprising or included.",
        "family": "People who are related or care for one another.",
        "far": "A long distance away.",
        "find": "To discover where something is.",
        "fish": "An animal that lives and swims in water.",
        "food": "What people and animals eat.",
        "friend": "Someone you like and care about.",
        "from": "Shows where someone or something started.",
        "give": "To let someone have something.",
        "go": "To move or travel somewhere.",
        "good": "Nice, helpful, or pleasing.",
        "great": "Very good or very big.",
        "green": "The color of grass and many leaves.",
        "had": "Owned or held something in the past.",
        "help": "To make something easier for someone.",
        "here": "In this place.",
        "home": "The place where you live.",
        "house": "A building where people live.",
        "into": "Moving from outside to inside.",
        "jump": "To push yourself up from the ground.",
        "know": "To understand or have learned something.",
        "land": "The solid ground, not the sea.",
        "large": "Big in size.",
        "learn": "To get knowledge or a new skill.",
        "left": "The side opposite your right.",
        "little": "Small in size or amount.",
        "live": "To be alive or have your home somewhere.",
        "look": "To use your eyes to see something.",
        "make": "To create or build something.",
        "many": "A large number of things.",
        "me": "The person speaking about themself.",
        "move": "To change place or position.",
        "near": "Not far away.",
        "new": "Made or seen for the first time.",
        "night": "The dark time after the sun sets.",
        "off": "Away from a place or not switched on.",
        "old": "Having existed for a long time.",
        "on": "Touching or supported by a surface.",
        "one": "The number 1.",
        "open": "Not closed.",
        "out": "Away from the inside.",
        "over": "Above or across something.",
        "play": "To have fun or take part in a game.",
        "read": "To look at words and understand them.",
        "right": "The side opposite your left, or correct.",
        "run": "To move quickly on your feet.",
        "see": "To notice something with your eyes.",
        "small": "Little in size.",
        "some": "An amount or number that is not exact.",
        "sound": "Something you can hear.",
        "stand": "To be upright on your feet.",
        "take": "To carry or move something with you.",
        "tell": "To give someone information using words.",
        "think": "To use your mind to have an idea.",
        "through": "From one side to the other.",
        "time": "When something happens or how long it lasts.",
        "under": "Below something.",
        "up": "Toward a higher place.",
        "use": "To do something with an object or idea.",
        "walk": "To move on your feet at a regular pace.",
        "water": "The clear liquid people and animals drink.",
        "way": "A path or method for doing something.",
        "we": "The speaker and one or more other people.",
        "work": "To do a task or job.",
        "write": "To make words with a pen or keyboard.",
        "you": "The person or people being spoken to.",
    }
    cards = [
        {
            "word": word,
            "description": descriptions.get(
                word.lower(),
                f'Try using “{word}” in a sentence of your own.',
            ),
        }
        for word in page_words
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
