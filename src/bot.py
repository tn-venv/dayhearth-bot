"""Special Days Discord bot.

Posts an English digest of today's special days (birthdays, community
anniversaries, repository milestones, ...) to one channel, once a day.

Run with:  python bot.py
"""

from __future__ import annotations

import asyncio
import logging
from datetime import datetime, time

import discord
from discord import app_commands
from discord.ext import commands, tasks

import config
import messages
import storage
from days import HOLIDAYS, KINDS, SPECIAL_DAYS, SpecialDay

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
log = logging.getLogger("specialdays")

# Time of day (in the configured timezone) at which the digest is posted.
POST_HOUR = 9
POST_MINUTE = 0
# How often the scheduler wakes up to check whether it is time to post.
CHECK_INTERVAL_SECONDS = 30

INTENTS = discord.Intents.default()
INTENTS.message_content = False

# --- Permissions -----------------------------------------------------------
# Commands that change the calendar or the bot settings are restricted to
# server administrators. The check happens in two places:
#   1. `default_permissions` -> Discord hides the command from everyone else.
#   2. `require_admin()`     -> a local safety net in case of a stale sync.
ADMIN_PERMS = discord.Permissions(administrator=True)


def is_bot_admin(interaction: discord.Interaction) -> bool:
    """True if the user invoking the command may configure the bot.

    The check is deliberately lenient, because the bot is meant to live in a
    single server:

    * anyone with Discord's *Administrator* permission — the same bit that
      `default_permissions` requires, so the two always agree
    * the server owner
    * the owner of the bot application

    `interaction.permissions` is the permission set Discord itself resolved for
    the invoking member (channel overwrites included), which is more reliable
    than recomputing it from the guild cache.
    """
    user = interaction.user
    client = interaction.client

    # The bot's owner can always configure it.
    if client is not None and user.id == client.user.id:
        return True

    guild = interaction.guild
    if guild is None:
        # Direct message: only the bot owner qualifies.
        return False

    # The server owner always holds every permission.
    if getattr(guild, "owner_id", None) == user.id:
        return True

    # Administrator permission, as resolved by Discord.
    if interaction.permissions.administrator:
        return True

    # Fallback for clients that do not fill in `interaction.permissions`:
    # recompute from the guild cache.
    permissions = getattr(user, "guild_permissions", None)
    return bool(permissions is not None and permissions.administrator)


async def require_admin(interaction: discord.Interaction) -> bool:
    """Guard used by the restricted commands.

    IMPORTANT: this must return True explicitly when the check passes.
    discord.py evaluates the checks with `async_all()`, which treats any
    falsy result — including `None` — as a failure.
    """
    if is_bot_admin(interaction):
        return True

    # Log enough detail to diagnose a rejection without guessing.
    user = interaction.user
    log.warning(
        "Admin check failed for %s (%s) in guild %s / channel %s — "
        "resolved permissions=%s (administrator=%s), guild owner=%s, "
        "bot owner=%s",
        user,
        user.id,
        getattr(interaction.guild, "id", None),
        getattr(interaction.channel, "id", None),
        interaction.permissions.value,
        interaction.permissions.administrator,
        getattr(interaction.guild, "owner_id", None),
        getattr(interaction.client.user, "id", None) if interaction.client else None,
    )

    await interaction.response.send_message(
        "🔒 Only server administrators can use this command.",
        ephemeral=True,
    )
    raise app_commands.CheckFailure("administrator permission required")


def all_days() -> list[SpecialDay]:
    """Every day the bot knows about.

    Combines the project's own days (`days.py`), the built-in international
    holidays and the days added at runtime with `/addday`.
    """
    return list(SPECIAL_DAYS) + list(HOLIDAYS) + storage.load_custom_days()


def target_channel_id() -> int | None:
    """Channel id to post to: the one set at runtime, else the one from .env."""
    return storage.get_state_channel_id() or (config.CHANNEL_ID or None)


def build_embed(days: list[SpecialDay], today: datetime) -> discord.Embed:
    """Rich embed version of the digest. Returns None when there is nothing
    to post (silent mode)."""
    if not days:
        return None

    embed = discord.Embed(
        title=f"📅 {messages.MONTH_NAMES[today.month - 1]} {today.day} — Special Days",
        color=discord.Color.from_str("#5865F2"),
    )
    for day in days:
        extra = messages.extra_line(day, today)
        value = day.description or ""
        if extra:
            value = f"{extra}\n{value}" if value else extra
        if day.link:
            value = f"{value}\n{day.link}" if value else day.link
        embed.add_field(
            name=f"{day.emoji} {day.name}",
            value=value or " ",
            inline=False,
        )
    return embed


