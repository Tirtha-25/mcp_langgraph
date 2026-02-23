# 🤖 MCP + LangGraph AI Assistant

A production-ready AI assistant using **FastMCP** (SSE server) + **LangGraph** orchestrator + **OpenAI**.

## 📁 Project Structure

```
mcp_langgraph_project/
├── mcp_server/                  # FastMCP SSE Server (The Tools)
│   ├── server.py                # Main MCP server entry point
│   ├── tools/
│   │   ├── calendar_tool.py     # Calendar / Scheduling tools
│   │   ├── database_tool.py     # Database Query tools
│   │   ├── search_tool.py       # Web Search tools
│   │   └── custom_api_tool.py   # Custom API tools
│   └── utils/
│       └── db.py                # Database connection helper
│
├── orchestrator/                # LangGraph Orchestrator (The Brain)
│   ├── graph.py                 # Main LangGraph graph definition
│   ├── state.py                 # Graph state definition
│   ├── agents/
│   │   └── assistant.py         # AI assistant agent node
│   ├── nodes/
│   │   ├── tool_executor.py     # MCP tool execution node
│   │   └── human_input.py       # Human-in-the-loop node
│   └── utils/
│       └── mcp_client.py        # MCP SSE client connection
│
├── shared/
│   ├── config.py                # Shared configuration & settings
│   └── models.py                # Shared Pydantic models
│
├── tests/
│   ├── test_mcp/
│   │   └── test_tools.py
│   └── test_orchestrator/
│       └── test_graph.py
│
├── scripts/
│   └── run_all.sh               # Start both server and orchestrator
│
├── main.py                      # CLI entry point for the assistant
├── .env.example                 # Environment variable template
├── requirements.txt             # Python dependencies
└── README.md
```

## 🚀 Quick Start

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure environment
```bash
cp .env.example .env
# Edit .env with your API keys
```

### 3. Start the MCP Server (Terminal 1)
```bash
python mcp_server/server.py
# Server runs at http://localhost:8000/sse
```

### 4. Start the Assistant (Terminal 2)
```bash
python main.py
```

### Or run both at once
```bash
bash scripts/run_all.sh
```

## 🏗️ Architecture

```
User ──► main.py (CLI)
              │
              ▼
    ┌─────────────────────┐
    │   LangGraph Graph   │  ◄── orchestrator/graph.py
    │  ┌───────────────┐  │
    │  │ Assistant Node│  │  ◄── OpenAI GPT-4o
    │  └──────┬────────┘  │
    │         │ tool call  │
    │  ┌──────▼────────┐  │
    │  │ Tool Executor │  │  ◄── MCP Client (SSE)
    │  └──────┬────────┘  │
    └─────────┼───────────┘
              │ HTTP SSE
              ▼
    ┌─────────────────────┐
    │   FastMCP Server    │  ◄── mcp_server/server.py
    │  • Calendar Tool    │
    │  • Database Tool    │
    │  • Search Tool      │
    │  • Custom API Tool  │
    └─────────────────────┘
```

## 🔑 Environment Variables

| Variable | Description |
|---|---|
| `OPENAI_API_KEY` | Your OpenAI API key |
| `MCP_SERVER_URL` | MCP server URL (default: http://localhost:8000/sse) |
| `DATABASE_URL` | SQLite or PostgreSQL connection string |
| `SEARCH_API_KEY` | Tavily or SerpAPI key for web search |
| `CUSTOM_API_URL` | Your custom API base URL |
| `CUSTOM_API_KEY` | Your custom API key |
