from langchain.agents import create_agent
import asyncio
from langchain_ollama import ChatOllama
from ui.desktop import run
from langchain_mcp_adapters.client import MultiServerMCPClient
from constants.mcp import servers

client = MultiServerMCPClient(
    servers
)

# ----------------------------- LLM Initialization ----------------------------- #
llm = ChatOllama(model="gemma4:e2b", temperature=0, reasoning=False)


async def start():

    tools = await client.get_tools()

    agent = create_agent(
        model=llm,
        tools=tools,
        system_prompt="Tu es un assistant professionnel. "
        "Pour toute question relative à l'heure, utilise l'outil 'get_current_time' "
        "car l'heure change à chaque seconde.",
    )
    await run(agent)


if __name__ == "__main__":
    asyncio.run(start())
