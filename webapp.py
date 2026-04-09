from langchain.agents import create_agent
from langchain_ollama import ChatOllama
from tools.basic import get_weather, web_search, get_time
from tools.math import calculator, addition, division
from ui.streamlit import run

# ----------------------------- LLM Initialization ----------------------------- #
llm = ChatOllama(model="granite4:tiny-h", temperature=0)

# ----------------------------- Agent Creation ----------------------------- #
agent = create_agent(
    model=llm,
    tools=[get_weather, addition, web_search, get_time, calculator, division],
    system_prompt="You are a professional and helpful assistant. Answer as simple as you can."
)
# ----------------------------- Agent Runner ----------------------------- #

run(agent)
