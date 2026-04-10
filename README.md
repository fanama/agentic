# 🤖 Agentic

A high-performance agentic framework built with **LangGraph** and **MCP (Model Context Protocol)**. This project enables autonomous agents to interact with specialized servers for computation, data storage, and environment control.

[](https://github.com/astral-sh/uv)
[](https://www.python.org/downloads/)

## 🏗️ Project Architecture

The system is divided into three core layers:

1.  **Orchestration**: Managed by LangGraph (`graph/`) to handle state and logic loops.
2.  **MCP Servers**: Dedicated services in `mcp/` providing specialized capabilities (Search, DB, Math, VectorStore).
3.  **Interfaces**: Multiple UI entry points including Terminal, Streamlit, and Desktop wrappers.

## 🚀 Getting Started

### Prerequisites

Install [uv](https://github.com/astral-sh/uv) if you haven't already:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### Installation & Setup

1.  **Clone and Sync:**

    ```bash
    git clone https://github.com/fanama/agentic.git
    cd agentic
    uv sync
    ```

2.  **Environment Variables:**
    Create a `.env` file in the root and add your necessary keys:

    ```env
    OPENAI_API_KEY=your_key_here
    ANTHROPIC_API_KEY=your_key_here
    # Add other server-specific keys (DB, Search, etc.)
    ```

## 🛠️ Usage

This project supports multiple ways to interact with the agents:

### 💻 Interfaces

  * **Terminal:** Run the core CLI experience.
    ```bash
    uv run python main.py
    ```
  * **Web UI (Streamlit):**
    ```bash
    uv run streamlit run ui/streamlit.py
    ```
  * **Desktop:** Launch the desktop-specific interface.
    ```bash
    uv run python desktop.py
    ```

### 🧠 MCP Servers

The project utilizes several specialized MCP servers located in the `mcp/` directory:

  * **Computer Server:** Interface with the host OS.
  * **Database Server:** SQL/NoSQL interactions.
  * **VectorStore Server:** RAG and semantic memory.
  * **Math/Search/Time:** Specialized utility agents.

## 📂 Repository Structure

```text
agentic/
├── graph/               # LangGraph state machine definitions
├── mcp/                 # Model Context Protocol server implementations
│   ├── computer_server.py
│   ├── database_server.py
│   └── ...
├── tools/               # Local tool definitions (Basic, Math)
├── ui/                  # Interface implementations (Streamlit, Desktop)
├── constants/           # Global configurations and MCP constants
├── main.py              # Main CLI entry point
├── webapp.py            # Web application entry point
├── pyproject.toml       # uv project configuration
└── uv.lock              # Deterministic lockfile
```

## 🧪 Development

**Adding a new dependency:**

```bash
uv add <package_name>
```

**Running Tests:**

```bash
uv run python test.py
```

-----

*Created by [fanama](https://github.com/fanama)*
