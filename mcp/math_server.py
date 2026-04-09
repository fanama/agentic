from fastmcp import FastMCP

mcp = FastMCP("Math")


@mcp.tool()
def add(a: float, b: float) -> float:
    """Add two numbers."""
    return a + b


@mcp.tool()
def subtract(a: float, b: float) -> float:
    """Subtract b from a."""
    return a - b


@mcp.tool()
def multiply(a: float, b: float) -> float:
    """Multiply two numbers."""
    return a * b


@mcp.tool()
def divide(a: float, b: float) -> float | str:
    """Divide a by b. Returns an error message if dividing by zero."""
    if b == 0:
        return "Error: Division by zero is not allowed."
    return a / b


@mcp.tool()
def power(a: float, b: float) -> float:
    """Raise a to the power of b."""
    return a ** b


@mcp.tool()
def modulo(a: float, b: float) -> float:
    """Return the remainder of a divided by b."""
    return a % b


if __name__ == "__main__":
    mcp.run(transport="stdio")
