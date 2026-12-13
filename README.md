# 📅 Special Days Discord Bot

A Discord bot that posts an **English** daily digest of special days to one
channel: developer birthdays, community creation day, repository creation day,
release milestones, and anything else you add.

---

## 📁 Layout

```
src\            ← ALL THE CODE LIVES HERE
├─ days.py      ⭐ the list of special days you edit
├─ bot.py       Discord client + scheduler + slash commands
├─ config.py    token / channel / timezone
├─ messages.py  builds the English text
├─ storage.py   JSON persistence
├─ preview.py   terminal preview
├─ data\        runtime state (auto-created)
└─ .env         your token (copy from .env.example)
run.bat         double-click to start the bot
```

---

## Add your days — `src/days.py` ⭐

**This is the list you edit.** Open `src/days.py` and add entries to
`SPECIAL_DAYS`:

```python
SPECIAL_DAYS: list[SpecialDay] = [
    SpecialDay(
        name="The Developer's Birthday",     # English title
        month=6,                             # 1-12
        day=15,                              # 1-31
        description="Today is the birthday of...",   # English blurb
        emoji="🎂",
        kind="birthday",                     # birthday / anniversary /
                                            # founding / milestone / holiday
        link=None,                           # optional URL
    ),
    ...
]
```

| `kind`        | Extra line that gets generated              |
|---------------|----------------------------------------------|
| `birthday`    | `Happy Birthday!`  (never shows a year/age)  |
| `anniversary` | `X years since XXXX!`                        |
| `founding`    | `X years of this community!`                 |
| `milestone`   | `X years since this milestone!`              |
| `holiday`     | *(none)*                                     |

> **Silent mode:** if there is no special day today, the bot posts **nothing
> at all** — it stays quiet and only logs the fact in the console.

### Adding days without touching code

Use the slash commands in Discord:

| Command       | Who can use it | What it does                                            |
|---------------|----------------|---------------------------------------------------------|
| `/listdays`   | everyone      | Show every day in the calendar (⭐ = today)              |
| `/addday`     | **admins**    | Add a day at runtime (stored in `data/custom_days.json`) |
| `/removeday`  | **admins**    | Remove a runtime-added day by its `/listdays` index       |
| `/today`      | **admins**    | Post the digest right now                                 |
| `/setchannel` | **admins**    | Choose the channel to post to                             |

> **Admin check:** the restricted commands use Discord's own *Administrator*
> permission, so non-admins do not even see them in the slash-command list.
> A local check in the code runs as well, so the commands stay locked even if
> the command list is out of date.
> *Admins* = members with the *Administrator* permission, the server owner,
> and the bot owner.

---

## 3. Run

Double-click **`run.bat`** in the project root, or:

```powershell
python src\bot.py
```

The bot posts **once a day at 09:00** (`POST_HOUR` / `POST_MINUTE` at the top
of `src/bot.py`). It remembers the last posted date in `src/data/state.json`,
so a restart will not double-post.

---

## 4. Preview without a token

```powershell
python src/preview.py             # today's message
python src/preview.py 2026-06-15 # a specific date
python src/preview.py --all      # the whole calendar
```

---

## 5. Files

| File           | Purpose                                                     |
|----------------|-------------------------------------------------------------|
| `days.py`      | **Your list** — edit this to add days                       |
| `config.py`    | Token / channel / timezone (reads `.env`)                    |
| `messages.py`  | Builds the English text                                     |
| `storage.py`   | JSON persistence for runtime days and bot state             |
| `bot.py`       | Discord client, scheduler and slash commands                 |
| `preview.py`   | Terminal preview                                            |
| `data/`        | Auto-generated state (git-ignored)                          |
| `.env`         | Your token (never commit this)                              |

---

## Example message

```
📅 **June 15** — Special Days

🎂 **The Developer's Birthday**
Happy Birthday!
Today is the birthday of the person who builds and maintains this project. A huge thank you for every late-night bug fix and every feature shipped!
```

Days with a start year look like this:

```
🌱 **Community Creation Day**
5 years of this community!
The day our community was created. Thanks to everyone who joined, shared ideas and made this place what it is today.
```
