---
name: obsidian-brain:quick-sync
description: Lightweight mid-session checkpoint — extract recent activity, append to today's daily note, apply learned rules. Faster and lighter than obsidian-brain:process. Use when the user wants to save progress without ending the session, says "checkpoint", "save progress", "quick save", or invokes /obsidian-brain:quick-sync directly. Does NOT suggest compression — use obsidian-brain:process for end-of-session wrap-up.
---

# Obsidian Brain — Quick Sync

Lightweight checkpoint for mid-session progress. Saves what matters, doesn't interrupt flow, doesn't offer to compact.

## Step 1 — Load context

Read:
1. `~/.agents/obsidian-brain/config.md`
2. `~/.agents/obsidian-brain/brain-rules.md`


If missing, create from defaults in the skill's `references/defaults.md`.

## Step 2 — Light extraction

Focus on what's **new** since the last sync (or since session start). Extract:

- **Summary** (2-3 concise sentences)
- **Files touched** in this segment
- **TODOs** mentioned recently
- **Key decisions** (only if material)
- **Meta-instructions** (always check — these become rules)

Skip exhaustive references and learnings — those belong to `process`.

For details, see the skill's `references/extraction.md`.

## Step 3 — Append to daily note

Follow the format in the skill's `references/daily-note.md`:
- Add a new session entry under `## Sessions`
- Merge new TODOs into `## Tasks` (no duplicates)

Use shorter session entries than `process` — quick-sync favors brevity:
```markdown
### HH:MM — <project> · <short title>
<2-3 sentence summary>

**Files:** `path1.ext`, `path2.ext`
```

Skip the decisions callout unless decisions are significant. Skip references unless they're crucial.

## Step 4 — Update project activity log (if workspace is linked)

Check `~/.agents/obsidian-brain/workspace-links.md` for the current working directory.

If a link exists, prepend a brief entry to `<vault>/<project-folder>/activity-log.md`:
```markdown
### YYYY-MM-DD HH:MM — <short title>
<2-3 sentence summary>

**Files:** `path1`, `path2`
```
No decisions table update here — that's for `process`.

## Step 5 — Apply learned rules

Run only the rules that fit a checkpoint context. Skip rules that imply heavy reflection (e.g., "create separate decision notes" → those usually wait for `process`).

Use judgment: if a rule says "always log papers I cite" and a paper was cited, do it. If it says "create architecture decision notes for major decisions" and nothing major happened, skip.

## Step 6 — Learn new rules

Same as `process` — scan for meta-instructions and append to `~/.agents/obsidian-brain/brain-rules.md` if found. See the skill's `references/learning.md`.

## Several agent profiles, one vault

Applies only when several profiles (for example, Hermes profiles) write to the same vault:

- Run one quick-sync per profile. A profile sees only its own sessions.
- Share `config.md`, `brain-rules.md`, and `channel-policy.md`. Keep sync state local to each profile.
- Stagger scheduled runs so two profiles never edit the daily note at the same time.
- Skip scheduled jobs, monitors, and generated reports. Log only real work and conversations.
- Let one profile own vault-wide writers: agenda, indexes, Kanban mirror, weekly review, and refinement.

## Step 7 — Brief confirmation

```
✓ Quick-sync done — [[YYYY-MM-DD]] updated
  📝 1 session entry · 📋 N TODOs added
```

Keep it short. The user is still working — don't interrupt with a long summary.

**Do not suggest compression** — that's for `obsidian-brain:process`.
