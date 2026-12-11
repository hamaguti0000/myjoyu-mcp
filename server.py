#!/usr/bin/env python3
"""myjoyu MCP server (stdio).

A self-contained Model Context Protocol server for myjoyu.com, a database of
Japanese adult video performers and works with recorded price history.

The tool definitions and the JSON-RPC handling live in this file. Tool calls
are executed locally by querying the public myjoyu REST API
(https://myjoyu.com/api/v1/...), which is free and needs no authentication.
This server does not relay to any remote MCP endpoint.

Transport: newline-delimited JSON-RPC 2.0 over stdin/stdout.
Only the Python standard library is used.

Environment:
    MYJOYU_API_BASE  Override the API base URL
                     (default: https://myjoyu.com/api/v1).
"""

import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

API_BASE = os.environ.get("MYJOYU_API_BASE", "https://myjoyu.com/api/v1").rstrip("/")
USER_AGENT = "myjoyu-mcp/1.1.0 (+https://github.com/hamaguti0000/myjoyu-mcp)"
TIMEOUT_SECONDS = 30

SERVER_INFO = {"name": "myjoyu", "version": "1.1.0"}
DEFAULT_PROTOCOL_VERSION = "2024-11-05"

# ---------------------------------------------------------------------------
# Tool definitions (kept in this repository; mirrors the public REST API)
# ---------------------------------------------------------------------------

TOOLS = [
    {
        "name": "search_actresses",
        "description": (
            "Search performers by name prefix (stage name or reading; "
            "kana variants accepted). Returns matching performers with "
            "profile fields and their myjoyu.com page URL."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "q": {
                    "type": "string",
                    "description": "Name prefix, e.g. a stage name or its kana reading.",
                },
                "limit": {
                    "type": "integer",
                    "description": "Maximum number of results (1-50, default 20).",
                    "minimum": 1,
                    "maximum": 50,
                    "default": 20,
                },
            },
            "required": ["q"],
        },
    },
    {
        "name": "get_actress",
        "description": (
            "Get a performer's profile and number of works by id. "
            "Use search_actresses to find the id."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "id": {
                    "type": "integer",
                    "description": "Performer id as returned by search_actresses.",
                },
            },
            "required": ["id"],
        },
    },
    {
        "name": "search_works",
        "description": (
            "Search works by product code (zero-padding variants accepted, "
            "e.g. JUQ-545) or title prefix. Returns matching works with "
            "release date, review stats, and their myjoyu.com page URL."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "q": {
                    "type": "string",
                    "description": "Product code or title prefix.",
                },
                "limit": {
                    "type": "integer",
                    "description": "Maximum number of results (1-50, default 20).",
                    "minimum": 1,
                    "maximum": 50,
                    "default": 20,
                },
            },
            "required": ["q"],
        },
    },
    {
        "name": "get_work",
        "description": (
            "Get work details, performers, and current price per delivery "
            "format by id. Use search_works to find the id."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "id": {
                    "type": "integer",
                    "description": "Work id as returned by search_works.",
                },
            },
            "required": ["id"],
        },
    },
    {
        "name": "get_price_history",
        "description": (
            "Get the recorded price history of a work per delivery format, "
            "thinned to daily points (about 200 points max)."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "id": {
                    "type": "integer",
                    "description": "Work id as returned by search_works.",
                },
            },
            "required": ["id"],
        },
    },
]


# ---------------------------------------------------------------------------
# Tool execution against the public REST API
# ---------------------------------------------------------------------------

class ToolError(Exception):
    pass


def _api_get(path, params=None):
    url = API_BASE + path
    if params:
        url += "?" + urllib.parse.urlencode(params)
    request = urllib.request.Request(
        url,
        headers={"Accept": "application/json", "User-Agent": USER_AGENT},
    )
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            body = response.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")[:500]
        raise ToolError(f"myjoyu API returned HTTP {exc.code}: {detail}") from exc
    except urllib.error.URLError as exc:
        raise ToolError(f"Could not reach the myjoyu API: {exc.reason}") from exc
    try:
        return json.loads(body)
    except json.JSONDecodeError as exc:
        raise ToolError("myjoyu API returned a non-JSON response.") from exc


