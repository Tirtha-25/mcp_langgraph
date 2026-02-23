import logging
from contextlib import asynccontextmanager
from typing import AsyncIterator
from langchain_mcp_adapters.client import MultiServerMCPClient
from shared.config import settings
logger = logging.getLogger(__name__)

@asynccontextmanager
async def get_mcp_tools() -> AsyncIterator[list]:
    logger.info(f'🔌 Connecting to MCP server at {settings.mcp_server_url} …')
    client = MultiServerMCPClient({'assistant_tools': {'url': settings.mcp_server_url, 'transport': 'sse'}})
    tools = await client.get_tools()
    logger.info(f'✅ Loaded {len(tools)} MCP tools: {[t.name for t in tools]}')
    try:
        yield tools
    finally:
        pass
