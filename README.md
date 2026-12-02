# discord-history-export

Export authorized Discord history to verified HTML and JSON archives in a private Git companion.

[![Claude Code Skill](https://img.shields.io/badge/Claude%20Code-Skill-orange?style=flat)](https://docs.anthropic.com/en/docs/claude-code)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![DiscordChatExporter](https://img.shields.io/badge/Engine-DiscordChatExporter-green?style=flat)](https://github.com/Tyrrrz/DiscordChatExporter)
[![Built with skill-smith](https://img.shields.io/badge/Built%20with-skill--smith-blueviolet?style=flat)](https://github.com/DaizeDong/skill-smith)

## What It Is and Isn't

A Claude Code skill that drives [DiscordChatExporter](https://github.com/Tyrrrz/DiscordChatExporter) for one authorized guild or channel, with optional ISO date limits and downloaded media. Guild exports include threads. It exports HTML and JSON, keeps Discord IDs as identity, validates local media links and writes a checksummed manifest per run. Retries go into new attempts and never overwrite earlier ones. A positional organizer also files existing raw exports by channel ID.

It is a one-shot archive helper. It does not monitor continuously, reach beyond the bot's permissions, or export personal account data or group DMs; use Discord's official **Request my Data** for those. It never stages, commits or pushes archives.

Every step is in [SKILL.md](skills/discord-history-export/SKILL.md); why it behaves this way is in [PHILOSOPHY.md](PHILOSOPHY.md).

## Install

Install the plugin through your plugin manager, or clone the repository:

```bash
git clone https://github.com/DaizeDong/discord-history-export.git
pip install -e "$(git config --get fleet.guards)"
git config core.hooksPath .githooks
```

`fleet.guards` names the local fleet-guards checkout; the helper resolves its private companion through the `fleet_guards` package and fails without it. You also need Python 3.10+, Git and a supported [DiscordChatExporter CLI release](https://github.com/Tyrrrz/DiscordChatExporter/releases); the helper probes it but never downloads one. Point `DISCORD_HISTORY_EXPORT_DATA_DIR` at `<companion>/data` in a separate PRIVATE repository, and keep the bot credential in a local environment variable or owner-only file, passed as `env:NAME` or `file:/abs/path`. The companion layout is declared in [storage.contract.json](storage.contract.json); [DATA.md](DATA.md) walks through creating, moving and pruning it.

A plan, with synthetic values, checks the scope and destination without reading the credential or writing anything:

```powershell
python "$SkillDir/scripts/export_history.py" plan --exporter "$Exporter" --credential-ref env:DISCORD_BOT_TOKEN --run-id synthetic-demo --guild-id 700000000000000001
```

## Limitations

Nothing here proves live Discord permissions, exporter compatibility on every platform, plugin catalog activation or unattended operation. Supported exporter releases are listed in [credential transport](skills/discord-history-export/reference/credential-transport.md). Media kept as remote URLs still needs network access; use `--media` to download it. An exporter error is never treated as a successful archive.

## Documentation

- [PHILOSOPHY.md](PHILOSOPHY.md)
- [DATA.md](DATA.md)
- [ROADMAP.md](ROADMAP.md)
- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE](LICENSE) (MIT)

## Acknowledgements and Citation

Built with [skill-smith](https://github.com/DaizeDong/skill-smith) (MIT); discord-history-export keeps its own [LICENSE](LICENSE). To cite discord-history-export, use [CITATION.cff](CITATION.cff) ("Cite this repository" on GitHub).
