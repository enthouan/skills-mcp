# Shared MCP skills

The shared [release skill](release/SKILL.md) covers milestone readiness, release notes, artifact verification, publication and recovery checks for MCP servers. The [release-note action](mcp-release-notes/action.yml) automates changelog validation. Each server's release procedure owns its build and publisher.

## Use in a server repository

After checking out the server repository with full history, run `enthouan/skills-mcp/mcp-release-notes@COMMIT_SHA` as a workflow step. Replace `COMMIT_SHA` with the full commit of the reviewed release. Give the job `contents: read` and `pull-requests: read`.

- On pull requests, pass the target branch commit as the `base` input. On pushes, pass the previous commit. The checker reads `Unreleased` and any version sections introduced since that base.
- At release preparation or publication, pass the exact tag (for example `v1.2.0`) as the `release` input. This checks the selected notes even when the version was prepared in an earlier commit. Version sections must contain changes and their linked PRs must have merged.
- With neither input, the checker validates the format of `Unreleased` offline. An empty `Unreleased` is valid immediately after a release. Earlier releases keep their original format.

Keep the SHA in one workflow. Have the server's local release skill read that pin, then fetch `release/SKILL.md` from this repository at that revision. Updating that one pin adopts the guide and checker together. Consumers pinned to v1.0.0 can continue to fetch its original `mcp-release-notes/SKILL.md`.

## Run locally

From the server checkout, run `python3 /path/to/skills-mcp/mcp-release-notes/scripts/check.py`. Add `--base origin/main` to check a release PR or `--release v1.2.0` to check one release. Merged-PR verification uses the GitHub CLI with read access to the linked repositories. Diagnostics include the changelog line number.

The checker uses the Python 3 standard library. Run its tests from this repository with `python3 -m unittest discover -s tests -v`.
