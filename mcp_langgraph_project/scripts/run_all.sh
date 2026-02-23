#!/usr/bin/env bash
# scripts/run_all.sh
# ──────────────────
# Starts the MCP SSE server in the background, waits for it to be ready,
# then launches the interactive assistant in the foreground.
#
# Usage:
#   bash scripts/run_all.sh
#
# Press Ctrl+C to stop everything.

set -e

SERVER_HOST="${MCP_SERVER_HOST:-localhost}"
SERVER_PORT="${MCP_SERVER_PORT:-8000}"
SERVER_URL="http://${SERVER_HOST}:${SERVER_PORT}/sse"

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  🚀 Starting MCP + LangGraph AI Assistant"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# ── 1. Start the MCP server in the background ─────────────────────────────────
echo ""
echo "▶  Starting MCP SSE server on ${SERVER_URL} …"
python mcp_server/server.py &
MCP_PID=$!

# ── 2. Wait until the server is accepting connections ─────────────────────────
MAX_WAIT=30
ELAPSED=0
until curl -sf "${SERVER_URL}" > /dev/null 2>&1; do
    if [ $ELAPSED -ge $MAX_WAIT ]; then
        echo "❌  Server did not start within ${MAX_WAIT}s. Check logs above."
        kill $MCP_PID 2>/dev/null
        exit 1
    fi
    sleep 1
    ELAPSED=$((ELAPSED + 1))
    echo "   Waiting for server … (${ELAPSED}s)"
done

echo "✅  MCP server is ready!"
echo ""

# ── 3. Trap Ctrl+C to clean up the background server ─────────────────────────
cleanup() {
    echo ""
    echo "🛑  Shutting down MCP server (PID ${MCP_PID}) …"
    kill $MCP_PID 2>/dev/null
    wait $MCP_PID 2>/dev/null
    echo "✅  Done."
}
trap cleanup EXIT INT TERM

# ── 4. Launch the interactive assistant in the foreground ─────────────────────
echo "▶  Starting AI assistant …"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
python main.py
