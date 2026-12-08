from mcp.server.fastmcp import FastMCP

mcp = FastMCP("travel-tools", port=3333)

# ---------- Destination Search (travel-search-mcp) ----------
ATTRACTIONS = {
    "barcelona": [
        "Sagrada Familia (indoor/outdoor)",
        "Park Guell (outdoor)",
        "Gothic Quarter walking tour (outdoor)",
        "Picasso Museum (indoor)",
        "Barceloneta Beach (outdoor)",
        "La Boqueria Market (indoor)",
        "Casa Batllo (indoor)",
    ],
    "paris": [
        "Eiffel Tower (outdoor)",
        "Louvre Museum (indoor)",
        "Montmartre (outdoor)",
        "Musee d'Orsay (indoor)",
        "Seine river cruise (outdoor)",
    ],
    "rome": [
        "Colosseum (outdoor)",
        "Vatican Museums (indoor)",
        "Trevi Fountain (outdoor)",
        "Roman Forum (outdoor)",
        "Pantheon (indoor)",
    ],
}

@mcp.tool()
def search_destination(destination: str) -> list[str]:
    """List tourist attractions and activities for a destination city."""
    return ATTRACTIONS.get(
        destination.lower(),
        ["City center walk (outdoor)", "Local history museum (indoor)", "Local food market (indoor)"],
    )

# ---------- Budget Calculator (finance-mcp) ----------
DAILY_COST_USD = {"barcelona": 180, "paris": 220, "rome": 170, "london": 250, "tokyo": 200}

@mcp.tool()
def estimate_budget(destination: str, days: int) -> float:
    """Estimate the total travel budget in USD for a destination and number of days."""
    daily = DAILY_COST_USD.get(destination.lower(), 150)
    return float(daily * days)

# ---------- Weather Tool (weather-mcp) ----------
WEATHER = {
    "barcelona": {"winter": "Mild, 8-14C, some rain", "spring": "Pleasant, 12-20C", "summer": "Hot, 24-30C, sunny", "autumn": "Warm, 15-23C, occasional storms"},
    "paris": {"winter": "Cold, 2-7C, rainy", "spring": "Mild, 8-17C, showers", "summer": "Warm, 17-25C", "autumn": "Cool, 8-16C, rainy"},
    "rome": {"winter": "Cool, 4-12C, rainy", "spring": "Mild, 10-20C", "summer": "Hot, 20-32C, dry", "autumn": "Warm, 12-24C, rainy"},
}

@mcp.tool()
def get_weather(destination: str, season: str) -> str:
    """Get typical weather for a destination in a season (winter, spring, summer, autumn)."""
    city = WEATHER.get(destination.lower())
    if not city:
        return "No weather data available for this destination."
    return city.get(season.lower(), "Unknown season. Use winter, spring, summer or autumn.")

# ---------- Currency Converter (currency-mcp) ----------
RATES_PER_USD = {"USD": 1.0, "EUR": 0.92, "GBP": 0.79, "JPY": 150.0, "MAD": 10.0}

@mcp.tool()
def convert_currency(amount: float, from_currency: str, to_currency: str) -> float:
    """Convert an amount between USD, EUR, GBP, JPY and MAD."""
    src = RATES_PER_USD.get(from_currency.upper())
    dst = RATES_PER_USD.get(to_currency.upper())
    if src is None or dst is None:
        raise ValueError("Supported currencies: USD, EUR, GBP, JPY, MAD")
    return round(amount / src * dst, 2)

# ---------- Calculator Tool (calculator-mcp) ----------
@mcp.tool()
def calculate(a: float, operation: str, b: float) -> float:
    """Do arithmetic. operation must be one of: add, subtract, multiply, divide."""
    if operation == "add":
        return a + b
    if operation == "subtract":
        return a - b
    if operation == "multiply":
        return a * b
    if operation == "divide":
        if b == 0:
            raise ValueError("Cannot divide by zero")
        return a / b
    raise ValueError("operation must be add, subtract, multiply or divide")

if __name__ == "__main__":
    mcp.run(transport="streamable-http")