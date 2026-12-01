import asyncio
import os

import discord
import pytest
from discord.ext import commands

from cymod.insight import InsightView


@pytest.mark.discord_live
def test_live_insight_and_cog_reload():
    keys = (
        "DISCORD_TEST_BOT_TOKEN",
        "DISCORD_TEST_GUILD_ID",
        "DISCORD_TEST_USER_ID",
    )
    config = {key: os.getenv(key) for key in keys}
    missing = [key for key, value in config.items() if not value]
    if missing:
        pytest.skip(f"Set {', '.join(missing)} in the environment.")

    async def run():
        intents = discord.Intents.default()
        intents.members = True
        bot = commands.Bot(command_prefix="!", intents=intents)
        await bot.load_extension("cymod.bouncer")
        task = asyncio.create_task(bot.start(config["DISCORD_TEST_BOT_TOKEN"]))
        message = None
        try:
            await asyncio.wait_for(bot.wait_until_ready(), timeout=90)
            guild = bot.get_guild(int(config["DISCORD_TEST_GUILD_ID"]))
            assert guild is not None
            channel = discord.utils.get(guild.text_channels, name="user-insights")
            assert channel is not None
            user_id = int(config["DISCORD_TEST_USER_ID"])
            member = guild.get_member(user_id) or await guild.fetch_member(user_id)
            user = await bot.fetch_user(user_id)
            view = InsightView(user, member)
            message = await channel.send(view=view)
            view.message = message
            await bot.reload_extension("cymod.bouncer")
            assert "cymod.bouncer" in bot.extensions
        finally:
            if message is not None:
                await message.delete()
            await bot.close()
            await asyncio.gather(task, return_exceptions=True)

    asyncio.run(run())
