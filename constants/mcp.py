from pathlib import Path

# __file__ est /Users/frakotoasimbola/project/agentic/constants/mcp.py
# .parent est /Users/frakotoasimbola/project/agentic/constants/
# .parent.parent est la racine : /Users/frakotoasimbola/project/agentic/
ROOT_DIR = Path(__file__).parent.parent.absolute()
MCP_DIR = ROOT_DIR / "mcp"

server_names = ["math", "time", "computer",
                "search", "database", "vectorestore"]

servers = {
    name: {
        "transport": "stdio",
        "command": "python",
        "args": [str(MCP_DIR / f"{name}_server.py")],
    }
    for name in server_names
}
