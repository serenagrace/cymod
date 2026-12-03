import json
from argparse import Namespace as Args
from pathlib import Path

import pytest
from cynthia.bot.bot import Bot
from cynthia.context.context import Context
from cynthia.plugins import Plugin, PluginManager, read_manifest


@pytest.fixture
def bot_factory(tmp_path, monkeypatch):
    plugin = read_manifest(Path(__file__).parents[1], Plugin("cymod", ""))
    plugins = PluginManager()
    plugins.active["cymod"] = plugin
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("DRIVE_PATH", raising=False)
    monkeypatch.setattr("cynthia.context.context.get_app_info", lambda: {})
    (tmp_path / ".env").write_text("")
    perms = tmp_path / "perms.yaml"
    perms.write_text("{}")

    def create(timeout):
        config = tmp_path / "config.yaml"
        config.write_text(
            json.dumps(
                {"bot": {"owner": "42"}, "cymod": {"insight_timeout": str(timeout)}}
            )
        )
        context = Context(Args(config=str(config), perms=str(perms)), plugins=plugins)
        return Bot(context, test_mode=True, test_guild_id=123)

    return create
