import asyncio
from agent import SYSTEM_PROMPT
from langchain_ollama import ChatOllama
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain.agents import create_agent

async def main():
    client = MultiServerMCPClient({
        "travel": {"url": "http://localhost:3333/mcp", "transport": "streamable_http"}
    })
    tools = await client.get_tools()
    agent = create_agent(ChatOllama(model="llama3.2", temperature=0), tools, system_prompt=SYSTEM_PROMPT)
    result = await agent.ainvoke({"messages": [("user",
        "Plan a 5-day trip to Barcelona in summer. Show the budget in euros.")]})
    for m in result["messages"]:
        for call in getattr(m, "tool_calls", []) or []:
            print("TOOL CALL:", call["name"], call["args"])
    print()
    print(result["messages"][-1].content)

asyncio.run(main())