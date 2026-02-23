import asyncio
import logging
import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from fastmcp import FastMCP
from shared.config import settings
from mcp_server.tools.calendar_tool import register_calendar_tools
from mcp_server.tools.database_tool import register_database_tools
from mcp_server.tools.search_tool import register_search_tools
from mcp_server.tools.custom_api_tool import register_custom_api_tools
logging.basicConfig(level=getattr(logging, settings.log_level.upper(), logging.INFO), format='%(asctime)s | %(levelname)-8s | %(name)s | %(message)s')
logger = logging.getLogger(__name__)
mcp = FastMCP(name='AI Assistant Tools')
register_calendar_tools(mcp)
register_database_tools(mcp)
register_search_tools(mcp)
register_custom_api_tools(mcp)
logger.info('✅ Registered tools: Calendar, Database, Search, Custom API')

async def on_startup() -> None:
    from mcp_server.utils.db import init_db
    logger.info('🔧 Initializing database …')
    await init_db()
    logger.info('✅ Database ready')

def create_app():
    from starlette.responses import HTMLResponse
    from starlette.routing import Route

    async def homepage(request):
        return HTMLResponse("<html><head><title>MCP Server</title></head><body style='font-family: sans-serif; padding: 2rem; max-width: 600px; margin: auto;'><h1>🤖 AI Assistant Tools Server</h1><p>The MCP server is running successfully!</p><br/><p><b>SSE Endpoint:</b> <code>/mcp/sse</code></p><p>Configure your LangGraph Orchestrator to connect to this endpoint.</p></body></html>")
    app = mcp.http_app(transport='sse')
    app.routes.append(Route('/', homepage))
    return app
if __name__ == '__main__':
    import uvicorn
    asyncio.run(on_startup())
    logger.info(f'🚀 Starting MCP HTTP server at http://{settings.mcp_server_host}:{settings.mcp_server_port}')
    logger.info(f'📡 SSE Endpoint available at http://{settings.mcp_server_host}:{settings.mcp_server_port}/sse')
    uvicorn.run(create_app(), host=settings.mcp_server_host, port=settings.mcp_server_port, log_level=settings.log_level.lower())
