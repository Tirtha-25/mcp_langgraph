import asyncio
import logging
logging.basicConfig(level=logging.INFO)
from orchestrator.utils.mcp_client import get_mcp_tools

async def main():
    try:
        async with get_mcp_tools() as tools:
            print("Tools:", tools)
    except Exception as e:
        import traceback
        if hasattr(e, 'exceptions'):
            for ex in e.exceptions:
                traceback.print_exception(type(ex), ex, ex.__traceback__)
        else:
            traceback.print_exc()

if __name__ == '__main__':
    asyncio.run(main())
