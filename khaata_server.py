from mcp.server.fastmcp import FastMCP
import tools

mcp = FastMCP("khata")


@mcp.tool()
def get_balance(name: str) -> dict:
    """Returns how much one customer still owes the shop, with each pending
    debt and its due date. Use for questions like 'Golu ka kitna baaki hai?'."""
    return tools.get_balance(name)

@mcp.tool()
def preview_payment(name: str, amount: float) -> dict:
    """Use when a customer has paid money. Only previews, saves nothing."""
    return tools.preview_payment(name, amount)

@mcp.tool()
def list_late_customers() -> list:
    """Returns every customer whose due date has already passed and who still
    owes money, with their name, due date, amount remaining and how many days
    late. Takes no arguments. Use for questions like 'kiska late hai?' or
    'kis kis ne abhi tak paise nahi diye?'."""
    return tools.late_customers()

from db import get_connection
from pathlib import Path

from notes import find_notes
from save import find_customer

DB_PATH = str(Path(__file__).parent / "khaata.db")

@mcp.tool()
def search_notes(customer_name: str, question: str) -> str:
    """Search the shopkeeper's saved notes about ONE customer.
    Use for questions about habits, promises or remarks that are not exact
    balances, e.g. when someone usually pays or what to keep in mind.
    Do NOT use for balances or dues; use get_balance for those."""
    conn = get_connection()
    customer_id = find_customer(conn, customer_name)
    conn.close()

    if customer_id is None:
        return "CUSTOMER_NOT_FOUND"

    results = find_notes(customer_id, question)
    if not results:
        return "NO_NOTES_FOUND: there are no relevant notes about this customer."
    return "\n".join(f"- {text}" for score, text in results)


if __name__ == "__main__":
    mcp.run()