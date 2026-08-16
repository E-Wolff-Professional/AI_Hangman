from dotenv import load_dotenv
import os
import re
import webbrowser

from xai_sdk import Client
from xai_sdk.chat import system, user

MAX_WRONG_GUESSES = 6
WORD_PATTERN = re.compile(r"[a-z]{4,12}")
IMAGE_MODEL = "grok-imagine-image-2.0"

HANGMAN_DRAWING = [
    "a classroom chalkboard with an empty wooden puzzle frame: two posts and a top bar, no stick figure yet",
    "the same chalkboard puzzle with one chalk circle (a head) under the top bar",
    "the chalkboard puzzle with a chalk circle head and a vertical chalk line for a torso",
    "the chalkboard puzzle with head, torso, and a left-arm chalk line",
    "the chalkboard puzzle with head, torso, and both arm chalk lines",
    "the chalkboard puzzle with head, torso, both arms, and a left-leg chalk line",
    "the chalkboard puzzle with a complete six-line stick figure: head, torso, two arms, two legs",
]


def get_client() -> Client:
    load_dotenv(override=True)
    api_key = os.getenv("GROK_API_KEY")
    if not api_key:
        raise SystemExit("GROK_API_KEY is not set. Add it to a .env file in this folder.")
    return Client(api_key=api_key)


def pick_word(client: Client) -> str:
    chat = client.chat.create(
        model="grok-4-1-fast-reasoning",
        messages=[
            system(
                "You pick secret hangman words. Reply with exactly one common "
                "English dictionary word in lowercase letters only. No punctuation, "
                "no quotes, and no explanation."
            ),
            user("Pick a random hangman word between 5 and 10 letters."),
        ],
    )
    raw = chat.sample().content.strip().lower()
    match = WORD_PATTERN.search(raw)
    if not match:
        raise SystemExit(f"Could not parse a word from the model: {raw!r}")
    return match.group(0)


def masked_word(secret: str, guessed: set[str]) -> str:
    return " ".join(letter if letter in guessed else "_" for letter in secret)


def scene_prompt(
    wrong: int,
    masked: str,
    guessed: set[str],
    outcome: str,
    secret: str,
) -> str:
    guessed_text = " ".join(sorted(guessed)) if guessed else "none yet"
    drawing = HANGMAN_DRAWING[wrong]

    if outcome == "won":
        ending = (
            f"The player won this classroom word game. Bright, cheerful kids-game art. "
            f"The completed word '{secret}' is clearly written on the chalkboard. "
            "Do not add extra stick-figure lines."
        )
    elif outcome == "lost":
        ending = (
            "The player lost this classroom word game. Keep it cartoonish and harmless. "
            f"The secret word '{secret}' is clearly written on the chalkboard."
        )
    else:
        ending = (
            "The game is still in progress. Do not reveal the secret word. "
            "Show only the revealed letters and blanks."
        )

    return (
        "Wholesome children's classroom word-game illustration, PG, no violence. "
        "Chalk drawing on a school chalkboard, cute and readable, single scene. "
        "This is a stick-figure puzzle from a kids' spelling game, not a real person "
        "and not an execution. No noose, no rope around a neck, no harm. "
        f"Draw: {drawing}. "
        f"Under the puzzle frame, show the current word as large letter tiles: {masked}. "
        f"Show guessed letters off to the side: {guessed_text}. "
        f"Wrong guesses so far: {wrong} of {MAX_WRONG_GUESSES}. "
        f"{ending} "
        "Keep the same chalkboard, art style, and layout if editing a previous image. "
        "Only update the stick-figure lines, letter tiles, and mood to match this state."
    )


def sample_image(client: Client, prompt: str, previous_url: str | None):
    if previous_url:
        return client.image.sample(
            prompt=prompt,
            model=IMAGE_MODEL,
            image_format="url",
            image_url=previous_url,
        )
    return client.image.sample(
        prompt=prompt,
        model=IMAGE_MODEL,
        image_format="url",
    )


def draw_scene(client: Client, prompt: str, previous_url: str | None) -> str | None:
    print("Grok is drawing the scene...")
    response = sample_image(client, prompt, previous_url)
    if not response.respect_moderation:
        print("That drawing was blocked. Trying a fresh classroom-style picture...")
        response = sample_image(client, prompt, None)
    if not response.respect_moderation:
        print("Could not draw this turn. The game continues with the last picture.")
        return previous_url
    print(f"Picture: {response.url}")
    webbrowser.open(response.url)
    return response.url


def read_letter(guessed: set[str]) -> str:
    while True:
        letter = input("Enter a letter: ").strip().lower()
        if len(letter) != 1 or not letter.isalpha():
            print("Please enter a single letter.")
            continue
        if letter in guessed:
            print(f"You already guessed '{letter}'.")
            continue
        return letter


def current_outcome(secret: str, guessed: set[str], wrong: int) -> str:
    if all(letter in guessed for letter in secret):
        return "won"
    if wrong >= MAX_WRONG_GUESSES:
        return "lost"
    return "playing"


def play_round(client: Client) -> None:
    print("\nGrok is picking a word...")
    secret = pick_word(client)
    guessed: set[str] = set()
    wrong = 0
    previous_url: str | None = None

    print("Word picked. Start guessing!\n")

    while True:
        masked = masked_word(secret, guessed)
        outcome = current_outcome(secret, guessed, wrong)
        prompt = scene_prompt(wrong, masked, guessed, outcome, secret)
        previous_url = draw_scene(client, prompt, previous_url)

        print(masked)
        if guessed:
            print("Guessed:", " ".join(sorted(guessed)))
        print(f"Wrong guesses left: {MAX_WRONG_GUESSES - wrong}")

        if outcome == "won":
            print(f"\nYou won! The word was {secret}.")
            return
        if outcome == "lost":
            print(f"\nYou lost. The word was {secret}.")
            return

        letter = read_letter(guessed)
        guessed.add(letter)
        if letter in secret:
            print(f"Yes, '{letter}' is in the word.")
        else:
            wrong += 1
            print(f"No, '{letter}' is not in the word.")


def main() -> None:
    client = get_client()
    print("AI Hangman")
    while True:
        play_round(client)
        again = input("Play again? (y/n): ").strip().lower()
        if again not in {"y", "yes"}:
            print("Goodbye!")
            return


if __name__ == "__main__":
    main()
