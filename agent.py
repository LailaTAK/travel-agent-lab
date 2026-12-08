import asyncio
from langchain_ollama import ChatOllama
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain.agents import create_agent

MODEL = "llama3.2"
SERVER = {"travel": {"url": "http://localhost:3333/mcp", "transport": "streamable_http"}}

SYSTEM_PROMPT = """You are a travel planning agent. Call ONE tool at a time and wait for its result before the next call. Never invent numbers; always pass real values from earlier tool results.

Follow these steps in order:
1. Call search_destination with the city.
2. Call estimate_budget with the city and number of days.
3. Call get_weather with the city and the season.
4. If the user wants a currency other than USD, call convert_currency using the NUMBER returned by estimate_budget as the amount.
5. Write a day-by-day plan using only the attractions returned by search_destination. Include the budget and weather.

Do not mention prices for tickets or anything else that the tools did not return."""

CRITIC_PROMPT = """You are a strict critic of travel itineraries.
Rules: (1) the plan only uses attractions from the attractions list; (2) it includes a budget and weather notes; (3) it has one section per day.
Reply with exactly 'APPROVED' or 'REJECTED: <short reason>'.

Attractions list:
{attractions}

Plan:
{plan}"""


def _text(content):
    if isinstance(content, list):
        return " ".join(b.get("text", "") for b in content if isinstance(b, dict))
    return str(content)


def _inspect(messages):
    """Extract tool calls (with results), the budget, the number of days and the attractions."""
    calls, results = [], {}
    budget, days, attractions = None, None, ""
    for m in messages:
        for c in getattr(m, "tool_calls", None) or []:
            calls.append({"id": c.get("id"), "tool": c["name"], "args": c["args"]})
            if c["name"] == "estimate_budget":
                try:
                    days = int(float(c["args"].get("days")))
                except (TypeError, ValueError):
                    pass
        if getattr(m, "type", "") == "tool":
            results[m.tool_call_id] = _text(m.content)
            if m.name == "estimate_budget":
                try:
                    budget = float(_text(m.content))
                except ValueError:
                    pass
            if m.name == "search_destination":
                attractions = _text(m.content)
    for c in calls:
        c["result"] = results.get(c["id"], "")
    return calls, budget, days, attractions


async def run_travel_agent(user_request: str, max_budget: float | None = None, max_attempts: int = 3):
    client = MultiServerMCPClient(SERVER)
    tools = await client.get_tools()
    llm = ChatOllama(model=MODEL, temperature=0)
    planner = create_agent(llm, tools, system_prompt=SYSTEM_PROMPT)

    request, all_calls = user_request, []
    for attempt in range(1, max_attempts + 1):
        # Planner agent: picks and calls the MCP tools
        result = await planner.ainvoke({"messages": [("user", request)]})
        plan = _text(result["messages"][-1].content)
        calls, budget, days, attractions = _inspect(result["messages"])
        all_calls += [{**c, "attempt": attempt} for c in calls]

        # Critic agent (Exercise 2): validates the itinerary
        verdict = _text((await llm.ainvoke(
            CRITIC_PROMPT.format(attractions=attractions, plan=plan))).content).strip()

        # Budget enforcement (Exercise 3): re-plan automatically
        feedback = None
        if max_budget and budget and budget > max_budget:
            daily = budget / days if days else 0
            new_days = int(max_budget // daily) if daily else 0
            if new_days < 1:
                verdict = f"REJECTED: budget limit of {max_budget} USD is too low for this destination."
                break
            feedback = (f"The budget limit is {max_budget} USD but the estimate was {budget} USD. "
                        f"Re-plan this as a {new_days}-day trip.")
        elif verdict.upper().startswith("REJECTED"):
            feedback = f"A critic rejected the previous plan: {verdict}. Fix this problem."

        if feedback is None or attempt == max_attempts:
            break
        request = f"{user_request}\n{feedback}"

    return {"plan": plan, "tool_calls": all_calls, "verdict": verdict,
            "budget": budget, "attempts": attempt}