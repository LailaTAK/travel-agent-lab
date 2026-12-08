import asyncio
from langchain_mcp_adapters.client import MultiServerMCPClient

async def main():
    client = MultiServerMCPClient({
        "budget": {"url": "http://localhost:3333/mcp", "transport": "streamable_http"}
    })
    tools = await client.get_tools()
    print("Discovered tools:", [t.name for t in tools])
    print("Result:", await tools[0].ainvoke({"destination": "Barcelona", "days": 5}))

asyncio.run(main())