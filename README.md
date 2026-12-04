# discord-history-export

<!-- generated:languages -->
**English** | [简体中文](README_CN.md)
<!-- /generated:languages -->

Export authorized Discord history to verified HTML and JSON archives in a private Git companion.

<!-- generated:badges -->
[![Claude Code: Skill](https://img.shields.io/badge/Claude%20Code-Skill-D97757)](https://docs.claude.com/en/docs/claude-code/skills)
[![Version: v1.2.0](https://img.shields.io/badge/Version-v1.2.0-blue)](CHANGELOG.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![Config Schema: v2](https://img.shields.io/badge/Config%20Schema-v2-informational)](CONFIG.md)
[![Engine: DiscordChatExporter](https://img.shields.io/badge/Engine-DiscordChatExporter-green)](https://github.com/Tyrrrz/DiscordChatExporter)
[![Built with: skill-smith](https://img.shields.io/badge/Built%20with-skill--smith-blueviolet)](https://github.com/DaizeDong/skill-smith)
<!-- /generated:badges -->

## What It Is and Isn't

A Claude Code skill that drives [DiscordChatExporter](https://github.com/Tyrrrz/DiscordChatExporter) for one authorized guild or channel, with optional ISO date limits and downloaded media. Guild exports include threads. It exports HTML and JSON, keeps Discord IDs as identity, validates local media links and writes a checksummed manifest per run. Retries go into new attempts and never overwrite earlier ones. An organizer also turns an export brought in from elsewhere into a verified archive filed by channel ID.

It is a one-shot archive helper. It does not monitor continuously, reach beyond the bot's permissions, or export personal account data or group DMs; use Discord's official **Request my Data** for those. It never stages, commits or pushes archives.

Every step is in [SKILL.md](skills/discord-history-export/SKILL.md); why it behaves this way is in [PHILOSOPHY.md](PHILOSOPHY.md).

## Install

<!-- generated:install -->
```text
/plugin install github:DaizeDong/discord-history-export
```
<!-- /generated:install -->

For a source checkout:

```bash
git clone https://github.com/DaizeDong/discord-history-export.git
cd discord-history-export
pip install -r requirements.txt
pip install -e "$(git config --get fleet.guards)"
git config core.hooksPath .githooks
```

`fleet.guards` names the local fleet-guards checkout; the helper resolves its private companion through the `fleet_guards` package and fails without it. You also need Python 3.10+, Git and a supported [DiscordChatExporter CLI release](https://github.com/Tyrrrz/DiscordChatExporter/releases); the helper probes it but never downloads one.

Settings, named targets and the bot token's sources live in a separate PRIVATE companion repository. Create an empty private repository, clone it, then initialize it and name your exporter:

```bash
python skills/discord-history-export/scripts/config_cli.py init --config-dir <private-clone>
python skills/discord-history-export/scripts/config_cli.py set --config-dir <private-clone> settings /exporter/path <exporter>
```

Every setting, its default and its override are in [CONFIG.md](CONFIG.md); [DATA.md](DATA.md) walks through the archive layout, moving and pruning.

A plan, with synthetic values, checks the scope and destination without reading the credential or writing anything:

```powershell
python "$SkillDir/scripts/export_history.py" plan --run-id synthetic-demo --guild-id 700000000000000001
```

## Limitations

Nothing here proves live Discord permissions, exporter compatibility on every platform, plugin catalog activation or unattended operation. Supported exporter releases are listed in [credential transport](skills/discord-history-export/reference/credential-transport.md). Media kept as remote URLs still needs network access; use `--media` to download it. An exporter error is never treated as a successful archive.

## Documentation

<!-- generated:docs -->
- [CONFIG.md](CONFIG.md)
- [DATA.md](DATA.md)
- [PHILOSOPHY.md](PHILOSOPHY.md)
- [ROADMAP.md](ROADMAP.md)
<!-- /generated:docs -->

## Acknowledgements and Citation

Built with [skill-smith](https://github.com/DaizeDong/skill-smith) (MIT); discord-history-export keeps its own [LICENSE](LICENSE). To cite discord-history-export, use [CITATION.cff](CITATION.cff) ("Cite this repository" on GitHub).

## License

MIT, see [LICENSE](LICENSE).
