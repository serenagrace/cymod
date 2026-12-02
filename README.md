# CyMod

[![Cynthia](https://img.shields.io/github/v/release/serenagrace/cynthia?label=Cynthia)](https://github.com/serenagrace/cynthia)
[![Tests](https://github.com/serenagrace/cymod/actions/workflows/tests.yml/badge.svg)](https://github.com/serenagrace/cymod/actions/workflows/tests.yml)

CyMod is an optional Discord member-screening and moderation plugin for
Cynthia. It requires Cynthia's API 1 plugin support and Python 3.11.

## Installation

Add CyMod to Cynthia's `plugins.toml`:

```toml
plugins = ["serenagrace/cymod"]
```

Shorthand requires Cynthia 2.0.3 or later. Merge entries into your existing
`plugins` array. Older hosts require explicitly named `[[plugins]]`
entries with full GitHub URLs.

Restart Cynthia in its non-root virtual environment to install and load the
plugin. See Cynthia's plugin guide for trust, installation, and updates.
Removing the entry disables CyMod after restart. CyLLM's separate chat safety
filter is unaffected.

## Behavior

With a `Bouncer` role on the bot, CyMod screens new members. It greets members
without suspicious signals in `general-chat`, sends insight views to
`user-insights`, and may automatically kick or ban members based on profile
signals. Review the rules and bot permissions before enabling the role.
Removing the role disables automatic screening.

The plugin supplies `/insight`, `/greet`, and `/test_join`. Discord command
permissions and Cynthia's `allowed_commands` rules still apply. Insight
buttons require the relevant Discord moderation permissions.

## Development

Install Cynthia and its test dependencies in a Python 3.11 virtual environment,
then install CyMod with `python -m pip install -e ".[dev]"`. Run offline
tests with `python -m pytest -m "not discord_live"`. Live tests use a
dedicated test bot and guild; configure their `DISCORD_TEST_*` environment
variables before explicitly selecting `-m discord_live`.

Run `env/bin/pre-commit install --install-hooks` to enable formatting checks on
commits and pushes. Activate `env` before running `bin/black.sh` to format the
project.

CyMod is licensed under GPL-3.0-or-later.
