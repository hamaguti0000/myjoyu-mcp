FROM python:3.12-slim

WORKDIR /app
COPY server.py /app/server.py

# stdio MCP server: reads newline-delimited JSON-RPC on stdin,
# implements the tools locally against the public myjoyu REST API,
# writes responses to stdout.
CMD ["python3", "-u", "/app/server.py"]
