# Obsidian Brain

[![Tests](https://github.com/gutolota/obsidian-brain/actions/workflows/tests.yml/badge.svg)](https://github.com/gutolota/obsidian-brain/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

Agent skills that turn your coding sessions and loose notes into an organized Obsidian vault. They log what you did, collect tasks, refine raw notes, and answer questions with links to the source notes.

Works with Hermes Agent, Claude Code, and agents that read `~/.agents/skills`. Everything is stored as plain Markdown in your vault.

## What it does

- **Logs sessions.** Summaries, decisions, files, and next steps go to today's daily note.
- **Learns your rules.** Tell it once ("always log the papers I cite") and later syncs follow the rule.
- **Refines notes without losing them.** Drafts link back to the raw note, which is never overwritten.
- **Answers from your vault.** Local search combines full text, embeddings, and wikilinks, and answers cite the notes used.
- **Asks before it reorganizes.** Moving, renaming, merging, or archiving a note needs your approval.

## Install

You need Git, Bash, and an Obsidian vault. Python 3.10 or later is needed only for the search index and reports.

```bash
git clone https://github.com/gutolota/obsidian-brain
cd obsidian-brain
./setup.sh
```

Choose your agent in the menu, then set **Vault path** and the folder names in its `config.md`:

| Agent | Skills | Your configuration |
|---|---|---|
| Hermes Agent | `~/.hermes/skills/` | `~/.hermes/obsidian-brain/` |
| Claude Code | `~/.claude/skills/` | `~/.claude/obsidian-brain/` |
| Codex, Cursor, Gemini CLI, and others | `~/.agents/skills/` | `~/.agents/obsidian-brain/` |

For a Hermes profile, set `HERMES_HOME` to the profile directory before running `setup.sh`. On Windows, run it in WSL.

The Claude Code option also downloads the latest third-party [kepano/obsidian-skills](https://github.com/kepano/obsidian-skills) and installs any of its skills you do not have yet.

Run `/obsidian-brain:status` in your agent to check the setup.

**Updating:** run `git pull` and `./setup.sh` again. Your configuration and rules are kept. If you edited an installed skill, the old version is saved in `skill-backups/` inside your configuration folder.

<details>
<summary>Install with the skills CLI instead</summary>

```bash
npx skills add gutolota/obsidian-brain
```

This copies the skills only. They read their configuration from `~/.agents/obsidian-brain/`, whichever agent you choose, and create `config.md` and `brain-rules.md` on first use. Use `setup.sh` if you also want the channel, task, and plugin policies.

</details>

## Commands

You can also ask in plain language, such as "save this session" or "what do my notes say about X?".

### Sessions

| Command | Purpose |
|---|---|
| `/obsidian-brain` | Read your request and pick the right skill |
| `/obsidian-brain:quick-sync` | Save a short checkpoint |
| `/obsidian-brain:process` | Save the full session at the end of your work |
| `/obsidian-brain:learn` | Add a permanent rule |
| `/obsidian-brain:status` | Show configuration and learned rules |
| `/obsidian-brain:link` | Connect the current folder to a project in the vault |
| `/obsidian-brain:context` | Load that project's notes |

### Notes and ideas

| Command | Purpose |
|---|---|
| `/obsidian-brain:capture` | Save a message or link as a raw note |
| `/obsidian-brain:triage` | Build a review queue from raw notes |
| `/obsidian-brain:refine` | Draft a complete note that cites its sources |
| `/obsidian-brain:connect` | Suggest links and explain each one |
| `/obsidian-brain:mvp` | Turn an idea into a testable plan |

### Search and review

| Command | Purpose |
|---|---|
| `/obsidian-brain:query` | Answer a question with cited notes |
| `/obsidian-brain:graph` | Show a note's links and similar notes |
| `/obsidian-brain:agenda` | Review tasks and deadlines |
| `/obsidian-brain:reflect` | Track recurring themes |
| `/obsidian-brain:weekly-review` | Prepare the weekly review |

## Example

After `/obsidian-brain:process`, the daily note gets an entry like this:

```markdown
### 10:30 — my-api · JWT auth middleware
Added token validation to the v2 routes, before rate limiting.

> [!summary] Decisions
> - RS256 over HS256, so keys can be rotated independently

**Files:** `src/middleware/auth.ts`, `src/types/jwt.ts`

## Tasks

- [ ] Write integration tests for the auth middleware
```

## Vault layout

The default folder names are in Portuguese. Change them in `config.md` to match your vault.

| Folder | Content |
|---|---|
| `1 - Notas brutas` | Raw notes |
| `2 - Material fonte` | Source material |
| `3 - Notas completas` | Complete notes, with drafts in `_Rascunhos` |
| `Diário` | Daily notes |
| `Projects` | Project notes |
| `Indexes` | Dashboards |
| `Sistema` | Generated reports |

[`templates/vault/`](templates/vault) has optional templates and dashboards. The dashboards need the Dataview plugin. If you rename folders, update the queries in those files and the folder constants in the scripts too.

## Search index

The index is a local SQLite file. Install FastEmbed for multilingual semantic search; the model is downloaded once and then runs on your machine:

```bash
python3 -m pip install fastembed
python3 scripts/knowledge_base.py --db ~/.agents/obsidian-brain/knowledge.db build /path/to/vault
python3 scripts/knowledge_base.py --db ~/.agents/obsidian-brain/knowledge.db search "your question"
```

Replace `~/.agents` with your agent's folder. To skip the model download, add `--backend hash` to `build`; results are less precise. If you already run a local embedding service, set `OBSIDIAN_BRAIN_EMBED_SOCKET` to its Unix socket. It must offer `GET /health` and an OpenAI-style `POST /v1/embeddings`.

Two more scripts are optional:

- [`scripts/vault_report.py`](scripts/vault_report.py) counts notes and tasks. It writes to the vault only with `--write`.
- [`scripts/obsidian_kanban_sync.py`](scripts/obsidian_kanban_sync.py) mirrors a Hermes Kanban board as a read-only note.

## Privacy

Indexing runs locally, but your model provider receives the notes your agent reads. Credential filters are best effort, so keep secrets out of the vault. Read [`SECURITY.md`](SECURITY.md) before you use the skills in shared Telegram or Discord channels. It also explains how to report a vulnerability.

## Development

```bash
uv run --no-project --with pytest python -m pytest -q
```

Edit skills only in [`.agents/skills/`](.agents/skills); `setup.sh` adapts the paths for each agent. After changing a script that is also bundled with the skills, copy it to `.agents/skills/obsidian-brain/scripts/`. The tests fail if the copies differ or if a tracked file contains a personal path, an email address, or a token.

The design notes are in Portuguese: [`DESIGN-PTBR.md`](DESIGN-PTBR.md).

## License

[MIT](LICENSE) © Gustavo Lopes Tamiosso
