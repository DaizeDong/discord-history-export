# Configuration

Everything discord-history-export reads from its private companion. The schema is [config.schema.json](config.schema.json); the blocks below are generated from it, [layout.json](layout.json) and the migrations, and the prose around them covers workflows.

To upgrade a companion after a release, run `python skills/discord-history-export/scripts/config_cli.py migrate`, read the plan, then rerun it with `--apply` and commit in the companion.

Only the exporter path must be set. Everything else has a default, and a run's scope can always be given on the command line instead of through a target.

**Named Targets.** A target saves one authorized scope under a name, so a repeated export is `--target <name>` instead of an ID and dates. Create one with `config_cli.py set targets:<name> /kind guild` and `set targets:<name> /id <id>`; `--after`, `--before` and `--media` on the command line still win for that run. A run records the resolved scope in its `run.json`, so later edits to the target never change an existing run.

**The Bot Token.** Without `--credential-ref`, the token comes from the `discord_token` secret: the `DISCORD_BOT_TOKEN` environment variable, else the `DISCORD_BOT_TOKEN=` line of the companion's `secrets/secrets.env`, which the companion's `.gitignore` keeps out of history. Plan and completed replay never read it, and `doctor` reports only which source is present.

## First Setup

<!-- generated:config-setup -->
Discovery: `--config-dir`, then `DISCORD_HISTORY_EXPORT_CONFIG`, then a proven sibling `discord-history-export-config`; `DISCORD_HISTORY_EXPORT_DATA_DIR` is retired and refused.

```bash
python skills/discord-history-export/scripts/config_cli.py init --config-dir <private-clone>
python skills/discord-history-export/scripts/config_cli.py set settings /exporter/path <value>
python skills/discord-history-export/scripts/config_cli.py doctor
```
<!-- /generated:config-setup -->

## Documents

<!-- generated:config-documents -->
| Document | Path | Shape | Activity |
|---|---|---|---|
| `settings` | `config/settings.json` | single | always active |
| `targets` | `config/targets/*.json` | collection, one file per item | always active |
<!-- /generated:config-documents -->

## Fields

<!-- generated:config-fields -->
### `settings`

| Pointer | Type | Default | Scope | Override | Description |
|---|---|---|---|---|---|
| `/exporter` | group | always active | | | The local DiscordChatExporter CLI. |
| `/exporter/path` | string | required | per-machine | `--exporter` | The DiscordChatExporter CLI executable, as an absolute path or a command on PATH; it is frozen into each run's run.json. Path: external. |
| `/exporter/parallel` | integer | `4` | per-machine |  | Channels the exporter downloads at once (its --parallel option). |
| `/exporter/timeout_seconds` | integer | `3600` | per-machine |  | Seconds one exporter call may run before the attempt stops as partial or failed. |
| `/export` | group | always active | | | Defaults for every export. |
| `/export/media` | boolean | `false` | shared | `--media` | Download attachments, avatars and embeds next to the archive instead of keeping remote URLs. |

- `/exporter/path`: The helper probes this executable's version and help before reading the credential, and never downloads or installs one. A completed run replayed with a different path is refused, so moving the executable means new exports use a new run ID. Synthetic example: `"/opt/dce/DiscordChatExporter.Cli"`.
- `/export/media`: A target's own media value wins over this default; passing --media turns media on for that run whatever the files say.

### `targets`

Each file `config/targets/*.json` is one item; the file name is its key.

| Pointer | Type | Default | Scope | Override | Description |
|---|---|---|---|---|---|
| `/kind` | string: `"guild"`, `"channel"` | required | shared |  | Whether id names a whole guild (threads included) or one channel. |
| `/id` | string | required | shared |  | The numeric Discord guild or channel ID the bot is authorized to read. |
| `/after` | string or null | `null` | shared |  | ISO date or timestamp; only later messages are exported. Null means from the start. --after overrides it. |
| `/before` | string or null | `null` | shared |  | ISO date or timestamp; only earlier messages are exported. Null means up to now. --before overrides it. |
| `/media` | boolean or null | `null` | shared |  | Media download for this target. Null follows settings /export/media. |

- `/kind`: Synthetic example: `"guild"`.
- `/id`: Synthetic example: `"700000000000000001"`.
- `/after`: Synthetic example: `"2026-01-01"`.
<!-- /generated:config-fields -->

## Assets

<!-- generated:config-assets -->
No assets are declared.
<!-- /generated:config-assets -->

## Secrets

<!-- generated:config-secrets -->
Resolved only inside a run, first present source first; never printed.

| Secret | Sources in Order | Description |
|---|---|---|
| `discord_token` | `env:DISCORD_BOT_TOKEN`, `node:bot-token#DISCORD_BOT_TOKEN` | The authorized bot token, used when export_history.py runs without --credential-ref |
<!-- /generated:config-secrets -->

## Environment

<!-- generated:config-env -->
No runtime variables beyond the field overrides above.
<!-- /generated:config-env -->

## Versions

<!-- generated:config-versions -->
- Schema 1 (transform): Adopt config.schema.json: settings and named targets under config/, the bot token as the discord_token secret, and secrets/ kept out of history; existing runs are untouched.
- Schema 2 (layout): Adopt layout.json: runs stay in data/runs; raw imports move from data/raw to data/imports with everything in each import folder, including its INDEX.organized.md folder map, and organized archives from data/organized to data/archives; secrets/README.md and data/.gitkeep go, since the generated README lists every node.
<!-- /generated:config-versions -->
