# Basic MCP Server

The `001-basic-mcp` example is a FastMCP server exposing a few basic tools.

## Run

```sh
cd python/projects/mcp-server
uv run python 001-basic-mcp/main.py
```

The MCP endpoint is `http://127.0.0.1:8000/mcp`.

Available tools:

- `add_numbers`
- `reverse_text`
- `current_utc_time`
- `get_server_info`
