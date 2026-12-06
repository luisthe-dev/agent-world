# Source and local integration

- Upstream: [orinocoz/anatomyskill](https://github.com/orinocoz/anatomyskill).
- Reviewed revision: `e6600ffc4e8e6620eeb45bf49bcdbd5e4b84163f`.
- Skill path: `.`.
- Integrated: 2026-11-23.
- License: upstream MIT copyright and terms preserved in [LICENSE](LICENSE).

Local adaptations: normalized frontmatter to name/description while preserving explicit invocation in agents/openai.yaml where supplied; retained upstream metadata in UPSTREAM_METADATA.json; added task/host/privacy/tool boundaries and documented optional dependencies. Anatomy and Last30Days descriptions are narrowed to prevent unrelated auto-routing. Runtime requirements live in RUNTIME_REQUIREMENTS.json where applicable. Numerical/version requirements remain in machine-readable manifests and code rather than reusable prose. Source links that refer to omitted repository documentation are redirected to the pinned upstream source when needed. Supporting runtime code, templates and example assets are bundled; repository administration/changelog material is not required for installation.

Original default workflows remain subordinate to current user, project, and host instructions. Installing a skill is not evidence that its external services, browser workflow, or end-to-end task execution has been qualified.

A few upstream whitespace-only blank lines and the trailing empty line in an example were normalized for clean Git whitespace checks; no runtime logic was changed.
