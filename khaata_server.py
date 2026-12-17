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


if __name__ == "__main__":
    mcp.run()