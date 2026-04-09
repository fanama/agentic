from langchain_mcp_adapters.client import MultiServerMCPClient


def init_client():
    client = MultiServerMCPClient(
        {
            "math": {
                "transport": "stdio",  # Local subprocess communication
                "command": "python",
                "args": ["/Users/frakotoasimbola/project/agentic/mcp/math_server.py"],
            },
            "time": {
                "transport": "stdio",  # Local subprocess communication
                "command": "python",
                "args": ["/Users/frakotoasimbola/project/agentic/mcp/time_server.py"],
            }

        }
    )
    print("initialized !")
    return client
