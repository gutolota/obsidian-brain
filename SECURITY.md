# Security policy

## Supported versions

Only the latest commit on `main` receives fixes. There are no maintained release branches.

## Reporting a vulnerability

Report it privately through [GitHub private vulnerability reporting](https://github.com/gutolota/obsidian-brain/security/advisories/new). Do not open a public issue.

Include the affected file or skill, the steps to reproduce it, and the impact. Use synthetic notes: never attach a real vault, a `knowledge.db` file, or credentials.

One person maintains this project, so responses are best effort. Please allow time for a fix before disclosing the problem.

## Scope

In scope:

- a script that writes outside the configured vault or data directory
- private or credential-like notes reaching the index, a report, or a shared channel despite the documented rules
- a note, web page, or message that makes a skill bypass an approval step
- `setup.sh` overwriting user data

Out of scope: vulnerabilities in Obsidian, its plugins, the agent that runs the skills, or the model provider. Report those to their maintainers.

## What to know before you use it

- **Skills are instructions, not a sandbox.** The agent runs with your permissions. Keep its approval prompts on and back up the vault.
- **Your model provider sees what the agent reads.** Indexing is local, but notes opened to answer a question go to the model you configured.
- **Secret detection is best effort.** Filters skip common credential patterns and notes marked `visibility: private`. They will miss some formats, so keep secrets out of the vault.
- **The index holds plain text.** `knowledge.db` stores the full text of indexed notes. It is created with owner-only permissions on Linux and macOS. Do not sync or share it.
- **The embedding socket receives note text.** Set `OBSIDIAN_BRAIN_EMBED_SOCKET` only to a service you control.
