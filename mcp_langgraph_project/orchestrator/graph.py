import logging
from typing import Literal
from langgraph.graph import StateGraph, START, END
from langchain_core.messages import AIMessage
from orchestrator.state import GraphState
from orchestrator.agents.assistant import build_assistant_node
from orchestrator.nodes.tool_executor import build_tool_executor_node
from shared.config import settings
logger = logging.getLogger(__name__)

def route_after_assistant(state: GraphState) -> Literal['tool_executor', '__end__']:
    messages = state['messages']
    if not messages:
        return END
    last = messages[-1]
    if state.get('tool_calls_made', 0) >= settings.max_iterations:
        logger.warning(f'⚠️  Max iterations ({settings.max_iterations}) reached – stopping')
        return END
    if isinstance(last, AIMessage) and last.tool_calls:
        return 'tool_executor'
    return END

def build_graph(tools: list):
    assistant_node = build_assistant_node(tools)
    tool_executor_node = build_tool_executor_node(tools)
    graph = StateGraph(GraphState)
    graph.add_node('assistant', assistant_node)
    graph.add_node('tool_executor', tool_executor_node)
    graph.add_edge(START, 'assistant')
    graph.add_conditional_edges('assistant', route_after_assistant, {'tool_executor': 'tool_executor', END: END})
    graph.add_edge('tool_executor', 'assistant')
    compiled = graph.compile()
    logger.info('✅ LangGraph compiled successfully')
    return compiled
