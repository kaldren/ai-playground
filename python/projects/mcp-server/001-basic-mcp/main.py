from datetime import datetime, timezone

from fastmcp import FastMCP


mcp = FastMCP("Basic MCP Server")


@mcp.tool
def add_numbers(a: float, b: float) -> float:
    """Add two numbers."""
    return a + b


@mcp.tool
def reverse_text(text: str) -> str:
    """Reverse a string."""
    return text[::-1]


@mcp.tool
def current_utc_time() -> str:
    """Return the current UTC time in ISO 8601 format."""
    return datetime.now(timezone.utc).isoformat()


@mcp.tool
def get_server_info() -> dict[str, str]:
    """Return basic information about this MCP server."""
    return {
        "name": "001-basic-mcp",
        "description": "A basic FastMCP server with example tools",
        "transport": "streamable HTTP",
    }


if __name__ == "__main__":
    mcp.run(
        transport="streamable-http",
        host="127.0.0.1",
        port=8000,
        path="/mcp",
    )
