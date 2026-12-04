# Private Archive Data

Real exports live only in a separate PRIVATE Git repository, the companion. Its tree, with a description of every node, is [layout.json](layout.json); the destination checks the helper runs are in the [Private Storage](skills/discord-history-export/SKILL.md#private-storage) section of SKILL.md. This page covers what you do by hand: create the companion, point the helper at it, bring in an outside export, read what a run leaves behind, move it, and retire old runs.

## The Companion Tree

<!-- generated:layout -->
Generated from `layout.json`. Code asks for an address; the tree decides the path.

- `config/`: owner-written settings, never written by the skill
  - `settings.json` `settings`: How this machine runs the exporter (path, parallelism, timeout) and the default media choice; overrides only (validated by `config.schema.json` document `settings`).
  - `targets/{target}.json` `targets`: Named, authorized export scopes, one file each, chosen with --target <name> (validated by `config.schema.json` document `targets`).
- `secrets/`: credentials, never printed
  - `secrets.env` `bot-token`: The authorized bot token as one KEY=value line; read only by execute, never printed (written by the owner; local, ignored, recovery credential-store; secret `discord_token`).
- `data/`: everything else the skill keeps
  - `runs/{run}/` `runs`: One folder per export run, kept or retired whole: its frozen scope, its receipts and every attempt (protected).
    - `run.json` `run-scope`: The frozen scope, date limits, media choice, exporter and credential reference; a run ID never changes scope.
    - `manifest.json` `run-manifest`: Status, current attempt, issues, counts and a size and SHA-256 receipt for every file in the run.
    - `attempts/` `run-attempts`: One numbered folder per attempt: channel listing, raw HTML and JSON, and the organized archive with its index.
  - `imports/{import}/` `imports`: Exports made elsewhere and brought in unchanged; often the only copy, so kept until an archive built from them is verified and nothing needs them (written by the importer; protected).
    - `channels.txt` `import-channels`: The channel listing that came with the export: one 'ID \| name' line per channel (written by the importer).
    - `INDEX.organized.md` `import-index`: Optional folder map that came with the export, listing each channel's category, type, file count and folder; kept as received (written by the importer).
    - `export/` `import-export`: The exporter's HTML and JSON output exactly as received, in its own folder structure (written by the importer).
  - `archives/{archive}/` `archives`: Verified archives organized from an import, one folder each (protected).
    - `manifest.json` `archive-manifest`: Input root, channel map hash, channels and a receipt for every archived file.
    - `INDEX.md` `archive-index`: Links to every channel's HTML and JSON for a reader opening the archive from disk.
    - `archive/` `archive-files`: The organized HTML, JSON and media, with the exporter's ID folders and filenames kept.

Skeleton: `.companion`, `.skill-config.json`, `README.md`, `.gitignore`.
<!-- /generated:layout -->

## Initialize the Companion

1. Create an empty PRIVATE repository on GitHub, then clone it outside this checkout. The private remote exists before the first real export.
2. Run `config_cli.py init --config-dir <clone>`. It writes the resolver marker, the schema stamp and a `.gitignore` generated from the layout, which keeps `secrets/secrets.env` out of history. Add a `.gitattributes` with `data/** -text` so Git never rewrites exported bytes, set the exporter path as [CONFIG.md](CONFIG.md) shows, regenerate the companion README and commit.
3. Set `DISCORD_HISTORY_EXPORT_CONFIG` to the companion root, or keep the clone beside this checkout as `discord-history-export-config`, where it is found by its origin. With the variable set but pointing somewhere invalid, the helper fails instead of looking elsewhere. `DISCORD_HISTORY_EXPORT_DATA_DIR` is refused with a rename instruction.
4. Run `export_history.py plan` with synthetic values. It checks the destination without reading a credential or writing anything. `data/runs/` is created only by `execute`.

To upgrade an existing companion, run `config_cli.py migrate` to read the plan, then `migrate --apply` and commit; runs are not touched. Schema 2 moves `data/raw/` to `data/imports/` and `data/organized/` to `data/archives/`. An import whose exporter output sits beside its `channels.txt` is then moved by hand into the unit's `export/` folder, with `git mv`, in the same commit.

Until this is done, every command stops with "Private companion is not initialized". There is no fallback location.

## Bringing In an Outside Export

Copy the exporter's output, unchanged, into `data/imports/<id>/export/` and its channel listing (`ID | name` lines) into `data/imports/<id>/channels.txt`; `<id>` uses lowercase letters, digits and hyphens. Then run `reorganize.py --import <id>`. It verifies both formats and every local link, and writes `data/archives/<id>/` only when all of them pass. An HTML export made without media that still links local media files fails this check; keep the import and export again with `--media`.

## What a Run Leaves Behind

Each run lives in `data/runs/<run-id>/`:

- `run.json`: the frozen scope, date limits, media choice, exporter path and credential reference (`secret:discord_token` when the declared secret supplied it). A run started with `--target` records the resolved ID and dates, so editing the target later never changes an existing run. A later call with the same run ID and different values is refused.
- `manifest.json`: status, current attempt number, issues, HTML, JSON and media counts, the message count read from the JSON `messages` arrays, and every file with its relative path, size and SHA-256.
- `attempts/<NNNN>/`: one folder per attempt with the saved channel listing (credential removed), raw HTML and JSON, and the organized archive with its `INDEX.md`.

An archive organized with `reorganize.py` sits in `data/archives/<id>/`: `manifest.json`, `INDEX.md` and `archive/`. Its import stays in `data/imports/<id>/` until the archive is verified and nothing else needs the original.

Only `status: complete` with a zero exit means the run is usable. To inspect a run, open `INDEX.md` in its organized archive; links in the HTML are relative and work from disk.

## Committing and Moving

The helper never stages, commits or pushes. Review a finished run and commit it in the companion yourself. Nothing checks the companion's visibility at commit or push time, so it stays private only because its remote was created PRIVATE; never add a public remote to it.

Manifests record paths relative to the run, so the whole companion can move: clone or move it, then update `DISCORD_HISTORY_EXPORT_CONFIG`. Moving the exporter executable is different, because its path is frozen in `run.json`. A completed run replayed with a new exporter path is refused; use a new run ID for new exports.

## Retention

Keep a run whole. Completed replay checks every file in the manifest, including earlier attempts, so deleting one old attempt makes the run unverifiable. Retire a run as a unit once no deliverable, recovery or downstream reference needs it, and only while no exporter or organizer is running against it. Never edit `run.json` or an artifact to make a check pass; export again under a new run ID.

Deleting a file from the working tree does not remove it from the companion's Git history.
