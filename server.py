#!/usr/bin/env python3
"""myjoyu MCP server (stdio).

A dependency-free stdio proxy for the remote myjoyu MCP server at
https://myjoyu.com/mcp (Streamable HTTP). Each newline-delimited
JSON-RPC message received on stdin is forwarded to the remote endpoint
and the response is written back to stdout, one JSON object per line.

Tools (served by the remote endpoint):
  search_actresses, get_actress, search_works, get_work, get_price_history

Environment:
  MYJOYU_MCP_URL  Override the remote endpoint (default https://myjoyu.com/mcp).

Adults only (18+). Free, no authentication.
"""

import json
import os
import sys
import urllib.error
import urllib.request

ENDPOINT = os.environ.get("MYJOYU_MCP_URL", "https://myjoyu.com/mcp")
TIMEOUT = 60


def forward(message):
    """POST one JSON-RPC message; return the response dict or None."""
    body = json.dumps(message).encode("utf-8")
    request = urllib.request.Request(
        ENDPOINT,
        data=body,
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
            "User-Agent": "myjoyu-mcp-stdio/1.0.0",
        },
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
        raw = response.read().decode("utf-8", errors="replace").strip()
    if not raw:
        return None
    content_type = response.headers.get_content_type()
    if content_type == "text/event-stream":
        # Take the last data: line that parses as JSON.
        result = None
        for line in raw.splitlines():
            if line.startswith("data:"):
                payload = line[5:].strip()
                if payload:
                    try:
                        result = json.loads(payload)
                    except json.JSONDecodeError:
                        pass
        return result
    return json.loads(raw)


def main():
    out = sys.stdout
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            message = json.loads(line)
        except json.JSONDecodeError:
            continue
        is_notification = "id" not in message
        try:
            response = forward(message)
        except Exception as exc:  # network / HTTP / parse errors
            if is_notification:
                continue
            response = {
                "jsonrpc": "2.0",
                "id": message.get("id"),
                "error": {"code": -32603, "message": f"upstream error: {exc}"},
            }
        if response is None:
            continue
        out.write(json.dumps(response, ensure_ascii=False) + "\n")
        out.flush()


if __name__ == "__main__":
    main()
