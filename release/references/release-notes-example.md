# Complete release example

This example uses real Trello changes and guide links. The release version and its source link are illustrative. Replace the version, image digest, and `RELEASE_COMMIT_SHA` with verified publication values, including in the source URLs. The GitHub Release title is `v1.0.6`. Its body follows below.

---

**Upgrade note.** Before upgrading a Compose installation that currently runs without authentication, set `MCP_AUTH_TOKEN` on the server and configure each HTTP client to send the same bearer token. Use the updated Compose file. Custom containers need `HOST=0.0.0.0`, and remote browser clients need their origins listed in `MCP_ALLOWED_ORIGINS`. [HTTP authentication and exposure](https://trello-mcp.com/reference/configuration/#http-authentication-and-exposure)

### Added

- Pull stable releases from Docker Hub. Exact version tags contain the same verified image as GHCR, and Docker Hub's `latest` follows the newest stable release. ([Docker Compose](https://trello-mcp.com/getting-started/docker/) · [#256](https://github.com/enthouan/trello-mcp/pull/256), [#258](https://github.com/enthouan/trello-mcp/pull/258))

### Changed

- Direct HTTP launches now listen on `127.0.0.1` by default. Listening on another interface requires a bearer token unless unauthenticated exposure is explicitly enabled. ([HTTP authentication and exposure](https://trello-mcp.com/reference/configuration/#http-authentication-and-exposure) · [#261](https://github.com/enthouan/trello-mcp/pull/261))
- HTTP requests from browsers must use a loopback origin or an origin listed in `MCP_ALLOWED_ORIGINS`. ([HTTP authentication and exposure](https://trello-mcp.com/reference/configuration/#http-authentication-and-exposure) · [#261](https://github.com/enthouan/trello-mcp/pull/261))

### Installation

Pull the image from GitHub Container Registry.

```sh
docker pull ghcr.io/enthouan/trello-mcp:1.0.6
```

Supports `linux/amd64` and `linux/arm64`. Follow the installation guide to configure credentials and connect your MCP client. [Docker Compose](https://trello-mcp.com/getting-started/docker/) · [Set up your MCP client](https://trello-mcp.com/getting-started/clients/)

Also available as `docker.io/enthouan/trello-mcp:1.0.6`. [Docker Hub](https://hub.docker.com/r/enthouan/trello-mcp)

### Verification

Image digest — `sha256:<verified-image-digest>`\
Source tag — [v1.0.6](https://github.com/enthouan/trello-mcp/tree/v1.0.6)\
Source commit — [RELEASE_COMMIT_SHA](https://github.com/enthouan/trello-mcp/commit/RELEASE_COMMIT_SHA)

After starting the server, initialize your MCP client and confirm the connected Trello account. [Verify through MCP](https://trello-mcp.com/getting-started/docker/#verify-through-mcp)

---

GitHub displays the following Assets panel below the release body.

**Assets · 2**

- Source code (zip)
- Source code (tar.gz)
