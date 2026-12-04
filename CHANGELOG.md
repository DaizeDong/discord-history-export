# Changelog

All notable changes to this project are documented here (Keep a Changelog style).

## [1.2.2] - 2026-12-04

### Fixed

- Refreshed the vendored config loader and CLI from skill-smith v4.2.1: `config_cli.py migrate` accepts a `*` pattern in the last segment of a `data_moves` source, and the loader marks nodes under a pinned data node so a pinned config document passes the config check.

## [1.2.1] - 2026-12-04

### Fixed
- `DISCORD_HISTORY_EXPORT_DATA_DIR` is refused with a rename instruction to `DISCORD_HISTORY_EXPORT_CONFIG`, as schema 2 requires; the vendored `skill_config.py` no longer honours it.
- The companion layout declares `imports/<import>/INDEX.organized.md` (`import-index`), the folder map that comes with an outside export, so a migration keeps it.

### Added
- `config_cli.py migrate --inventory-local` records this machine's untracked companion and machine-local files (path, size, sha256, never values) in `.git/skill-migrate/`; `--apply` also writes `plan.json`, pre-images and a progress log there; `--apply --local-only` moves the recorded files after another machine pulls a migrated companion; `--finish` deletes the workspace.

## [1.2.0] - 2026-12-04

### Changed

- The companion is one tree, `layout.json`, with a description on every node; code reaches runs, imports and archives by address through `fleet_guards.runtime.layout`. `storage.contract.json` is gone.
- Outside exports now live in `data/imports/<id>/` (`export/` and `channels.txt`) and organized archives in `data/archives/<id>/`. Configuration schema 2 moves `data/raw/` and `data/organized/` there; run `config_cli.py migrate`.
- `DISCORD_HISTORY_EXPORT_DATA_DIR` is retired; point `DISCORD_HISTORY_EXPORT_CONFIG` at the companion root.
- Run IDs are lowercase letters, digits and hyphens, so two IDs can never name the same folder on a case-insensitive disk.

### Added

- `reorganize.py --import <id>` organizes an import into `data/archives/<id>/` without spelling out three paths.

## [1.1.1] - 2026-12-02

- README is now available in Simplified Chinese (README_CN.md), with a language switcher at the top of both READMEs.
- The README install command and documentation list are generated for both languages.

## [1.1.0] - 2026-12-02

### Added
- `config.schema.json` defines every setting the helper reads: the exporter path, its parallelism and timeout, and the default media choice. CONFIG.md is generated from it and lists each field with its default, scope and override.
- Named targets: `config/targets/<name>.json` in the companion saves one authorized scope, chosen with `--target <name>`. Command-line dates and `--media` still win for that run.
- The `discord_token` secret: without `--credential-ref`, the token comes from `DISCORD_BOT_TOKEN` or the companion's ignored `secrets/secrets.env`, and `run.json` records `secret:discord_token`.
- `config_cli.py` (`where`, `init`, `set`, `unset`, `show`, `doctor`, `migrate`) and the schema 0 to 1 migration for existing companions, which adds the resolver marker, the stamp, `secrets/README.md` and the `secrets/` ignore lines without touching runs.

### Changed
- `--exporter` and `--credential-ref` are optional when the companion supplies them; existing commands that pass both behave as before.
- `profile.json` is now `.skill-profile.json` and carries the README engine badge. The README badge row is generated.
- Requires `jsonschema>=4.17` (requirements.txt).

## [1.0.1] - 2026-12-02

### Added
- PHILOSOPHY.md gives the reason and the rejected alternative for each rule; SKILL.md links it from its invariants.
- DATA.md covers creating, pointing to, moving and pruning the private companion.
- ROADMAP.md lists committed work: incremental export and live exporter validation per platform.

### Fixed
- SKILL.md no longer claims that commit hooks enforce companion visibility. The companion stays private because its remote is created PRIVATE before the first real export.

## [1.0.0] - 2026-12-01

Changes since `7a9d32f`; earlier history is in git.

### Removed
- Browser-driven capture of a user token and guild ID. The skill now works only with an authorized bot credential.

### Changed
- Credentials are local `env:NAME` or `file:ABSOLUTE_PATH` references passed to the exporter through its child `DISCORD_TOKEN` environment. Plan and completed replay never read the credential.
- The organizer keeps the exporter's channel ID folders and filenames instead of renaming by category and channel, and writes an index and a checksummed manifest.
- Output goes only to a separate PRIVATE Git companion: runs under `data/runs/<run-id>/`, standalone archives under `data/organized/<archive-id>/`. Destinations are checked by path before any credential read, probe or write; this checkout is refused. Requires the `fleet_guards` package.

### Added
- `export_history.py plan` and `execute` for one guild or one channel, with ISO date limits and optional media download.
- Immutable runs: `run.json` freezes the scope, completed reruns verify existing files, and `--resume` retries into a new attempt while keeping earlier ones.
- Completion requires HTML and JSON with matching channel ID sets, DCE 2.47 HTML structure, valid local links and JSON message counts.

## [0.1.0] - 2026-06-24

### Changed
- docs: unify repo structure (Skill Repo Spec v1)

### Added
- Initial release: guild-wide Discord history export (HTML + JSON), Playwright-driven token/guild-ID capture, Python reorganize into readable category/channel layout, and encoded fixes for known DiscordChatExporter gotchas.
