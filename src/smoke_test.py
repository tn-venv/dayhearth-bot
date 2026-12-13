"""Smoke test — runs every slash command without connecting to Discord.

    python src/smoke_test.py

It invokes the real command callbacks with a fake interaction, so typos
(wrong attribute names, wrong discord.py API calls, ...) are caught here
instead of only showing up as an error in the Discord channel.

Exit code 0 means every command executed cleanly.
"""

from __future__ import annotations

import asyncio
import inspect
import sys

import discord

import bot
import storage


class FakeGuild:
    id = 42
    owner_id = 999


class FakeClient:
    def __init__(self) -> None:
        self.user = discord.Object(id=1581461077571539126)


class FakeUser:
    id = 111
    guild_permissions = discord.Permissions(administrator=True)

    def __str__(self) -> str:
        return "Admin#111"


class FakeTextChannel(discord.TextChannel):
    """A TextChannel that satisfies isinstance() without a real connection."""

    id = 888
    name = "announcements"


class FakeResponse:
    def __init__(self) -> None:
        self.messages: list[str] = []
        self.deferred = False
        self._done = False

    def is_done(self) -> bool:
        return self._done

    async def defer(self, **kwargs) -> None:
        self._done = True
        self.deferred = True

    async def send_message(self, content=None, **kwargs) -> None:
        if self._done:
            raise discord.InteractionResponded(None)
        self._done = True
        self.messages.append(content)


class FakeFollowup:
    def __init__(self) -> None:
        self.messages: list[str] = []

    async def send(self, content=None, **kwargs) -> None:
        self.messages.append(content)


class FakeInteraction:
    def __init__(self, perms: int = 8) -> None:
        self.user = FakeUser()
        self.guild = FakeGuild()
        self.client = FakeClient()
        self.channel = FakeTextChannel.__new__(FakeTextChannel)
        self.response = FakeResponse()
        self.followup = FakeFollowup()
        self._perms = perms

    @property
    def permissions(self) -> discord.Permissions:
        return discord.Permissions(self._perms)


async def call(command, **kwargs) -> FakeInteraction:
    """Invoke a command callback the way discord.py would."""
    interaction = FakeInteraction()
    for param in command.parameters:
        if param.name not in kwargs:
            kwargs[param.name] = param.default.value
    result = command.callback(interaction, **kwargs)
    if inspect.isawaitable(result):
        await result
    return interaction


async def main() -> int:
    b = bot.build_bot()
    commands = {c.name: c for c in b.tree.get_commands()}
    failures = 0

    print("=== invoking every command callback ===\n")

    try:
        it = await call(commands["today"])
        ok = it.response.deferred and it.followup.messages and not it.response.messages
        print(
            f"  /today      {'OK ' if ok else 'FAIL'} "
            f"(deferred={it.response.deferred}, "
            f"followup={len(it.followup.messages)}, "
            f"response={len(it.response.messages)})"
        )
        failures += 0 if ok else 1
    except Exception as exc:
        failures += 1
        print(f"  /today      FAIL: {type(exc).__name__}: {exc}")

    try:
        it = await call(
            commands["addday"],
            name="Smoke Test Day",
            month=12,
            day=25,
            description="temporary",
            emoji="🧪",
            kind="holiday",
            since_year=None,
            link=None,
        )
        print(f"  /addday     OK  ({it.response.messages})")
        custom = storage.load_custom_days()
        if custom:
            storage.remove_custom_day(len(custom) - 1)
    except Exception as exc:
        failures += 1
        print(f"  /addday     FAIL: {type(exc).__name__}: {exc}")

    try:
        it = await call(commands["removeday"], index=0)
        print(f"  /removeday  OK  ({it.response.messages})")
    except Exception as exc:
        failures += 1
        print(f"  /removeday  FAIL: {type(exc).__name__}: {exc}")

    try:
        it = await call(commands["listdays"])
        body = it.response.messages[0] if it.response.messages else ""
        print(f"  /listdays   OK  (message length={len(body)})")
    except Exception as exc:
        failures += 1
        print(f"  /listdays   FAIL: {type(exc).__name__}: {exc}")

    try:
        it = await call(commands["setchannel"], channel=None)
        print(f"  /setchannel OK  ({it.response.messages})")
    except Exception as exc:
        failures += 1
        print(f"  /setchannel FAIL: {type(exc).__name__}: {exc}")

    print()
    if failures:
        print(f"RESULT: {failures} command(s) FAILED")
        return 1
    print("RESULT: all commands executed without errors")
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