def _require_string(arguments, name):
    value = arguments.get(name)
    if not isinstance(value, str) or not value.strip():
        raise ToolError(f"Argument '{name}' is required and must be a non-empty string.")
    return value


def _require_id(arguments):
    value = arguments.get("id")
    if isinstance(value, bool) or not isinstance(value, int):
        raise ToolError("Argument 'id' is required and must be an integer.")
    return value


def _limit(arguments):
    value = arguments.get("limit", 20)
    if isinstance(value, bool) or not isinstance(value, int):
        raise ToolError("Argument 'limit' must be an integer.")
    return max(1, min(50, value))


def call_tool(name, arguments):
    """Execute one tool locally and return the API payload as a dict."""
    if not isinstance(arguments, dict):
        arguments = {}
    if name == "search_actresses":
        return _api_get(
            "/actresses/search",
            {"q": _require_string(arguments, "q"), "limit": _limit(arguments)},
        )
    if name == "get_actress":
        return _api_get(f"/actresses/{_require_id(arguments)}")
    if name == "search_works":
        return _api_get(
            "/works/search",
            {"q": _require_string(arguments, "q"), "limit": _limit(arguments)},
        )
    if name == "get_work":
        return _api_get(f"/works/{_require_id(arguments)}")
    if name == "get_price_history":
        return _api_get(f"/works/{_require_id(arguments)}/price-history")
    raise ToolError(f"Unknown tool: {name}")


# ---------------------------------------------------------------------------
# JSON-RPC / MCP handling
# ---------------------------------------------------------------------------

def handle(message):
    """Handle one JSON-RPC message. Returns a response dict or None."""
    method = message.get("method")
    msg_id = message.get("id")
    params = message.get("params") or {}

    if method == "initialize":
        result = {
            "protocolVersion": params.get("protocolVersion", DEFAULT_PROTOCOL_VERSION),
            "capabilities": {"tools": {"listChanged": False}},
            "serverInfo": SERVER_INFO,
            "instructions": (
                "Search Japanese adult video performers and works, and look up "
                "recorded price history, via the myjoyu.com database. Adults "
                "only (18+). Link back to the page URL included in results."
            ),
        }
        return _result(msg_id, result)

    if method in ("notifications/initialized", "notifications/cancelled"):
        return None

    if method == "ping":
        return _result(msg_id, {})

    if method == "tools/list":
        return _result(msg_id, {"tools": TOOLS})

    if method == "tools/call":
        name = params.get("name")
        arguments = params.get("arguments") or {}
        try:
            payload = call_tool(name, arguments)
        except ToolError as exc:
            return _result(
                msg_id,
                {
                    "content": [{"type": "text", "text": str(exc)}],
                    "isError": True,
                },
            )
        return _result(
            msg_id,
            {
                "content": [
                    {
                        "type": "text",
                        "text": json.dumps(payload, ensure_ascii=False),
                    }
                ],
                "structuredContent": payload if isinstance(payload, dict) else {"result": payload},
                "isError": False,
            },
        )

    if msg_id is None:
        return None
    return {
        "jsonrpc": "2.0",
        "id": msg_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def _result(msg_id, result):
    return {"jsonrpc": "2.0", "id": msg_id, "result": result}


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            message = json.loads(line)
        except json.JSONDecodeError:
            continue
        try:
            response = handle(message)
        except Exception as exc:  # keep the server alive on unexpected errors
            response = {
                "jsonrpc": "2.0",
                "id": message.get("id"),
                "error": {"code": -32603, "message": f"Internal error: {exc}"},
            }
        if response is not None:
            sys.stdout.write(json.dumps(response, ensure_ascii=False) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
