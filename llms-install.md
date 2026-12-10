# myjoyu MCP — install instructions for Cline

myjoyu is a remote MCP server (Streamable HTTP, no authentication).
Japanese adult video database: performers, works, price history. Adults only (18+).

Add this to Cline's MCP settings (`cline_mcp_settings.json`):

```json
{
  "mcpServers": {
    "myjoyu": {
      "type": "streamableHttp",
      "url": "https://myjoyu.com/mcp",
      "disabled": false,
      "autoApprove": []
    }
  }
}
```

No API key, environment variables, or local installation required.
Tools: `search_actresses`, `get_actress`, `search_works`, `get_work`, `get_price_history`.
Docs: https://myjoyu.com/api/docs
