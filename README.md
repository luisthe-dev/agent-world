# Agent World

Portable master agent instructions, domain references, private goal scaffolding, and selectively installed skills for Codex, Claude Code, and Antigravity.

## New environment

Requires Git and Python 3.10+; timezone validation during interactive setup also requires the system timezone database. The setup and checks use the Python standard library.

This repository is private. Authenticate with a GitHub account that has repository access before cloning. With GitHub CLI, run `gh auth login`, then `gh auth setup-git` to configure HTTPS Git authentication. If multiple accounts are signed in, use `gh auth switch --user YOUR_GITHUB_ACCOUNT` to select the account with access. SSH cloning is also supported when that account's SSH key is configured.

```sh
git clone https://github.com/luisthe-dev/agent-world.git
cd agent-world
python3 scripts/setup_environment.py init --interactive
python3 scripts/setup_environment.py list
python3 scripts/audit_docs.py
python3 -m unittest discover -s scripts
```

For an unattended setup, use `python3 scripts/setup_environment.py init` and edit the generated local profile files afterward. Run `python3 scripts/setup_environment.py --help` or add `--help` after a subcommand to inspect its options.

Complete setup by selecting the roles you want, saving any preferred routes, and installing skills for your agent host:

```sh
python3 scripts/setup_environment.py select life_business_coach executive_council product_project_manager
python3 scripts/setup_environment.py prefer planning product_project_manager
python3 scripts/setup_environment.py skills --target codex --dry-run
python3 scripts/setup_environment.py skills --target codex
```

Replace `codex` with `claude`, `antigravity`, or `agents` for the corresponding host. Use `select all` to enable every role. The sections below explain profile editing, role-specific preferences, and selective skill installation.

Open this repository as your agent workspace. Codex reads `AGENTS.md`; `CLAUDE.md` points to the same instructions. For another workspace or host, explicitly point the agent at this repository's absolute `AGENTS.md` path and have it resolve references relative to the library. Antigravity can use that instruction path in its workspace rules; no host-specific global configuration is silently overwritten.

## Private goals and preferences

Setup creates ignored `profile/personal.md`, `profile/goals.md`, `profile/preferences.json`, and `profile/agent-overrides.md` with owner-only permissions on POSIX systems. Enter personal/business goals, baselines, targets, review dates, and working preferences there. Blank fields remain unknown. Existing profile files are never overwritten by setup.

```sh
python3 scripts/setup_environment.py select life_business_coach executive_council product_project_manager
python3 scripts/setup_environment.py prefer planning product_project_manager
python3 scripts/setup_environment.py select all
```

Agent IDs are filenames without `_agent_md.md`. An empty enabled list uses automatic routing across the catalog. Edit local JSON for timezone, writing preferences, selected skills, and preferred task/domain routes; edit the local override Markdown for individual role tweaks. The routing contract loads these preferences before selecting a role. Host-supplied model choice, permissions, and tools stay under the host's control.

Private profiles do not travel through Git. Back up and transfer `profile/` through your own private storage, then rerun setup to create any missing files. Secrets belong in the host's secret mechanism. Local broker runtimes and existing archives remain on the originating machine.

## Install skills

Eight maintained skills are bundled, including the currently routed trading/news skills. No submodule or global skill catalog is needed for task-based loading. Source changes belong under `agents-skills/skills/`; keep upstream license attribution.

```sh
python3 scripts/setup_environment.py skills --target codex --dry-run
python3 scripts/setup_environment.py skills --target codex
python3 scripts/setup_environment.py skills --target claude --skill performance-aware-coding
python3 scripts/setup_environment.py skills --target antigravity --skill exness-research
python3 scripts/setup_environment.py skills --target agents --all
```

The default selection comes from local preferences (four general skills in a fresh profile). Use repeatable `--skill` flags or `--all` to select explicitly. Defaults install to `~/.codex/skills`, `~/.claude/skills`, `~/.gemini/config/skills`, or `~/.agents/skills`; `CODEX_HOME` and `CLAUDE_CONFIG_DIR` are respected. Use `--dest /chosen/skills` for another directory. Existing skills are protected; `--replace` explicitly refreshes same-named destinations after you review local edits. Restart or reload your agent host if it caches installed skills.

## Git and privacy checks

The root `.gitignore` is an allowlist for reusable source. It excludes profiles, broker integrations, machine state, archives, and historical workspace reports. The audit checks public source only, so private records are not treated as reusable documentation.

```sh
python3 scripts/audit_docs.py
python3 -m unittest discover -s scripts
git add .
python3 scripts/check_public_index.py
git diff --cached --stat
```

The index check examines the exact staged blobs, rejects private/ignored paths and private-key material, and compares content against optional private literals in `profile/private-values.txt`. It prints filenames rather than matched private values. It is a focused guard, not a universal PII detector; inspect the staged diff before committing or pushing. Ignoring files does not remove data from existing history. This repository is initialized from the public allowlist; a later accidental disclosure requires history cleanup and any necessary credential rotation.

See the [project index](PROJECT_INDEX.md), [routing instructions](AGENTS.md), and [local preference contract](references/shared/local-setup-and-preferences.md).
