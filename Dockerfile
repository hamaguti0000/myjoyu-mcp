FROM python:3.12-slim

WORKDIR /app
COPY server.py /app/server.py

# stdio MCP server: reads newline-delimited JSON-RPC on stdin,
# forwards to https://myjoyu.com/mcp, writes responses to stdout.
CMD ["python3", "-u", "/app/server.py"]
