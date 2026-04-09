
import streamlit as st


def run(agent):
    st.set_page_config(page_title="Professional Assistant", layout="centered")

    st.title("💼 Professional Assistant")
    st.write(
        "Type your questions below. Type **'exit'** or **'quit'** to end the session."
    )

    # Session state for message history
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Display chat history
    for msg in st.session_state.messages:
        if msg["role"] == "user":
            st.chat_message("user").write(msg["content"])
        else:
            st.chat_message("assistant").write(msg["content"])

    # Chat input field
    user_input = st.chat_input("Ask me anything...")

    if user_input:
        # Handle commands
        if user_input.lower() in {"exit", "quit"}:
            st.stop()

        if user_input.lower() == "history":
            st.write("### History")
            st.write(st.session_state.messages)
            st.stop()

        # Add user message
        st.session_state.messages.append(
            {"role": "user", "content": user_input})
        st.chat_message("user").write(user_input)

        # --- Loading Spinner ---
        with st.spinner("Thinking..."):
            response = agent.invoke({"messages": st.session_state.messages})
            assistant_message = response["messages"][-1].content

        # Display assistant response
        st.chat_message("assistant").write(assistant_message)

        # Save assistant response to history
        st.session_state.messages.append(
            {"role": "assistant", "content": assistant_message})
