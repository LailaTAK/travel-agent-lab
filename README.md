# Agentic Travel Planning Assistant (LangChain + MCP)

An agentic AI travel planner built with LangChain, the Model Context Protocol (MCP), a local Ollama LLM (llama3.2) and a Streamlit GUI. Given a request such as "Plan a 5-day trip to Barcelona with an estimated budget and suggested activities", the agent decides which external tools to call, gathers the results and writes a day-by-day plan.

## Architecture

```
Streamlit GUI -> LangChain Coordinator Agent <-> LLM (Ollama llama3.2)
                          |
                    MCP tool server
```

- **Streamlit GUI** (`app.py`): takes the trip request and an optional max budget; shows the plan, the critic verdict and every tool call.
- **Coordinator agent** (`agent.py`): a LangChain agent (`create_agent`) that interprets the request, selects tools autonomously and aggregates the outputs.
- **MCP server** (`travel_server.py`): exposes the tools over streamable HTTP. The agent discovers them at runtime through `langchain-mcp-adapters`, so it is decoupled from the tool implementations.

## MCP tools

| Tool | Purpose | Lab server name |
|---|---|---|
| `search_destination` | Attractions and activities for a city | travel-search-mcp |
| `estimate_budget` | Total cost in USD from city and days | finance-mcp |
| `get_weather` | Typical weather for a city and season | weather-mcp |
| `convert_currency` | Convert between USD, EUR, GBP, JPY, MAD | currency-mcp |
| `calculate` | Add, subtract, multiply, divide | calculator-mcp |

For simplicity all five tools run in one MCP server, each with its own sample data (no API keys needed). They can be split into five servers without changing the agent code.

## Features

- **Autonomous tool selection:** the LLM decides when to search, estimate, check weather or convert currency.
- **Exercise 1:** every tool call, with arguments and result, is shown in the GUI.
- **Exercise 2 (critic):** a second LLM pass checks that the plan only uses attractions returned by the tool and includes budget and weather.
- **Exercise 3 (budget constraint):** if the estimate exceeds the user's max budget, the agent re-plans automatically with fewer days (up to 3 attempts).

## Setup

```bash
python -m venv venv
venv\Scripts\Activate.ps1        # Windows PowerShell
pip install -r requirements.txt
ollama pull llama3.2
```

## Run

1. Start the MCP server (terminal 1):
   ```bash
   python travel_server.py
   ```
2. Start the GUI (terminal 2):
   ```bash
   streamlit run app.py
   ```

## Project files

- `travel_server.py`: MCP server with the five tools
- `agent.py`: coordinator agent, critic and budget re-planning
- `app.py`: Streamlit GUI
- `test_llm.py`, `test_tools.py`, `test_budget.py`, `agent_trace.py`: small scripts used to verify each stage

## Known limitations

llama3.2 (3B) is a small model. It sometimes calls tools in the wrong order or passes a wrong value from one tool to the next (for example a made-up amount to `convert_currency`). The system prompt forces one call at a time to reduce this. A larger model (for example llama3.1 8B or an OpenAI model) is more reliable.

## Discussion questions

**Why is MCP preferable to hard-coded tool calls?**
MCP gives a standard way to discover and call tools. The agent lists the available tools at runtime, so tools can be added, replaced or moved to other servers without changing the agent code. Tools are reusable across agents and frameworks.

**Where does autonomy emerge in this system?**
In the LLM's choices: which tools to call, in what order, with what arguments, whether weather or currency conversion is relevant, and when to stop and write the final answer. The critic and budget loop add autonomy by letting the system re-plan without human input.

**What are the security implications of tool-using agents?**
Agents act on external systems, so risks include prompt injection through tool outputs, tools with too many permissions, leaking sensitive data to tools or servers, untrusted MCP servers, and wrong tool arguments from model mistakes. Mitigations: least-privilege tools, input validation, authentication on MCP servers, human approval for sensitive actions, and logging every tool call.