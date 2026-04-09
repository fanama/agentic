
import asyncio
from langchain.agents import create_agent
from langchain_ollama import ChatOllama
from ui.terminal import run


from langchain_mcp_adapters.client import MultiServerMCPClient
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

# ----------------------------- LLM Initialization ----------------------------- #
llm = ChatOllama(model="gemma4:e2b", temperature=0)


# ----------------------------- Agent Creation ----------------------------- #


async def init():

    tools = await client.get_tools()

    agent = create_agent(
        model=llm,
        tools=tools,
        system_prompt="Tu es un assistant professionnel. "
        "Pour toute question relative à l'heure, utilise l'outil 'get_current_time' "
        "car l'heure change à chaque seconde."
    )
    await run(agent)


if __name__ == "__main__":
    asyncio.run(init())
