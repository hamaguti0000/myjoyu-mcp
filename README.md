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
