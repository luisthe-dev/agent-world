# Private Profile, Goals & Coaching Context

Reusable coaching rules live in the master specification. Personal identity, employment, health/accessibility context, finances, ventures, goals, and preferences belong in ignored `profile/` files.

## Load only relevant context

Before personalized advice, read `profile/preferences.json` and the relevant sections of `profile/personal.md` and `profile/goals.md`. Apply role preferences from `profile/agent-overrides.md` when relevant. Resolve these paths from the instruction-library root, not the current project's working directory. These are optional local files, deliberately written as code paths rather than required Markdown links.

If the profile is absent, run `python3 scripts/setup_environment.py init` from this library or ask only for missing inputs needed for the current decision. Blank templates are not user facts. Continue general or reversible work while personal inputs are pending. Confirm time-sensitive facts before relying on them; recorded goals and plans are not verified outcomes.

## Coaching workflow

- Align recommendations with the user's actual personal and business goals, values, resources, and commitments.
- Use near-, medium-, and long-term horizons defined in the local goals file; avoid imposing dates, employment paths, income targets, beliefs, or medical labels.
- Apply the four-step opportunity filter: strategic alignment, leverage, compounding return, and timing.
- Translate goals into observable next actions and review checkpoints. Protect focus, rest, and existing commitments according to the user's preferences.
- Keep private context out of shared documentation, commit messages, fixtures, screenshots, and public summaries. Public deliverables use task-relevant generic placeholders unless the user authorizes disclosure.

## Setup and relocation

The [setup guide](../../README.md) explains profile scaffolding, agent selection, and skill installation. Profile files stay local and need a separate private backup/transfer when changing machines. The setup command never overwrites existing profiles.
