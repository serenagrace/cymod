import asyncio
import importlib.resources
from pathlib import Path
from types import MethodType, SimpleNamespace
from unittest.mock import AsyncMock, Mock

import discord
import pytest
from cynthia.bot.applications.tree import CommandTree
from cynthia.bot.bot import Bot
from cynthia.plugins import Plugin, PluginManager, read_manifest
from discord.ext import commands

from cymod import applications


@pytest.mark.parametrize("enabled", [False, True])
def test_cynthia_loads_commands_and_cog_only_with_cymod_enabled(enabled):
    async def run():
        plugin = read_manifest(
            Path(__file__).parents[1],
            Plugin("cymod", "https://github.com/serenagrace/cymod"),
        )
        plugins = PluginManager()
        if enabled:
            plugins.active["cymod"] = plugin
        client = commands.Bot(
            command_prefix="!", intents=discord.Intents.none(), tree_cls=CommandTree
        )
        client.plugins = plugins
        client._discover_cogs = MethodType(Bot._discover_cogs, client)
        discovered = client._discover_cogs(
            importlib.resources.files("cynthia.bot.cogs"), "cynthia.bot.cogs"
        )
        assert "cynthia.bot.cogs.bouncer" not in discovered
        client._discover_cogs = lambda *_: []
        client.dman = SimpleNamespace()
        try:
            await Bot.load_cogs(client)
            _, errors = await client.tree.load_commands()
            assert not errors
            assert not plugins.errors
            assert ("cymod.bouncer" in client.extensions) is enabled
            for name in ("insight", "greet", "test_join"):
                assert (client.tree.get_command(name) is not None) is enabled
        finally:
            await client.close()

    asyncio.run(run())


def test_insight_command_uses_the_plugin_view():
    async def run():
        user = SimpleNamespace(id=42, mention="<@42>")
        member = SimpleNamespace(id=42)
        interaction = SimpleNamespace(
            client=SimpleNamespace(
                fetch_user=AsyncMock(return_value=user),
                context=SimpleNamespace(
                    config=SimpleNamespace(
                        get=Mock(return_value="123")
                    )
                ),
            ),
            guild=SimpleNamespace(fetch_member=AsyncMock(return_value=member)),
            response=SimpleNamespace(defer=AsyncMock(), send_message=AsyncMock()),
            followup=SimpleNamespace(send=AsyncMock()),
        )
        view = object()
        original = applications.InsightView
        captured = {}

        def make_view(actual_user, actual_member, *, timeout):
            captured["timeout"] = timeout
            return view

        applications.InsightView = make_view
        try:
            await applications.insight.callback(interaction, "42")
        finally:
            applications.InsightView = original
        interaction.client.context.config.get.assert_called_once_with(
            "cymod_insight_timeout", 3600
        )
        assert captured["timeout"] == 123
        interaction.response.defer.assert_awaited_once_with(thinking=True)
        interaction.followup.send.assert_awaited_once_with(view=view)

    asyncio.run(run())


def test_test_join_dispatches_existing_member():
    async def run():
        member = SimpleNamespace(mention="<@42>")
        interaction = SimpleNamespace(
            client=SimpleNamespace(dispatch=Mock()),
            guild=SimpleNamespace(get_member=lambda _: member),
            response=SimpleNamespace(send_message=AsyncMock()),
        )
        await applications.test_join.callback(interaction, "42")
        interaction.client.dispatch.assert_called_once_with("member_join", member)
        interaction.response.send_message.assert_awaited_once()

    asyncio.run(run())
