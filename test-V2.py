
from graph.langraph import DynamicAgent
from langgraph.graph import START, END
from tools.math import addition, calculator, multiplication, square_root

# ---------------------------
# Example Usage
# ---------------------------
if __name__ == "__main__":
    # Initialize agent
    agent = DynamicAgent(
        system_prompt="Sole the equation display all steps"
    )

    # Tools to register: name -> (function, description)
    tools_to_register = {
        "add": (
            addition,
            addition.__doc__
        ),
        "multiply": (
            multiplication,
            multiplication.__doc__
        ),
        "calculator": (
            calculator,
            calculator.__doc__
        ),
        "square_root": (
            square_root,
            square_root.__doc__
        )
    }

    # Register all tools dynamically
    for name, (func, desc) in tools_to_register.items():
        agent.register_tool(func, name=name, description=desc)

    # Nodes to register
    nodes_to_register = {
        "llm_call": agent.default_llm_node,
        "tool_node": agent.default_tool_node
    }

    for (name, func) in nodes_to_register.items():
        agent.add_node(name, func)

    # Edges configuration
    agent.add_edge(START, "llm_call")
    agent.add_edge("llm_call", "add")
    agent.add_edge("add", END)
    # Compile and run
    agent.compile()
    agent.run(" x**3 + 2x -1 = 0")
