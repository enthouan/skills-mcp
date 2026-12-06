# Shared MCP skills

Shared release instructions for Komodo, Proxmox, SimpleLogin, and Trello MCP servers.

The [release skill](release/SKILL.md) covers milestone readiness, release notes, artifacts, publication, and verification. The [complete release example](release/references/release-notes-example.md) shows the agreed format, including named guides, PR links, GHCR installation, an optional Docker Hub link, and verification details.

## Use in a server repository

Link the server's local release skill or runbook to the [shared release skill at v0.1.0](https://github.com/enthouan/skills-mcp/blob/v0.1.0/release/SKILL.md). Read its supporting references from the same tag. Each server's local guide supplies its build commands and publisher.

The public guide can also be read directly.

```sh
curl --fail --silent --show-error \
  https://raw.githubusercontent.com/enthouan/skills-mcp/v0.1.0/release/SKILL.md
```

Adopt a later version by updating the tag in the server's release instructions.
