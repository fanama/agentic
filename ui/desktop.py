import asyncio
import tkinter as tk
from tkinter import messagebox


async def run(agent):
    # --- Initialize Tkinter Window ---
    root = tk.Tk()
    root.title("Fana")
    root.geometry("600x600")
    root.configure(bg="#f5f5f5")

    # --- Chat Frame ---
    chat_frame = tk.Frame(root, bg="#f5f5f5")
    chat_frame.pack(padx=10, pady=10, fill='both', expand=True)

    canvas = tk.Canvas(chat_frame, bg="#f5f5f5", highlightthickness=0)
    scrollbar = tk.Scrollbar(chat_frame, command=canvas.yview)
    scrollable_frame = tk.Frame(canvas, bg="#f5f5f5")

    scrollable_frame.bind(
        "<Configure>",
        lambda e: canvas.configure(
            scrollregion=canvas.bbox("all")
        )
    )

    canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)

    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    # --- Input Frame ---
    input_frame = tk.Frame(root, bg="#e5e5e5", pady=10)
    input_frame.pack(fill='x', padx=10)

    user_input = tk.Entry(input_frame, font=("Helvetica", 12))
    user_input.pack(side='left', fill='x', expand=True, padx=(0, 5))
    user_input.focus()

    def display_message(role, message):
        """Display user or assistant messages in chat bubbles."""
        bubble_frame = tk.Frame(scrollable_frame, bg="#f5f5f5", pady=5)
        bubble_frame.pack(fill='x', anchor='w' if role == 'assistant' else 'e')

        if role == "user":
            bubble = tk.Label(
                bubble_frame, text=message, bg="#DCF8C6", fg="black",
                wraplength=400, justify='left', font=("Helvetica", 12),
                padx=10, pady=6
            )
            bubble.pack(anchor='e', padx=5)
        else:
            bubble = tk.Label(
                bubble_frame, text=message, bg="#FFFFFF", fg="black",
                wraplength=400, justify='left', font=("Helvetica", 12),
                padx=10, pady=6
            )
            bubble.pack(anchor='w', padx=5)
        # Auto-scroll
        canvas.update_idletasks()
        canvas.yview_moveto(1.0)

    # Session state for message history
    if not hasattr(run, "messages"):
        run.messages = []

    # Display previous messages
    for msg in run.messages:
        display_message(msg["role"], msg["content"])

    def delete_messages():
        run.messages = []
        for widget in scrollable_frame.winfo_children():
            widget.destroy()
        canvas.yview_moveto(0)

    # Note: This is an async function that handles the heavy lifting
    async def send_message_async():
        text = user_input.get().strip()
        if not text:
            return
        user_input.delete(0, tk.END)

        # Handle exit commands
        if text.lower() in {"exit", "quit"}:
            is_running = False
            root.destroy()
            return

        # Handle history command
        if text.lower() == "history":
            messagebox.showinfo("History", "\n".join(
                [f'{m["role"]}: {m["content"]}' for m in run.messages]))
            return

        # Add user message
        run.messages.append({"role": "user", "content": text})
        display_message("user", text)

        # --- Generate assistant response ---
        root.config(cursor="wait")
        try:
            response = await agent.ainvoke({"messages": run.messages})
            assistant_message = response["messages"][-1].content
        except Exception as e:
            assistant_message = f"Error: {str(e)}"
        finally:
            root.config(cursor="")

        # Display assistant response
        display_message("assistant", assistant_message)
        run.messages.append(
            {"role": "assistant", "content": assistant_message})

    # Note: This is a synchronous wrapper that Tkinter can call safely
    def handle_click(event=None):
        asyncio.create_task(send_message_async())

    # Bind Enter key and Button to the synchronous wrapper
    user_input.bind("<Return>", handle_click)

    # Send button
    send_button = tk.Button(input_frame, text="Send", command=handle_click,
                            bg="#4CAF50", fg="black", padx=15, pady=5)
    send_button.pack(side='left')

    # Delete button
    delete_button = tk.Button(input_frame, text="clear", command=delete_messages,
                              bg="#4CAF50", fg="black", padx=15, pady=5)
    delete_button.pack(side='right')

    # --- Manage Window Closure safely ---
    is_running = True

    def on_closing():
        nonlocal is_running
        is_running = False
        root.destroy()

    root.protocol("WM_DELETE_WINDOW", on_closing)

    # --- Async Tkinter Loop Replacement ---
    # Replaces root.mainloop() so asyncio and Tkinter can run concurrently
    while is_running:
        try:
            root.update()
            # Yields control so agent.ainvoke can process
            await asyncio.sleep(0.01)
        except tk.TclError:
            break  # Breaks the loop if the window is forcefully closed
