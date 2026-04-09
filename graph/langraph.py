
from typing import Literal, Callable, Dict, Any, List, Optional
import operator
from typing_extensions import TypedDict, Annotated
from langchain.messages import HumanMessage, SystemMessage, ToolMessage, AnyMessage

from langchain_core.tools.structured import StructuredTool

from langchain_ollama import ChatOllama
from langgraph.graph import StateGraph, START, END


class DynamicAgent:
    """
    A dynamic LangGraph-based agent that supports:
      - Runtime tool registration
      - Dynamic node and edge configuration
      - Flexible LLM-driven reasoning and tool use
    """

    class MessagesState(TypedDict):
        messages: Annotated[list[AnyMessage], operator.add]
        llm_calls: int

    def __init__(
        self,
        model_name: str = "granite4:tiny-h",
        temperature: float = 0,
        system_prompt: str = "You are a helpful assistant capable of performing various tasks.",
    ):
        self.model = ChatOllama(model=model_name, temperature=temperature)
        self.system_prompt = system_prompt

        # Containers for tools and graph nodes
        self.tools: Dict[str, Any] = {}
        self.nodes: Dict[str, Callable] = {}
        self.edges: List[tuple] = []
        self.conditional_edges: List[tuple] = []

        # Placeholder for compiled agent
        self.agent = None
        self.model_with_tools = None

    # ---------------------------
    # Tool management
    # ---------------------------

    def register_tool(self, func: Callable, name: Optional[str] = None, description: Optional[str] = None):
        """
        Register a new tool function dynamically.
        If no docstring or description is provided, a generic description is auto-added.
        """
        tool_name = name or func.__name__ or "unnamed_tool"
        desc = description or (
            func.__doc__ if func.__doc__ else f"Tool function '{tool_name}'.")

        # ✅ StructuredTool is the correct way to dynamically create a tool
        wrapped = StructuredTool.from_function(
            func,
            name=tool_name,
            description=desc
        )

        self.tools[wrapped.name] = wrapped
        return wrapped

    def bind_tools(self):
        """Bind currently registered tools to the model."""
        if not self.tools:
            raise ValueError("No tools registered.")
        self.model_with_tools = self.model.bind_tools(
            list(self.tools.values()))

    # ---------------------------
    # Node management
    # ---------------------------
    def add_node(self, name: str, func: Callable):
        """Register a node function."""
        self.nodes[name] = func

    def add_edge(self, start: str, end: str):
        """Add a directed edge between nodes."""
        self.edges.append((start, end))

    def add_conditional_edge(self, start: str, condition_func: Callable, branches: List[str]):
        """Add conditional edges based on a function."""
        self.conditional_edges.append((start, condition_func, branches))

    # ---------------------------
    # Default nodes
    # ---------------------------
    def default_llm_node(self, state: dict):
        """Default LLM node that decides what to do next."""
        return {
            "messages": [
                self.model_with_tools.invoke(
                    [SystemMessage(content=self.system_prompt)
                     ] + state["messages"]
                )
            ],
            "llm_calls": state.get("llm_calls", 0) + 1,
        }

    def default_tool_node(self, state: dict):
        """Default node to perform tool calls."""
        results = []
        last_msg = state["messages"][-1]
        for tool_call in getattr(last_msg, "tool_calls", []):
            tool = self.tools.get(tool_call["name"])
            if not tool:
                raise ValueError(f"Tool '{tool_call['name']}' not found.")
            observation = tool.invoke(tool_call["args"])
            results.append(ToolMessage(content=observation,
                           tool_call_id=tool_call["id"]))
        return {"messages": results}

    def default_continue_condition(self, state: MessagesState) -> Literal["tool_node", END]:
        """Condition: continue if there was a tool call."""
        last_message = state["messages"][-1]
        if getattr(last_message, "tool_calls", None):
            return "tool_node"
        return END

    # ---------------------------
    # Agent compilation
    # ---------------------------
    def compile(self):
        """Compile the dynamic graph into an executable agent."""
        if not self.model_with_tools:
            self.bind_tools()

        graph = StateGraph(self.MessagesState)

        # Add nodes
        for name, func in self.nodes.items():
            graph.add_node(name, func)

        # Add edges
        for start, end in self.edges:
            graph.add_edge(start, end)

        # Add conditional edges
        for start, cond_func, branches in self.conditional_edges:
            graph.add_conditional_edges(start, cond_func, branches)
        result = graph.compile()

        self.agent = result
        return result

    # ---------------------------
    # Run method
    # ---------------------------
    def run(self, prompt: str):
        """Run the compiled agent on a prompt."""
        if not self.agent:
            raise RuntimeError("Agent not compiled. Call compile() first.")

        messages = [HumanMessage(content=prompt)]
        result = self.agent.invoke({"messages": messages})

        # Print results
        for msg in result["messages"]:
            msg.pretty_print()

        return result
