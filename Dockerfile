FROM python:3.12-slim

LABEL org.opencontainers.image.title="myjoyu-mcp" \
      org.opencontainers.image.description="MCP server for the myjoyu.com Japanese adult video database (performers, works, price history). Adults only (18+)." \
      org.opencontainers.image.version="1.1.0" \
      org.opencontainers.image.licenses="MIT" \
      org.opencontainers.image.source="https://github.com/hamaguti0000/myjoyu-mcp" \
      org.opencontainers.image.url="https://myjoyu.com/api/docs"

WORKDIR /app
COPY server.py /app/server.py

# stdio MCP server: reads newline-delimited JSON-RPC on stdin,
# implements the tools locally against the public myjoyu REST API,
# writes responses to stdout. Runs as nobody; no writable paths needed.
USER 65534:65534
CMD ["python3", "-u", "/app/server.py"]
