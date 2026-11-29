import pytest

from template_bot.config import Settings
from template_bot.main import build_bot


def test_build_bot_loads_all_cogs(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DISCORD_TOKEN", "fake-token")
    settings = Settings.from_env()

    bot = build_bot(settings)

    assert bot.settings is settings
    # One entry per cog the rendered project actually contains: a feature that
    # is off never has its cog file rendered, so it must not be expected here.
    assert set(bot.cogs) == {
        "Utility",
        # tpl:if settings
        "GuildSettings",
        # tpl:endif
        # tpl:if admin
        "Admin",
        # tpl:endif
        # tpl:if moderation
        "Moderation",
        # tpl:endif
        # tpl:if welcome
        "Welcome",
        # tpl:endif
        # tpl:if custom_commands
        "CustomCommands",
        # tpl:endif
        # tpl:if music
        "Music",
        # tpl:endif
    }
