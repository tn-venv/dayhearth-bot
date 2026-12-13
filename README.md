# 📅 Special Days Discord Bot

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![discord.py 2.x](https://img.shields.io/badge/discord.py-2.x-5865F2.svg)](https://discordpy.readthedocs.io/)

A self-hosted Discord bot that posts a **daily English digest** of the days
your community actually cares about — birthdays, launch anniversaries,
community milestones — to one channel, on schedule.

If today has nothing to celebrate, the bot stays **completely silent**.

---

## 📚 Documentation

| Document                                     | For whom                          |
|----------------------------------------------|-----------------------------------|
| This README                                  | Developers — setup & architecture |
| [docs/USER_GUIDE.md](docs/USER_GUIDE.md)     | Server members & admins — commands, FAQ |
| [CONTRIBUTING.md](CONTRIBUTING.md)           | Contributors — workflow & rules   |

---

## ✨ Features

- 📆 **Daily digest** — one message per day at your chosen hour
- 🔕 **Silent by design** — no special day means no message at all
- 🎂 **Birthday-safe** — never reveals a birth year or an age
- ⚙️ **Admin-only management** — only administrators can change the calendar
- ➕ **Add days at runtime** — via slash commands, no restart needed
- 🕒 **Timezone aware** — "today" is computed in the timezone you configure
- 🧪 **Preview mode** — see exactly what would be posted, without a token
- 🔒 **No database required** — plain JSON files, trivially backed up

---

## 🖼️ Example output

```
📅 December 9 — Special Days

🎂 A Maintainer's Birthday
Happy Birthday!
Today is the birthday of the person who keeps this project alive. Thank you
for every bug report, every pull request, and every late-night fix!
```

```
📅 September 12 — Special Days

📦 Repository Creation Day
3 years since 2023!
The day this repository was created. What started as a single script has grown
---

## 🚀 Quick start

```bash
git clone https://github.com/tn-venv/dayhearth-bot.git
cd dayhearth-bot

python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r src/requirements.txt

cp src/.env.example src/.env       # Windows: copy src\.env.example src\.env
$EDITOR src/.env                   # fill in your token + channel id

python src/bot.py
```

<details>
<summary><b>Windows (PowerShell)</b></summary>

```powershell
git clone https://github.com/tn-venv/dayhearth-bot.git
cd dayhearth-bot

python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r src\requirements.txt

Copy-Item src\.env.example src\.env
notepad src\.env

python src\bot.py
```

Or simply double-click **`run.bat`**, which does the same thing and keeps the
console open when the bot stops.

</details>

---

## ⚙️ Configuration

All settings live in `src/.env` (never commit this file).

| Variable                    | Required | Default        | Description                                                     |
|-----------------------------|----------|----------------|-----------------------------------------------------------------|
| `DISCORD_TOKEN`             | ✅ yes    | —              | Bot token from the Discord Developer Portal                     |
| `CHANNEL_ID`                | ⚪ no     | `0`            | Target channel; can also be set later with `/setchannel`        |
| `TIMEZONE`                  | ⚪ no     | `Asia/Shanghai`| Timezone used to decide what "today" means                      |
| `FALLBACK_UTC_OFFSET_HOURS` | ⚪ no     | `8`            | Used only if the tz database is unavailable                      |

### Getting your token and channel id

**Bot token** — [Discord Developer Portal](https://discord.com/developers/applications)
→ *your application* → **Bot** → *Reset Token*.

**Channel id** — enable *Developer Mode* in Discord's settings
(*User Settings → Advanced*), then right-click the channel → *Copy Channel ID*.

### Required bot permissions

Give the bot these permissions in the target channel:

| Permission                | Why                                    |
|---------------------------|----------------------------------------|
| `View Channel`            | Read the channel it posts to           |
| `Send Messages`           | Post the digest                        |
| `Embed Links`             | Render the rich embed                  |
| `Use Application Commands`| Show the `/` slash commands            |

A ready-made invite URL (replace `YOUR_CLIENT_ID`):

```
https://discord.com/api/oauth2/authorize?client_id=YOUR_CLIENT_ID&permissions=274145032960&scope=bot%20applications.commands
```

> **Admins only:** the calendar-management commands require the Discord
> *Administrator* permission. Members without it will not even see those
> commands in the slash-command menu.

---

into a project used by many people around the world.
```


## 📅 Adding days to the calendar

There are two ways to add a day — edit the source file, or use a slash
command at runtime.

### Option A — edit `src/days.py`

This is the canonical place. Open `src/days.py` and append an entry to
`SPECIAL_DAYS`:

```python
SPECIAL_DAYS: list[SpecialDay] = [
    SpecialDay(
        name="A Maintainer's Birthday",      # title shown in the message
        month=6,                             # 1-12
        day=15,                              # 1-31
        description="Today is the birthday of...",  # short blurb
        emoji="🎂",
        kind="birthday",                     # see table below
        since_year=None,                     # optional start year
        link=None,                           # optional URL
    ),
]
```

### The `kind` field

`kind` picks the one-line highlight printed under the title.

| `kind`        | Generated line              | Notes                                   |
|---------------|-----------------------------|-----------------------------------------|
| `birthday`    | `Happy Birthday!`           | Never shows a year or an age            |
| `anniversary` | `3 years since 2023!`       | Needs `since_year`                      |
| `founding`    | `5 years of this community!`| Needs `since_year`                      |
| `milestone`   | `3 years since this milestone!` | Needs `since_year`                  |
| `holiday`     | *(none)*                    | Title + description only                |

> 💡 For **birthdays**, leave `since_year` as `None`. Even if you set it, the
> bot will never print it — ages and birth years stay private.

### Option B — slash commands (no restart)

| Command       | Who can use it | What it does                                            |
|---------------|----------------|---------------------------------------------------------|
| `/listdays`   | everyone      | Show every day in the calendar (⭐ marks today)          |
| `/addday`     | **admins**    | Add a day at runtime                                    |
| `/removeday`  | **admins**    | Remove a runtime-added day by its `/listdays` index     |
| `/today`      | **admins**    | Post the digest right now                               |
| `/setchannel` | **admins**    | Choose the channel to post to                           |

Runtime entries are stored in `src/data/custom_days.json` and survive
restarts. They are **merged with** the entries in `days.py` — the bot always
posts both.

> `/removeday` takes the index shown by `/listdays`. The static entries from
> `days.py` cannot be removed this way (edit the file instead); the indexes
> of runtime entries therefore start after the static ones.

---

## 🕒 Scheduling

The digest is posted **once per day** at `09:00` by default. Change it at the
top of `src/bot.py`:

```python
POST_HOUR = 9
POST_MINUTE = 0
```

The bot remembers the last posted date in `src/data/state.json`, so restarting
it will **not** post the same digest twice.

---


## 🗂️ Project structure

```
dayhearth-bot/
├── .venv/                    # virtual environment (not committed)
├── run.bat                   # Windows launcher
├── src/
│   ├── bot.py                # Discord client, scheduler, slash commands
│   ├── days.py               # ⭐ the calendar definition — edit this
│   ├── config.py             # environment configuration
│   ├── messages.py           # English message rendering
│   ├── storage.py            # JSON persistence (atomic writes)
│   ├── preview.py            # terminal preview, no token needed
│   ├── .env.example          # configuration template
│   ├── requirements.txt      # dependencies
│   └── data/                 # runtime state (not committed)
│       ├── custom_days.json  #   days added via /addday
│       └── state.json        #   target channel + last posted date
└── README.md
```

### Module responsibilities

| Module        | Responsibility                                                          |
|---------------|-------------------------------------------------------------------------|
| `days.py`     | Pure data. The `SpecialDay` dataclass and the `SPECIAL_DAYS` list. No I/O.|
| `config.py`   | Reads `.env`, exposes `DISCORD_TOKEN`, `CHANNEL_ID`, `TIMEZONE`.         |
| `messages.py` | Pure functions that turn a list of days into the English text/embed.    |
| `storage.py`  | Reads and writes JSON. Writes are atomic (temp file + replace).        |
| `bot.py`      | Wires everything together: Discord client, daily loop, slash commands.   |
| `preview.py`  | CLI entry point for previewing output without connecting to Discord.    |

The design keeps **logic** (`messages.py`, `days.py`) free of Discord
imports, which is what makes the preview mode and unit testing possible.

---

## 🧑‍💻 Development

### Preview without a token

The fastest way to check what the bot would post:

```bash
python src/preview.py              # today
python src/preview.py 2026-06-15  # a specific date
python src/preview.py --all       # the whole calendar
```

```
📅 **June 15** — Special Days

🎂 **A Maintainer's Birthday**
Happy Birthday!
Today is the birthday of the person who keeps this project alive.
```

Days without an entry print a notice instead of a message:

```
🕊️  No special days on 2026-12-13 — the bot stays silent.
```

### Local checks

```bash
python -m compileall src/          # syntax check every module
```

### Adding a new kind

1. Add the constant and register it in `KINDS` in `src/days.py`.
2. Add a branch to `messages.extra_line()`.
3. Add the choice to the `kind` parameter in the `/addday` command in
   `src/bot.py` (it is derived from `KINDS`, so this is automatic).
4. Update the tables in this README.

### Notes for contributors

- **Keep the output in English.** The bot posts in English by design, even if
  the server is not an English-speaking one.
- **Never log or post personal information.** Birth years and ages must not
  appear in any message.
- **Respect the silent mode.** If there is no matching day, return an empty
  string — do not send a placeholder message.
- **Keep `days.py` dependency-free.** It must stay importable without
  `discord.py` so the preview tool keeps working.
- Write JSON files atomically (see `storage._write_json`) so a crash cannot
  corrupt the state.

---

## ❓ Troubleshooting

| Symptom                                    | Fix                                                                 |
|--------------------------------------------|---------------------------------------------------------------------|
| `DISCORD_TOKEN is missing`                 | Create `src/.env` from `src/.env.example` and fill it in.            |
| `No channel configured, cannot post.`      | Set `CHANNEL_ID` in `.env` or run `/setchannel` in the target channel.|
| `Channel ... not found.`                   | The bot is not in the server, or cannot see that channel.            |
| Slash commands do not appear               | Restart the bot (it re-syncs on startup) and check *Use Application Commands*. |
| Slash commands appear but are greyed out  | The bot lacks permission in that channel — invite it again.          |
| Nothing was posted today                   | Expected if there is no special day today. Check `python src/preview.py`. |
| Duplicate messages after a restart         | Should not happen — `state.json` tracks the last posted date.        |
| `ZoneInfoNotFoundError`                    | Install `tzdata`: `pip install tzdata`.                              |

---

## 👥 Contributing

Issues and pull requests are welcome. For larger changes, please open an
issue first to discuss the design.

---

## 📄 License

Released under the [MIT License](LICENSE).
