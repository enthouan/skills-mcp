---
name: mcp-release-notes
description: Write or review user-facing changelog entries and GitHub Release notes for MCP servers that adopt the shared release-note convention.
---

# MCP release notes

Keep `CHANGELOG.md` as the source for release prose. Add user-visible changes under the standing `## Unreleased` section. At release time, move those entries into `## vX.Y.Z` immediately below it and leave an empty `Unreleased` for the next cycle. Use the versioned section's body for the GitHub Release titled `vX.Y.Z`. Preserve any artifact or verification appendix the server's publisher generates.

Use the exact tag when the project releases a SemVer prerelease or build, for example `## v1.2.0-rc.1`. If upgrading requires an operator to act, open with an **Upgrade note** naming who is affected, what to do and when. A short opening summary is optional when it helps readers understand the release.

Use `### Added`, `### Changed`, and `### Fixed` as applicable. Use `### Removed`, `### Deprecated`, or `### Security` when warranted. Omit empty categories. Give each bullet one observable change. Group PRs contributing to the same outcome, including routine dependency updates when they have a shared impact.

End every change bullet with one or more Markdown links to its contributing GitHub pull requests. Use an absolute PR URL and a label such as `[#105]`. Verify the links against the release history. An open PR can link to itself in `Unreleased` once it has a number. At the release cut, every linked PR must have merged. Keep previously published sections intact when adopting this convention.

## Examples

Feature, from Komodo:

- Export visible resources and permission groups as sanitized TOML. ([#105](https://github.com/enthouan/komodo-mcp/pull/105))

Fix, from Komodo:

- Publish container images when GHCR returns a session URL for a layer upload. ([#143](https://github.com/enthouan/komodo-mcp/pull/143))

Change requiring action, from Trello:

**Upgrade note.** Before upgrading an HTTP installation that uses the default Compose setup, set `MCP_AUTH_TOKEN` on the server and configure the MCP client to send that bearer token.

- Direct HTTP launches bind to loopback by default. A wider bind requires a bearer token or an explicit operator override. ([#261](https://github.com/enthouan/trello-mcp/pull/261))
