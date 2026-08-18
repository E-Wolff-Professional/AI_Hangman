# AI Hangman

A terminal hangman game. **Grok picks the secret word** and **draws each turn** as a classroom chalkboard stick-figure. Python keeps score so win/lose is never left to the model.

After every guess, the current board (masked word, guessed letters, lives left) is sent to Grok Imagine. The picture URL is printed and opened in your browser.

## Requirements

- Python 3.12+
- [uv](https://docs.astral.sh/uv/)
- An [xAI API key](https://console.x.ai/) that can call chat **and** image generation

## Setup

1. Open this folder.
2. Create a `.env` file next to `main.py` (this file is gitignored):

   ```
   GROK_API_KEY=xai-...
   ```

3. Install dependencies:

   ```bash
   uv sync
   ```

## Play

```bash
uv run python main.py
```

- Type one letter per prompt (`a` and `A` are the same).
- You get **6 wrong guesses**.
- Correct letters fill in the blanks; repeats are rejected.
- When a round ends, type `y` to play again or anything else to quit.

Each drawing can take several seconds. `Grok is drawing the scene...` means the image API is still working, not that the game is stuck. A new browser tab opens for every successful picture.

## How it works

| Step | Who | What |
|------|-----|------|
| Word pick | `grok-4-1-fast-reasoning` | One common English word (asked for 5–10 letters; accepted if 4–12 letters) |
| Rules | `main.py` | Masked word, guessed set, wrong-guess count, win/lose |
| Picture | `grok-imagine-image-2.0` | Prompt built from that state; later turns pass the previous image URL so the same scene is edited instead of redrawn from scratch |

If Grok’s image filter blocks a drawing, the game retries once as a **fresh** classroom-style picture (no previous image). If that is blocked too, play continues with the last successful picture.

## Project files

| File | Role |
|------|------|
| `main.py` | Game loop, prompts, and xAI calls |
| `pyproject.toml` / `uv.lock` | Dependencies (`python-dotenv`, `xai-sdk` ≥ 1.6.1) |
| `.python-version` | Pin to Python 3.12 |
| `.env` | Your API key (create this locally; never commit it) |

## Troubleshooting

| What you see | What to do |
|--------------|------------|
| `GROK_API_KEY is not set` | Add the key to `.env` in this folder and run again. |
| `unexpected keyword argument 'image_url'` | Upgrade the SDK: `uv sync` (needs `xai-sdk` 1.6.1+). |
| `Image did not respect moderation rules` | Already handled: the game retries, then keeps the last picture. |
| Browser didn’t open | Copy the `Picture:` URL from the terminal. |
| Word pick or draw hangs | Wait; both are live API calls. Check that the key has image access. |

Image generation costs money per turn. A full round can be many images (one at the start, one after each guess, plus a win/lose scene).
