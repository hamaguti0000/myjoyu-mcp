# myjoyu MCP Server

[![hamaguti0000/myjoyu-mcp MCP server](https://glama.ai/mcp/servers/hamaguti0000/myjoyu-mcp/badges/score.svg)](https://glama.ai/mcp/servers/hamaguti0000/myjoyu-mcp)

Japanese adult video database: performers, works, price history.

A [Model Context Protocol](https://modelcontextprotocol.io) server for
[myjoyu.com](https://myjoyu.com), a database of Japanese adult video
performers and works with recorded price history across stores. Free, no
authentication. Adults only (18+).

This repository contains a self-contained stdio MCP server (`server.py`,
Python standard library only). The tool definitions and JSON-RPC handling
are implemented locally in this repository; tool calls query the public
myjoyu REST API (`https://myjoyu.com/api/v1/...`) directly.

## Run locally (stdio)

```sh
python3 server.py
```

Or with Docker:

```sh
docker build -t myjoyu-mcp .
docker run -i --rm myjoyu-mcp
```

MCP client configuration (stdio):

```json
{
  "mcpServers": {
    "myjoyu": {
      "command": "docker",
      "args": ["run", "-i", "--rm", "myjoyu-mcp"]
    }
  }
}
```

Set `MYJOYU_API_BASE` to override the API base URL
(default: `https://myjoyu.com/api/v1`).

## Package definitions

This repository also contains package definitions for distribution
registries. Publishing to a registry is done by the maintainer; if a
registry page for a package does not exist yet, use the source, Docker,
or hosted options above/below instead.

- Python (`pyproject.toml`, package name `myjoyu-mcp`): builds a wheel
  that installs a `myjoyu-mcp` command. No dependencies beyond the
  Python 3 standard library.
- npm (`package.json`, package name `myjoyu-mcp`): the `myjoyu-mcp`
  command is a small Node.js launcher (`bin/myjoyu-mcp.js`) that starts
  `server.py`, so Python 3 must be installed and on `PATH`. Node.js 18+
  is required for the launcher itself.
- Docker (`Dockerfile`): builds a self-contained image; the image name
  on a registry depends on the publisher's registry account/namespace.

## Tools

| Tool | Description |
| --- | --- |
| `search_actresses` | Search performers by name prefix (stage name or reading; kana variants accepted) |
| `get_actress` | Performer profile and number of works by id |
| `search_works` | Search works by product code (zero-padding variants accepted, e.g. `JUQ-545`) or title prefix |
| `get_work` | Work details, performers, and current price per delivery format |
| `get_price_history` | Recorded price history of a work per delivery format, thinned to daily points |

## REST API

The tools are backed by the public REST API, which can also be used
directly:

- Base: `https://myjoyu.com/api/v1/`
- OpenAPI 3.1: https://myjoyu.com/api/v1/openapi.json
- Documentation: https://myjoyu.com/api/docs

## Hosted endpoint

myjoyu.com also offers a hosted MCP endpoint for clients that prefer not
to run a local server:

```
https://myjoyu.com/mcp
```

Streamable HTTP transport. No API key required.

```json
{
  "mcpServers": {
    "myjoyu": {
      "type": "http",
      "url": "https://myjoyu.com/mcp"
    }
  }
}
```

## Notes

- Prefix search only; results are capped and there is no total-count field.
- Please keep request volume moderate (rate limit applies).
- Please link back to the page URL included in each response.
- Data is reference information and may be incomplete or out of date.

## Gemini CLI extension

This repository is also a [Gemini CLI](https://geminicli.com) extension.
Install it from GitHub (requires `git`):

```sh
gemini extensions install https://github.com/hamaguti0000/myjoyu-mcp
```

Then restart Gemini CLI. The `gemini-extension.json` manifest at the
repository root registers the `myjoyu` MCP server, pointing at the hosted
Streamable HTTP endpoint `https://myjoyu.com/mcp` — no local server process
and no API key are required. The tools listed above (`search_actresses`,
`get_actress`, `search_works`, `get_work`, `get_price_history`) become
available in Gemini CLI. Adults only (18+).

Update or remove it with:

```sh
gemini extensions update myjoyu-mcp
gemini extensions uninstall myjoyu-mcp
```

## License

MIT. See [LICENSE](LICENSE).
