import asyncio
from typing import Annotated, Sequence, TypedDict

from langchain_ollama import ChatOllama
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
from langchain_core.messages import BaseMessage, HumanMessage

# Import your server config from your existing constants file
from constants.mcp import servers
from langchain_mcp_adapters.client import MultiServerMCPClient

# --- State Definition ---


class AgentState(TypedDict):
    # The 'add_messages' reducer ensures new messages are appended to the history
    messages: Annotated[Sequence[BaseMessage], add_messages]


# --- LLM Initialization ---
llm = ChatOllama(model="gemma4:e4b", temperature=0)


async def init():
    # 1. Initialize MCP Client and get tools
    client = MultiServerMCPClient(servers)
    tools = await client.get_tools()

    # Bind tools to the LLM so it knows how to call them
    llm_with_tools = llm.bind_tools(tools)

    # 2. Define the Node logic
    def call_model(state: AgentState):
        response = llm_with_tools.invoke(state["messages"])
        return {"messages": [response]}

    # 3. Define the Graph
    workflow = StateGraph(AgentState)

    # Add nodes
    workflow.add_node("agent", call_model)
    workflow.add_node("tools", ToolNode(tools))

    # Define edges
    workflow.add_edge(START, "agent")

    # Conditional edge: decide whether to go to tools or end based on tool_calls
    def should_continue(state: AgentState):
        last_message = state["messages"][-1]
        if last_message.tool_calls:
            return "tools"
        return END

    workflow.add_conditional_edges("agent", should_continue)
    workflow.add_edge("tools", "agent")

    # Compile the graph
    app = workflow.compile()

    # 4. Run the Agent
    inputs = {"messages": [HumanMessage(
        content="Quel temps fait-il à vincennes ?")]}
    async for output in app.astream(inputs, stream_mode="updates"):
        for node, value in output.items():
            print(f"\n--- Node: {node} ---")
            last_msg = value["messages"][-1]
            print(
                last_msg.content if last_msg.content else f"Calling tools: {last_msg.tool_calls}")

if __name__ == "__main__":
    asyncio.run(init())
