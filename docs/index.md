# 📖 User Guide

> **Looking for the technical details?** See the [main README](../README.md) —
> it covers installation, configuration and the module layout.

This guide is for **server members and administrators** who want to use the
bot day-to-day. No programming required.

---

## What does this bot do?

Once a day, the bot posts a short English summary of the days your community
is celebrating.

- 🎂 Someone's **birthday**
- 🌱 The **community's founding day**
- 📦 The **project's first commit / repository creation**
- 🚀 A **release milestone**
- 📌 Anything else you add

**If there is nothing to celebrate on a given day, the bot posts nothing.**
Your channel stays clean — no "no holidays today" messages.

---

## The commands

Type `/` in the chat box to see the list.

### `/listdays` — view the calendar

*Available to everyone.*

Shows every day the bot knows about, with a ⭐ next to the ones happening
today.

```
📋 Special days (4 total)
⭐ 0 — 🎂 The Maintainer's Birthday — December 9
• 1 — 🌱 Community Creation Day — October 18
• 2 — 📦 Repository Creation Day — September 12
• 3 — 🚀 First Release — September 13
```

### `/today` — post right now

*Administrators only.*

Normally the bot posts on its own schedule. Use this to send the digest
immediately — useful right after adding a new day.

### `/addday` — add a day

*Administrators only.*

```
/addday name:"Community Creation Day" month:10 day:18 \
         description:"The day our community was created." \
         emoji:🌱 kind:founding since_year:2021
```

| Parameter     | Required | What it means                                        |
|---------------|----------|------------------------------------------------------|
| `name`        | ✅       | The title shown in the message                        |
| `month`       | ✅       | Month number, 1–12                                   |
| `day`         | ✅       | Day of the month, 1–31                               |
| `description` | —        | A sentence or two of context                         |
| `emoji`       | —        | The icon next to the title (default 📌)               |
| `kind`        | —        | `birthday`, `anniversary`, `founding`, `milestone`, `holiday` |
| `since_year`  | —        | The year it started — shows a "3 years since…" line   |
| `link`        | —        | A URL to include                                     |

### `/removeday` — remove a day

*Administrators only.*

```
/removeday index:1
```

Use the index from `/listdays`. Days defined in the source file cannot be
removed this way — ask the bot's developer to edit `days.py` instead.

### `/setchannel` — change where it posts

*Administrators only.*

```
/setchannel channel:#announcements
```

Run it in the channel you want to use, or pick one explicitly.

---

## Common questions

### Can I see the age or birth year of someone's birthday?

**No, and that's on purpose.** The bot only ever prints `Happy Birthday!` for
birthdays. Years are never shown for a person.

### Why didn't the bot post today?

Either there is no special day today, or the bot already posted and hasn't
run again yet. Check with `/listdays` — a ⭐ marks today.

### Can I change the text of a message?

Yes, but it requires editing the source file and restarting the bot. Ask the
developer of the bot if you'd like a change.

### Who can change the calendar?

Only **server administrators** (members with the *Administrator* permission,
the server owner, and the bot's owner). Everyone else can look at the
calendar with `/listdays`, but cannot change it.

### Does it work in multiple servers?

The bot can be invited to several servers, but it posts to **one channel per
server**. The channel is remembered separately for each server.

### What happens if the bot restarts?

Nothing is lost and nothing is duplicated. The bot remembers the last date it
posted, so it will not send the same digest twice.

---

## Need help?

Open an issue on the project's GitHub page and describe what you expected and
what happened instead.