class SpecialDaysBot(commands.Bot):
    """Discord client that posts the daily digest."""

    def __init__(self) -> None:
        super().__init__(command_prefix=commands.when_mentioned, intents=INTENTS)

    async def setup_hook(self) -> None:
        # Called from inside the event loop started by `bot.run()`.
        await self.tree.sync()
        log.info("Slash commands synced.")
        # The scheduler has to be started here: `asyncio.create_task` needs a
        # running event loop, which only exists once `bot.run()` has begun.
        if not self.scheduler_loop.is_running():
            self.scheduler_loop.start()

    async def on_app_command_error(
        self,
        interaction: discord.Interaction,
        error: app_commands.AppCommandError,
    ) -> None:
        """Friendly messages for the errors users can actually trigger."""
        if isinstance(error, app_commands.CheckFailure):
            # `require_admin` already replied to the interaction and logged the
            # details, so there is nothing more to send.
            log.info("Command blocked by a check: %r", error)
            return
        if isinstance(error, app_commands.MissingPermissions):
            log.warning("Missing permissions: %r", error)
            if not interaction.response.is_done():
                await interaction.response.send_message(
                    "🔒 Only server administrators can use this command.",
                    ephemeral=True,
                )
            return
        log.exception("Unhandled app command error", exc_info=error)
        if not interaction.response.is_done():
            await interaction.response.send_message(
                "❌ Something went wrong while running that command.",
                ephemeral=True,
            )

    async def on_ready(self) -> None:
        log.info("Logged in as %s (%s)", self.user, self.user.id)
        channel_id = target_channel_id()
        if not channel_id:
            log.warning(
                "No channel configured. Use /setchannel or set CHANNEL_ID in .env."
            )
        else:
            log.info("Posting to channel %s", channel_id)

    async def post_digest(self, force: bool = False) -> bool:
        """Send today's digest.

        Returns True if a message was sent. If today has no special day the
        bot stays completely silent and posts nothing at all.
        """
        tz = config.get_timezone()
        now = datetime.now(tz)
        today = now.date()

        if not force:
            last = storage.get_last_sent_date()
            if last == today:
                log.info("Already posted for %s, skipping.", today)
                return False

        day_list = messages.find_todays_days(all_days(), today)
        if not day_list:
            # Silent mode: nothing to celebrate today -> post nothing at all.
            log.info("No special days for %s — staying silent.", today)
            return False

        channel_id = target_channel_id()
        if not channel_id:
            log.warning("No channel configured, cannot post.")
            return False

        channel = self.get_channel(channel_id)
        if channel is None:
            channel = await self.fetch_channel(channel_id)
        if channel is None:
            log.error("Channel %s not found.", channel_id)
            return False

        embed = build_embed(day_list, now)
        text = messages.build_message(day_list, today)

        await channel.send(content=text if len(text) <= 2000 else None, embed=embed)
        storage.set_last_sent_date(today)
        log.info("Posted digest for %s (%d day(s)).", today, len(day_list))
        return True

    @tasks.loop(seconds=CHECK_INTERVAL_SECONDS)
    async def scheduler_loop(self) -> None:
        """Check every 30 seconds and post once the scheduled time has passed."""
        try:
            tz = config.get_timezone()
            now = datetime.now(tz)
            scheduled = datetime.combine(
                now.date(), time(POST_HOUR, POST_MINUTE), tzinfo=tz
            )
            if now >= scheduled:
                await self.post_digest()
        except asyncio.CancelledError:
            raise
        except discord.HTTPException:
            log.exception("Discord error while posting.")
        except Exception:
            log.exception("Unexpected error in the scheduler.")

    @scheduler_loop.before_loop
    async def before_scheduler_loop(self) -> None:
        """Wait until the client is connected before the loop starts."""
        await self.wait_until_ready()
        log.info(
            "Scheduler started — posting daily at %02d:%02d (%s).",
            POST_HOUR,
            POST_MINUTE,
            config.get_timezone(),
        )


