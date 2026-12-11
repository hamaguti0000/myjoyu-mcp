# myjoyu MCP Server

Japanese adult video database: performers, works, price history.

A remote [Model Context Protocol](https://modelcontextprotocol.io) server and REST API for [myjoyu.com](https://myjoyu.com), a database of Japanese adult video performers and works with recorded price history across stores. Free, no authentication. Adults only (18+).

## MCP endpoint

```
https://myjoyu.com/mcp
```

Streamable HTTP transport. No API key required.

### Configuration example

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

For clients that only support stdio servers, use `mcp-remote`:

```json
{
  "mcpServers": {
    "myjoyu": {
      "command": "npx",
      "args": ["-y", "mcp-remote", "https://myjoyu.com/mcp"]
    }
  }
}
```

## Tools

| Tool | Description |
| --- | --- |
| `search_actresses` | Search performers by name prefix (stage name or reading; kana variants accepted) |
| `get_actress` | Performer profile and number of works by id |
| `search_works` | Search works by product code (zero-padding variants accepted, e.g. `JUQ-545`) or title prefix |
| `get_work` | Work details, performers, and current price per delivery format |
| `get_price_history` | Recorded price history of a work per delivery format, thinned to daily points |

## REST API

- Base: `https://myjoyu.com/api/v1/`
- OpenAPI 3.1: https://myjoyu.com/api/v1/openapi.json
- Documentation: https://myjoyu.com/api/docs

## Notes

- Prefix search only; results are capped and there is no total-count field.
- Please keep request volume moderate (rate limit applies).
- Please link back to the page URL included in each response.
- Data is reference information and may be incomplete or out of date.

## Run locally (stdio)

This repository also contains a dependency-free Python stdio server
(`server.py`) that forwards JSON-RPC messages to the remote endpoint above.
It requires only Python 3.9+ (standard library only).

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

Set `MYJOYU_MCP_URL` to override the remote endpoint.

## License

MIT. See [LICENSE](LICENSE).
