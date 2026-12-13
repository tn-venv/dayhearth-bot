# Contributing

Thanks for your interest in improving the Special Days bot! 🎉

## Before you start

- **Search existing issues** — someone may have already reported it.
- **Open an issue first** for anything larger than a bug fix, so we can agree
  on the design before you write code.

## Development setup

```bash
git clone https://github.com/tn-venv/dayhearth-bot.git
cd dayhearth-bot

python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r src/requirements.txt
cp src/.env.example src/.env
```

You do **not** need a Discord token to work on the message rendering — use
the preview tool:

```bash
python src/preview.py --all
python src/preview.py 2026-06-15
```

## Code style

- Follow the surrounding code: type hints, `from __future__ import annotations`,
  docstrings on public functions.
- Keep lines under ~88 characters where practical.
- Keep `src/days.py` and `src/messages.py` free of `discord.py` imports so the
  preview tool keeps working.
- Comment the *why*, not the *what*.

## Rules for contributors

These are not stylistic preferences — they are the behaviour the project
promises its users:

1. **The bot posts in English.** Message templates stay in English regardless
   of the server's language.
2. **No personal data in messages.** Never print birth years, ages, or other
   identifying information about a person. The `birthday` kind intentionally
   shows only `Happy Birthday!`.
3. **Silent mode is sacred.** If no day matches today, the bot must post
   nothing at all. Do not add "no special days today" placeholder messages.
4. **Never commit secrets.** `.env` is git-ignored. Only `.env.example`
   belongs in the repository, and it must contain placeholder values.
5. **State files are runtime data.** `src/data/` is git-ignored; do not force
   add it.

## Adding a new `kind`

1. Add the constant in `src/days.py` and register it in `KINDS`.
2. Add the matching branch in `messages.extra_line()`.
3. The `/addday` slash command picks up new kinds automatically, since its
   choices are derived from `KINDS`.
4. Update the `kind` table in `README.md`.

## Pull requests

1. Fork the repository and create a branch: `git checkout -b feature/my-change`
2. Make your change, with clear commit messages.
3. Verify it compiles and the preview still works:
   ```bash
   python -m compileall src/
   python src/preview.py --all
   ```
4. Open the pull request and describe **what** changed and **why**.

## Reporting bugs

Please include:

- The bot version (commit hash) and Python version
- Your OS
- The relevant console output (with the token redacted!)
- Steps to reproduce

## Code of conduct

Be respectful and constructive. Assume good faith, and help newcomers learn.
