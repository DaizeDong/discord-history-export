---
name: discord-history-export
description: "Export authorized Discord guild or channel history to verified HTML and JSON in private storage. Use for Discord history export, chat archives, or 导出 Discord 历史."
---

# Discord History Export

Use an authorized bot credential for a server the user administers or whose administrator has granted that bot access. For personal account data or Group DMs, use Discord's official Request my Data route. Only export the scope the user has authorized.

## Invariants

The reason and rejected alternative for each rule are in [PHILOSOPHY.md](../../PHILOSOPHY.md).

- DiscordChatExporter (DCE) owns the network export; this skill owns the local handoff. Keep authorization narrow, credentials local and completeness inspectable.
- IDs define identity, names only help navigation. Preserve the exporter's ID folders, filenames and source bytes through organization so repeated titles stay separate and relative media links keep working.
- An exit code is one piece of evidence. Completion also needs the requested formats, matching channel ID sets, valid local links and byte-level receipts. A failure keeps its artifacts and an actionable status; retries preserve earlier attempts.
- Real archives and run history live only in a separate PRIVATE Git companion. Nothing real is written into this checkout.

## Local Setup

The helper requires the `fleet_guards` package installed from the local fleet-guards checkout (`pip install -e "$(git config --get fleet.guards)"`), `jsonschema>=4.17`, Python 3.10+, Git and an existing DCE CLI executable. Read [CONFIG.md](../../CONFIG.md) before setting up a companion, naming a target or choosing where the token comes from; `scripts/config_cli.py doctor` reports what is still missing. Read [reference/credential-transport.md](reference/credential-transport.md) for supported exporter evidence. Do not download or install an exporter as part of an export request without the user's authorization.

Resolve the installed skill directory before invoking `scripts/export_history.py`. Paths in commands must be absolute when running from an unrelated current directory. The helper discovers the canonical source tree itself, including through an installed alias.

Credentials are local references only. Without `--credential-ref`, the token is the `discord_token` secret declared in [CONFIG.md](../../CONFIG.md#secrets) (an environment variable, or a key in the companion's ignored `secrets/secrets.env`); `--credential-ref env:VARIABLE_NAME` or `file:ABSOLUTE_PATH` selects another. Never ask the user to paste a credential into a conversation. The helper reads the reference only for execution and passes the value via the exporter's child `DISCORD_TOKEN` environment; it never builds a token flag, never echoes raw failure output and removes the credential from saved channel listings. No browser credential extraction is part of this workflow.

## Private Storage

Everything real lives in a separate PRIVATE Git companion. The helper finds it from `--config-dir`, then `DISCORD_HISTORY_EXPORT_CONFIG`, then a proven `discord-history-export-config` sibling, and fails without falling back. [layout.json](../../layout.json) is the companion's tree: code asks `fleet_guards.runtime.layout` for an address such as `runs` or `archives`, and the tree decides the path. `DISCORD_HISTORY_EXPORT_DATA_DIR` is retired; point `DISCORD_HISTORY_EXPORT_CONFIG` at the companion root instead.

Destinations are checked by path only, with no Git, SSH, `gh` or network command:

- The companion is the root of its own Git worktree (normal and linked worktrees work). It must not contain, or sit inside, this checkout, and a companion named like this repository is refused.
- No symlinks, reparse points or hardlinked files, and no nested repository below the companion root.
- The runner writes only inside its `runs` unit (`data/runs/<run-id>/`); the organizer only inside an `archives` unit (`data/archives/<archive-id>/`). Anything else, including `data/archives` itself, is refused before inputs are read.
- Plan, execute, resume and completed replay check the run tree before reading credentials, probing the exporter or writing; execution rechecks after the exporter probes.

Nothing checks the companion's visibility; it stays PRIVATE because its remote is created PRIVATE before the first real export. The helper never stages, commits or pushes archives. Keep a retained run whole, including earlier attempts, and retire a run only as a unit.

## Export

1. Establish the authorized guild or channel ID, optional ISO date limits, and media preference. A guild export includes all accessible threads.
2. Run `scripts/export_history.py plan` with `--run-id` (lowercase letters, digits and hyphens) and exactly one of `--guild-id`, `--channel-id` or `--target <name>` (a named scope in the companion's `targets` node). The exporter path comes from settings unless `--exporter` is passed. Optional arguments are `--credential-ref`, `--after`, `--before`, `--media`, `--resume` and `--config-dir`; a flag wins over the target and the settings. Plan validates the private destination and prints the scope without reading a credential or writing files.
3. Run the same arguments with `execute` when export is authorized. The helper probes exporter version/help, establishes credential transport, then exports HTML and JSON sequentially. DCE filenames always retain `[%c]`; `%t` preserves the category or parent channel ID.
4. Read the run-level `manifest.json`. Only `status: complete` with a zero exit code is success. Quote its HTML/JSON/media counts, actual JSON message count, issues, and private companion. Partial or failed states require a nonzero exit and remain visible.

`run.json` freezes the exporter, credential reference, scope, date limits, and media choice. Completed reruns verify all existing files and return idempotently. An incomplete run needs `--resume` with identical configuration; retry uses a new attempt directory and retains previous files. It re-exports both formats rather than resuming at a message cursor. Never change scope under the same run ID or edit prior artifacts to make a check pass.

Every directory inventory must finish successfully. On enumeration errors, restore access before retrying; preserve all files and the last saved manifest. If an interrupted attempt cannot be reconciled on retry, use a new run ID as directed rather than editing its evidence.

## Existing Raw Archives

An export made elsewhere goes into the companion's `imports` node unchanged: the exporter's output under `data/imports/<id>/export/` and its channel listing as `data/imports/<id>/channels.txt`. Organize it with `python scripts/reorganize.py --import <id>`, which writes `data/archives/<id>/`. The positional interface stays: `python scripts/reorganize.py RAW_DIR ORGANIZED_DIR CHANNELS_TXT`, with absolute paths from other working directories; `ORGANIZED_DIR` must resolve to `<companion>/data/archives/<archive-id>/` or below.

The organizer verifies the supplied formats before copying and refuses collisions. Read [channel identity and receipts](reference/archive-validation.md#channel-identity-and-receipts) for source preservation, manifests, format completeness and rejection rules.

Follow [archive validation](reference/archive-validation.md) for the supported
DCE 2.47 HTML structure, empty chatlogs, completion footers, JSON counts and portable
links. Validation runs during organization, export completion and completed replay.
Preserve a historical complete run that fails validation and use a new run ID;
only incomplete runs can retry into a new attempt with `--resume`.

Ignored raw artifacts remain private and produce partial failure.

## Evidence Boundary

Local runs do not prove live Discord access, exporter behavior on an actual account, plugin catalog activation, or a production run. Report those boundaries explicitly. Remote media URLs still need a network connection unless media was downloaded successfully.
