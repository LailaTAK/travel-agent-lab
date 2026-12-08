from mcp.server.fastmcp import FastMCP

mcp = FastMCP("budget-tools", port=3333)

DAILY_COST_USD = {
    "barcelona": 180,
    "paris": 220,
    "rome": 170,
    "london": 250,
    "tokyo": 200,
}

@mcp.tool()
def estimate_budget(destination: str, days: int) -> float:
    """Estimate the total travel budget in USD for a destination and number of days."""
    daily = DAILY_COST_USD.get(destination.lower(), 150)
    return float(daily * days)

if __name__ == "__main__":
    mcp.run(transport="streamable-http")