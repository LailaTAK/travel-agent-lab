import asyncio
from langchain_mcp_adapters.client import MultiServerMCPClient

async def main():
    client = MultiServerMCPClient({
        "travel": {"url": "http://localhost:3333/mcp", "transport": "streamable_http"}
    })
    tools = await client.get_tools()
    for t in tools:
        print("-", t.name)

asyncio.run(main())