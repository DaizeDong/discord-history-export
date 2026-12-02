# Philosophy

DiscordChatExporter (DCE) owns the network export. This skill owns the local handoff: keep authorization narrow, keep credentials local, and make archive completeness inspectable. It optimizes for an archive someone can trust and reopen years later, and it gives up convenience to get there. The operative rules are the Invariants in [SKILL.md](skills/discord-history-export/SKILL.md#invariants); this file holds their reasons.

## Authorized Bot Access Only

The skill exports only through a bot credential that the guild's administrator has let in, for the guild or channel the user names. A bot's access is granted, scoped and revocable by the server owner, so the export never reaches further than someone with authority agreed to. Capturing a user token from a browser session was removed for that reason: it exports whatever the account can see, under no one's grant. Personal data and Group DMs go through Discord's own Request my Data route instead.

## Credentials Stay Local

A credential is named, never handled in the open: the declared `discord_token` secret (an environment variable or an ignored file in the companion), or an explicit `env:NAME` or `file:/abs/path`, read only by `execute` and handed to the exporter through its child `DISCORD_TOKEN` environment. Plan and completed replay never read it, raw exporter failure output is never echoed, and the credential is stripped from saved channel listings. The rejected alternative is a `--token` argument, which lands in process listings, shell history and logs. When an exporter release cannot be shown to read `DISCORD_TOKEN`, the helper refuses rather than fall back to a token flag.

## IDs Define Identity

Channel names change and collide; a Discord ID does not. The organizer keeps DCE's ID folders and filenames and its source bytes, so two channels or threads with the same title stay separate and relative media links keep working. Renaming files into a readable category and channel tree was the earlier design and was dropped: it let same-named channels collide and moved files away from the relative media paths their HTML expects. Names still appear, but only in `INDEX.md` and the manifest, where they help a reader find things.

## Completion Is Proven, Not Assumed

An exporter exit code is one piece of evidence. A run is complete only when both HTML and JSON exist, their channel ID sets match, every HTML file has the DCE 2.47 structure and completion footer, local links resolve inside the archive, and every file has a byte count and SHA-256 in the manifest. Trusting exit code 0 alone was rejected because it does not show that the files on disk are a complete, well-formed export, and a bad archive is usually discovered only when it is needed.

## Failures Keep Their Evidence

A failed or partial run stays on disk with an actionable status and a nonzero exit. `--resume` retries into a new attempt directory and keeps every earlier attempt; a completed rerun verifies the existing files and returns without exporting again; `run.json` freezes the resolved scope, so a run ID can never be reused for a different export and a later edit to a named target never rewrites an existing run. Overwriting a failed attempt in place, or editing an artifact until a check passes, would make the manifest prove nothing. The cost is disk space and a rule that a retained run is kept or retired whole.

## Real Archives Live Only in a Private Companion

Public code is an uninitialized tool. Real archives and run history go only to `data/` in a separate PRIVATE Git repository, checked by path before any credential read, exporter probe or write; this checkout is refused as a destination, and nothing falls back to it. A writable folder inside the tool repository was rejected because one careless commit would publish other people's messages. Destination checks are local path checks only, with no Git, `gh` or network call at runtime; the companion stays private because its remote is created PRIVATE before the first real export. The helper never stages, commits or pushes archives, because what to keep is the owner's decision. [DATA.md](DATA.md) covers setting the companion up.
