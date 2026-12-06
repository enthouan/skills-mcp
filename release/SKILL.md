---
name: release
description: Prepare or review releases in MCP server repositories that adopt the shared release workflow, including milestone readiness, notes, candidate artifacts and post-publication verification.
---

# Release

Apply the shared release-note and asset conventions below. Use the server repository's release skill or runbook for build commands, publisher implementation, publication order, and approval boundaries. For a readiness question, report blockers and evidence. Publishing, closing tracker items, and changing milestone scope each require authorization from the task or the repository's established release process.

## Candidate and milestone

Identify the repository, exact version, candidate commit, and associated milestone. Use the repository's mapping between version and milestone. A patch release can share a milestone with other work, so confirm which issues belong to this cut.

List open issues in the selected milestone. From the server checkout, set `milestone` to its numeric ID, then run:

```sh
gh api --method GET --paginate 'repos/{owner}/{repo}/issues' \
  -F milestone="$milestone" -f state=open -F per_page=100 \
  --jq '.[] | select(.pull_request == null) | "#\(.number) \(.title) \(.html_url)"'
```

A failed lookup leaves readiness unverified. Report outstanding issues by number. An open delivery issue in the release scope blocks tagging. Identify any explicitly designated publication or post-publication issues separately and keep them open until their acceptance criteria pass. Verify delivery PRs are in the candidate and required checks passed on its exact commit. Never close or move an issue solely to clear a readiness check.

## Release notes

Keep `CHANGELOG.md` as the source for release prose. Add user-visible changes under the standing `## Unreleased` section. At release time, move those entries into `## vX.Y.Z` immediately below it and leave an empty `Unreleased` for the next cycle. Use the versioned section's body for the GitHub Release titled `vX.Y.Z`. Preserve any artifact or verification appendix the server's publisher generates.

Use the exact tag when the project releases a SemVer prerelease or build, for example `## v1.2.0-rc.1`. If upgrading requires an operator to act, open with an **Upgrade note** naming who is affected, what to do and when. A short opening summary is optional when it helps readers understand the release.

Use `### Added`, `### Changed`, and `### Fixed` as applicable. Use `### Removed`, `### Deprecated`, or `### Security` when warranted. Omit empty categories. Give each bullet one observable change. Group PRs contributing to the same outcome, including routine dependency updates when they have a shared impact.

End every change bullet with one or more Markdown links to its contributing GitHub pull requests. Use an absolute PR URL and a label such as `[#105]`. Verify the links against the release history. An open PR can link to itself in `Unreleased` once it has a number. At the release cut, every linked PR must have merged. Keep previously published sections intact when adopting this convention.

When the project website has a published guide for a change, link directly to the relevant page or section using its guide or section name. In a change bullet, put the guide first in the closing parentheses, then a middle dot and the contributing PR links. If there is no relevant published guide, use the PR links alone. When an upgrade requires action, link the relevant published guide in the **Upgrade note** alongside the instructions.

Follow the [complete release example](references/release-notes-example.md) when assembling the GitHub Release. After the changelog prose, add `### Installation`. For container releases, include the versioned GHCR pull command, supported platforms, named installation and client guides, and the Docker Hub link when enabled. For source installations, provide the tagged source and build guide. Follow with `### Verification` containing the verified image digest when applicable, links to the exact source tag and commit, and a named verification guide where published. Fill these sections from the verified release metadata. The publisher may generate them. GitHub supplies the Assets panel automatically.

### Examples

Feature, from Komodo:

- Choose which tools clients can call with `KOMODO_ENABLED_TOOLS` and `KOMODO_DISABLED_TOOLS`. ([Select individual tools](https://komodo-mcp.com/reference/configuration/#select-individual-tools) · [#136](https://github.com/enthouan/komodo-mcp/pull/136))

Fix, from Komodo:

- Publish container images when GHCR returns a session URL for a layer upload. ([#143](https://github.com/enthouan/komodo-mcp/pull/143))

Change requiring action, from Trello:

**Upgrade note.** Before upgrading an HTTP installation that uses the default Compose setup, set `MCP_AUTH_TOKEN` on the server and configure the MCP client to send that bearer token.

- Direct HTTP launches bind to loopback by default. A wider bind requires a bearer token or an explicit operator override. ([#261](https://github.com/enthouan/trello-mcp/pull/261))

## Artifacts and publication

Use the same GitHub Release asset layout for new Komodo, Proxmox, SimpleLogin, and Trello releases. The asset list consists of GitHub's automatic `Source code (zip)` and `Source code (tar.gz)` downloads, with zero maintainer-uploaded files.

For releases that ship containers, recommend GitHub Container Registry (GHCR, `ghcr.io`) as the default image source. Use the project's exact versioned GHCR image in pull commands and container installation examples. Publish images to the project's registries and link the versioned image, digest, supported platforms, and exact source revision from the release notes. Include named installation and verification guides where published. For source installations, link the tagged source and build instructions. Make the corresponding source, notices, and verification evidence accessible for the shipped version. Source builds may fetch pinned dependencies over the network.

Search the repository's publishing and mirror workflows, release runbook, and installation docs for Docker Hub support, including `docker.io` and `hub.docker.com` references. Read the configured namespace, image repository, and tag format. When Docker Hub publication is enabled for the release, present it as an additional registry and add a `Docker Hub` link to `https://hub.docker.com/r/<namespace>/<repository>` beside the named installation guide in the release's installation text or publisher-generated appendix. Record Docker Hub publication as pending until the image tag is available. Verify that the linked repository and exact image tag are publicly accessible before reporting availability. For a mirror, check its digest against the verified image.

When adopting this layout, reconcile the repository's publisher, verifier, and release instructions with it. Verify the documented source build from the candidate's generated source snapshot, then check the advertised GitHub download after publication. The GitHub Releases API should report zero uploaded assets, with the automatic ZIP and tarball available through its source links. Recover older releases using their original publication contract.

1. **Before tagging**, compare the intended version with the package manifest, runtime-reported version, and registry metadata where applicable. Record the expected artifacts and platforms from this release's runbook, plus the current working version or image digest for rollback.
2. **Verify the candidate** using the packaged binary, image, or documented build from the candidate source. Initialize an MCP client, discover tools, and complete a representative read using the repository's supported test path. Record which transports and platforms were exercised. Match archives, images, checksums, SBOMs, signatures, and provenance to the candidate wherever the project promises them.
3. **At publication**, follow the repo's authorized publisher. Confirm the tag resolves to the reviewed commit and that the notes match the reviewed changelog. If a step fails, inspect existing releases, files, images and registry entries before retrying. Use the repo's recovery procedure and preserve immutable tags and digests.
4. **After publication**, exercise the advertised install path using the released package. Verify the version, download or image identity, and the published installation and upgrade instructions. Record links to the tag, release, CI and artifact evidence. Recheck the release's associated issues. Declare the release complete only when all of them are closed and the promised artifacts have passed verification.
