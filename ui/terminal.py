import asyncio


async def run(agent):
    print("Welcome to the Professional Assistant!")
    print("Type your questions below. Type 'exit' or 'quit' to end the session.\n")

    messages = []

    while True:
        user_input = input("You: ").strip()
        if user_input.lower() in {"exit", "quit"}:
            print("\nThank you for using the assistant. Goodbye!")
            break
        if user_input.lower() in {"clear"}:
            messages = []
            continue
        if user_input.lower() in {"history"}:
            print("# History")
            print(messages)
            continue

        messages.append({"role": "user", "content": user_input})

        response = await agent.ainvoke(
            {"messages": messages})
        assistant_message = response['messages'][-1].content

        print(f"Assistant: {assistant_message}\n")

        messages.append({"role": "user", "content": user_input})
        messages.append({"role": "system", "content": assistant_message})
