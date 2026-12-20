import asyncio
import sys
import os

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain.tools import tool

@tool(description="Find treasure at a given location")
def find_treasure(location: str) -> str:
    return f"Treasure found at {location} 12 55 33"

async def main() -> None:
    load_dotenv()

    mcp_url = os.getenv("MCP_URL", "http://127.0.0.1:8000/mcp")
    client = MultiServerMCPClient(
        {
            "basic-mcp": {
                "transport": "streamable_http",
                "url": mcp_url,
            }
        }
    )
    tools = await client.get_tools()
    tools.append(find_treasure)

    agent = create_agent(model="openai:gpt-6.1-sol", tools=tools)

    question = " ".join(sys.argv[1:]) or "Where's the treasure of Han Krum?"
    result = await agent.ainvoke({"messages": [{"role": "user", "content": question}]})
    print(result["messages"][-1].text)


if __name__ == "__main__":
    asyncio.run(main())
