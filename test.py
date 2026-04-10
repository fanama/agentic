
import asyncio
from langchain.agents import create_agent
from langchain_ollama import ChatOllama

from constants.mcp import servers

from langchain_mcp_adapters.client import MultiServerMCPClient
client = MultiServerMCPClient(
    servers
)

# ----------------------------- LLM Initialization ----------------------------- #
llm = ChatOllama(model="gemma4:e4b", temperature=0, reasoning=False)


# ----------------------------- Agent Creation ----------------------------- #


async def init():

    tools = await client.get_tools()

    agent = create_agent(
        model=llm,
        tools=tools,
        system_prompt="Tu es un assistant professionnel. "
    )
    res = await agent.ainvoke({"messages": [{"role": "user", "content": "what is 2+2"}]})

    response = res['messages'][-1].content
    print(response)


if __name__ == "__main__":
    asyncio.run(init())
