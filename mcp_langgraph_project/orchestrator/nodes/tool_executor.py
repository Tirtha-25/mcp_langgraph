import json
import logging
from typing import Any
from langchain_core.messages import ToolMessage
from langchain_core.tools import BaseTool
from orchestrator.state import GraphState
from shared.config import settings
logger = logging.getLogger(__name__)

def build_tool_executor_node(tools: list[BaseTool]):
    tool_map: dict[str, BaseTool] = {t.name: t for t in tools}

    async def tool_executor_node(state: GraphState) -> dict[str, Any]:
        messages = state['messages']
        last_message = messages[-1]
        tool_calls = getattr(last_message, 'tool_calls', [])
        if not tool_calls:
            logger.warning('tool_executor_node called but no tool_calls found')
            return {'messages': [], 'tool_calls_made': state.get('tool_calls_made', 0)}
        tool_messages = []
        last_result = None
        for call in tool_calls:
            tool_name = call['name']
            tool_args = call['args']
            tool_call_id = call['id']
            logger.info(f'🔧 Executing tool: {tool_name}({json.dumps(tool_args, default=str)[:200]})')
            tool = tool_map.get(tool_name)
            if tool is None:
                result = {'error': f"Tool '{tool_name}' not found. Available: {list(tool_map.keys())}"}
                logger.error(f'❌ Unknown tool: {tool_name}')
            else:
                try:
                    result = await tool.ainvoke(tool_args)
                    logger.info(f"✅ Tool '{tool_name}' succeeded")
                except Exception as e:
                    result = {'error': f'Tool execution failed: {str(e)}'}
                    logger.error(f"❌ Tool '{tool_name}' raised: {e}", exc_info=True)
            last_result = result if isinstance(result, dict) else {'result': result}
            calls_so_far = state.get('tool_calls_made', 0) + 1
            if calls_so_far >= settings.max_iterations:
                result = {'warning': f'Max iterations ({settings.max_iterations}) reached. Stopping.', **last_result}
            tool_messages.append(ToolMessage(content=json.dumps(result, default=str), tool_call_id=tool_call_id, name=tool_name))
        return {'messages': tool_messages, 'tool_calls_made': state.get('tool_calls_made', 0) + len(tool_calls), 'last_tool_result': last_result}
    return tool_executor_node
