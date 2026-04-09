
from graph.langraph import DynamicAgent
from langgraph.graph import START, END
from tools.math import addition, calculator

# ---------------------------
# Example Usage
# ---------------------------
if __name__ == "__main__":
    # Initialize agent
    agent = DynamicAgent(
        system_prompt="solve the equation , don't use decimal"
    )

    # Tools to register: name -> (function, description)
    tools_to_register = {
        "add": (
            addition,
            "Adds two numbers."
        ),
        "multiply": (
            lambda a, b: a * b,
            "Multiplies two numbers."
        ),
        "calculator": (
            calculator,
            """
            Unified calculator interface to perform basic operations.

            Args:
                a (float): First number.
                b (float): Second number.
                operation (str): Operation to perform ('add', 'sub', 'mul', 'div', 'pow', 'percent').

            Returns:
                float: Computed result.
            """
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

    for name, func in nodes_to_register.items():
        agent.add_node(name, func)

    # Edges configuration
    agent.add_edge(START, "llm_call")
    agent.add_conditional_edge(
        "llm_call", agent.default_continue_condition, ["tool_node", END])
    agent.add_edge("tool_node", "llm_call")

    # Compile and run
    agent.compile()
    agent.run(" x**3 + 2x -1 = 0")