def build_bot() -> SpecialDaysBot:
    bot = SpecialDaysBot()
    tree = bot.tree

    @tree.command(
        name="today",
        description="Post today's special days right now. (Admins only)",
    )
    @app_commands.default_permissions(ADMIN_PERMS)
    @app_commands.check(require_admin)
    async def today_command(interaction: discord.Interaction) -> None:
        # Defer first so Discord knows we are working on it, then deliver the
        # result with followup.send() — after a defer the initial response is
        # already closed and response.send_message() would raise.
        await interaction.response.defer(thinking=True, ephemeral=True)

        today = datetime.now(config.get_timezone()).date()
        day_list = messages.find_todays_days(all_days(), today)
        if not day_list:
            await interaction.followup.send(
                "🕊️ There are no special days today — the bot stays silent.",
                ephemeral=True,
            )
            return

        sent = await bot.post_digest(force=True)
        if sent:
            await interaction.followup.send(
                "✅ Today's digest has been posted.", ephemeral=True
            )
        else:
            await interaction.followup.send(
                "❌ Could not post. Is the channel configured? Try `/setchannel` first.",
                ephemeral=True,
            )

    @tree.command(
        name="addday",
        description="Add a special day to the calendar. (Admins only)",
    )
    @app_commands.default_permissions(ADMIN_PERMS)
    @app_commands.check(require_admin)
    @app_commands.describe(
        name="Title of the day, in English.",
        month="Month number (1-12).",
        day="Day of the month (1-31).",
        description="Short English description.",
        emoji="Emoji shown next to the title.",
        kind="Type of the day.",
        since_year="Year it started (founding / release year). Not used for birthdays.",
        link="Optional URL.",
    )
    @app_commands.choices(
        kind=[
            app_commands.Choice(name=kind.capitalize(), value=kind) for kind in KINDS
        ]
    )
    async def addday_command(
        interaction: discord.Interaction,
        name: str,
        month: int,
        day: int,
        description: str = "",
        emoji: str = "📌",
        kind: str = "anniversary",
        since_year: int | None = None,
        link: str | None = None,
    ) -> None:
        try:
            special = SpecialDay(
                name=name.strip(),
                month=month,
                day=day,
                description=description.strip(),
                emoji=emoji.strip() or "📌",
                kind=kind,
                since_year=since_year,
                link=link,
            )
        except ValueError as exc:
            await interaction.response.send_message(f"❌ Invalid input: {exc}", ephemeral=True)
            return

        storage.add_custom_day(special)
        label = f"{messages.format_date(special.month, special.day)} — {special.name}"
        await interaction.response.send_message(
            f"✅ Added **{special.name}** ({label}). "
            "It will be included in the daily digest.",
            ephemeral=True,
        )

    @tree.command(
        name="removeday",
        description="Remove a day that was added with /addday. (Admins only)",
    )
    @app_commands.default_permissions(ADMIN_PERMS)
    @app_commands.check(require_admin)
    @app_commands.describe(
        index="Index shown by /listdays. Only the runtime-added days can be "
        "removed this way."
    )
    async def removeday_command(interaction: discord.Interaction, index: int) -> None:
        custom = storage.load_custom_days()
        static_count = len(SPECIAL_DAYS) + len(HOLIDAYS)
        if not custom:
            await interaction.response.send_message(
                "❌ There are no runtime-added days to remove.", ephemeral=True
            )
            return
        # /listdays numbers the built-in days first, then the runtime ones,
        # so translate the displayed index into a custom-list index.
        custom_index = index - static_count
        if not 0 <= custom_index < len(custom):
            await interaction.response.send_message(
                f"❌ Index out of range. Runtime-added days are "
                f"`{static_count}`-{static_count + len(custom) - 1} "
                "(use `/listdays` to see them).",
                ephemeral=True,
            )
            return
        _, removed = storage.remove_custom_day(custom_index)
        if removed is None:
            await interaction.response.send_message("❌ Could not remove that day.", ephemeral=True)
            return
        await interaction.response.send_message(f"🗑️ Removed **{removed.name}**.", ephemeral=True)

    @tree.command(name="listdays", description="Show every day in the calendar.")
    async def listdays_command(interaction: discord.Interaction) -> None:
        today = datetime.now(config.get_timezone()).date()
        custom = storage.load_custom_days()
        entries = list(SPECIAL_DAYS) + list(HOLIDAYS) + custom
        builtin_count = len(SPECIAL_DAYS) + len(HOLIDAYS)

        if not entries:
            await interaction.response.send_message("The calendar is empty.", ephemeral=True)
            return

        lines = []
        for index, day in enumerate(entries):
            marker = "⭐" if messages.day_matches(day, today) else "•"
            if index < len(SPECIAL_DAYS):
                source = ""
            elif index < builtin_count:
                source = " (holiday)"
            else:
                source = " (runtime)"
            month, day_of_month = messages.actual_date(day, today.year)
            lines.append(
                f"{marker} `{index}` — {day.emoji} {day.name} — "
                f"{messages.format_date(month, day_of_month)}{source}"
            )
        body = "\n".join(lines)
        if len(body) > 1900:
            body = body[:1900] + "\n…"
        await interaction.response.send_message(
            f"📋 **Special days** ({len(entries)} total)\n{body}", ephemeral=True
        )

    @tree.command(
        name="setchannel",
        description="Choose the channel the daily digest is posted to. (Admins only)",
    )
    @app_commands.default_permissions(ADMIN_PERMS)
    @app_commands.check(require_admin)
    @app_commands.describe(channel="Target channel (defaults to the current one).")
    async def setchannel_command(
        interaction: discord.Interaction,
        channel: discord.TextChannel | None = None,
    ) -> None:
        target = channel or interaction.channel
        if not isinstance(target, discord.TextChannel):
            await interaction.response.send_message("❌ Please pick a text channel.", ephemeral=True)
            return
        storage.set_state_channel_id(target.id)
        await interaction.response.send_message(
            f"✅ The daily digest will now be posted in #{target.name}.", ephemeral=True
        )

    return bot


def main() -> None:
    if not config.DISCORD_TOKEN:
        raise SystemExit(
            "DISCORD_TOKEN is missing. Copy .env.example to .env and fill it in."
        )
    bot = build_bot()
    # The scheduler is started in `setup_hook`, which runs inside the event
    # loop created by `bot.run()`.
    bot.run(config.DISCORD_TOKEN)


if __name__ == "__main__":
    main()

