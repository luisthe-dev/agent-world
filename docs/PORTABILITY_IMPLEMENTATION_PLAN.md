# Portable instruction library implementation

- [x] Move the existing personal coaching context into ignored `profile/` storage and rename the coach role generically.
- [x] Separate reusable rules, profile templates, local preferences, and runtime data with an explicit Git allowlist.
- [x] Add a standard-library setup CLI for private personal/business goals, agent selection/overrides, and selective skill installation.
- [x] Bundle current maintained skills while preserving their original Git metadata privately.
- [x] Add privacy checks over the actual Git index, meaningful setup tests, and a fresh-clone smoke check.
- [x] Initialize a local Git repository, stage only reviewed public sources, and report remote/publishing status.

The setup must preserve existing profiles and skill destinations by default. Private profile data, broker integrations, machine configuration, archives, and historical workspace reports remain local. New setup uses no credentials and grants no broker or external publication authority.

Validation: the clean staged export passed profile setup, agent selection, preferred routing, installation of all eight skills, the documentation audit, and 22 tests. The public-index privacy check passed. Repository access is verified through the authenticated owner account; publishing uses the configured private remote.
