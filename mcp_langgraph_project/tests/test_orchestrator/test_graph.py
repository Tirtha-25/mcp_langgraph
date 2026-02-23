import json
import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

def make_mock_tool(name: str, return_value: dict):
    tool = MagicMock()
    tool.__name__ = name
    tool.__qualname__ = name
    tool.name = name
    tool.description = f'Mock {name} tool'
    tool.ainvoke = AsyncMock(return_value=json.dumps(return_value))
    return tool

@pytest.fixture
def mock_tools():
    return [make_mock_tool('web_search', {'results': [{'title': 'Test', 'url': 'https://example.com', 'snippet': 'Test snippet'}]}), make_mock_tool('get_calendar_events', {'events': [], 'count': 0}), make_mock_tool('query_database', {'success': True, 'rows': [], 'row_count': 0})]

class TestRouting:

    def test_routes_to_tool_executor_when_tool_calls_present(self):
        from orchestrator.graph import route_after_assistant
        ai_msg = AIMessage(content='', tool_calls=[{'id': 'call_1', 'name': 'web_search', 'args': {'query': 'test'}}])
        state = {'messages': [ai_msg], 'tool_calls_made': 0, 'final_answer': None, 'error': None, 'metadata': {}, 'last_tool_result': None}
        assert route_after_assistant(state) == 'tool_executor'

    def test_routes_to_end_when_no_tool_calls(self):
        from orchestrator.graph import route_after_assistant
        ai_msg = AIMessage(content='The answer is 42.', tool_calls=[])
        state = {'messages': [ai_msg], 'tool_calls_made': 0, 'final_answer': 'The answer is 42.', 'error': None, 'metadata': {}, 'last_tool_result': None}
        result = route_after_assistant(state)
        assert result in ('__end__', None, 'END') or result.__class__.__name__ == 'Send'

    def test_routes_to_end_at_max_iterations(self):
        from orchestrator.graph import route_after_assistant
        from shared.config import settings
        ai_msg = AIMessage(content='', tool_calls=[{'id': 'call_1', 'name': 'web_search', 'args': {'query': 'test'}}])
        state = {'messages': [ai_msg], 'tool_calls_made': settings.max_iterations, 'final_answer': None, 'error': None, 'metadata': {}, 'last_tool_result': None}
        result = route_after_assistant(state)
        assert result != 'tool_executor'

class TestToolExecutorNode:

    @pytest.mark.asyncio
    async def test_executes_tool_and_returns_tool_message(self, mock_tools):
        from orchestrator.nodes.tool_executor import build_tool_executor_node
        executor = build_tool_executor_node(mock_tools)
        ai_msg = AIMessage(content='', tool_calls=[{'id': 'call_abc', 'name': 'web_search', 'args': {'query': 'hello'}}])
        state = {'messages': [ai_msg], 'tool_calls_made': 0, 'last_tool_result': None, 'error': None, 'final_answer': None, 'metadata': {}}
        result = await executor(state)
        assert 'messages' in result
        assert len(result['messages']) == 1
        assert isinstance(result['messages'][0], ToolMessage)
        assert result['tool_calls_made'] == 1

    @pytest.mark.asyncio
    async def test_handles_unknown_tool_gracefully(self, mock_tools):
        from orchestrator.nodes.tool_executor import build_tool_executor_node
        executor = build_tool_executor_node(mock_tools)
        ai_msg = AIMessage(content='', tool_calls=[{'id': 'call_xyz', 'name': 'nonexistent_tool', 'args': {}}])
        state = {'messages': [ai_msg], 'tool_calls_made': 0, 'last_tool_result': None, 'error': None, 'final_answer': None, 'metadata': {}}
        result = await executor(state)
        msg_content = json.loads(result['messages'][0].content)
        assert 'error' in msg_content

class TestGraphEndToEnd:

    @pytest.mark.asyncio
    async def test_single_turn_no_tools(self, mock_tools):
        with patch('orchestrator.agents.assistant.ChatOpenAI', autospec=True) as MockLLM:
            mock_llm_instance = MagicMock()
            mock_llm_instance.bind_tools.return_value = mock_llm_instance
            mock_llm_instance.ainvoke = AsyncMock(return_value=AIMessage(content='Paris is the capital of France.', tool_calls=[]))
            MockLLM.return_value = mock_llm_instance
            from orchestrator.graph import build_graph
            graph = build_graph(mock_tools)
            initial_state = {'messages': [HumanMessage(content='What is the capital of France?')], 'tool_calls_made': 0, 'last_tool_result': None, 'error': None, 'final_answer': None, 'metadata': {}}
            result = await graph.ainvoke(initial_state)
            assert result['final_answer'] == 'Paris is the capital of France.'

    @pytest.mark.asyncio
    async def test_tool_call_then_answer(self, mock_tools):
        call_count = 0
        tool_call_msg = AIMessage(content='', tool_calls=[{'id': 'call_1', 'name': 'web_search', 'args': {'query': 'weather today'}}])
        final_msg = AIMessage(content="It's sunny today.", tool_calls=[])

        async def llm_side_effect(messages):
            nonlocal call_count
            call_count += 1
            return tool_call_msg if call_count == 1 else final_msg
        with patch('orchestrator.agents.assistant.ChatOpenAI', autospec=True) as MockLLM:
            mock_llm_instance = MagicMock()
            mock_llm_instance.bind_tools.return_value = mock_llm_instance
            mock_llm_instance.ainvoke = AsyncMock(side_effect=llm_side_effect)
            MockLLM.return_value = mock_llm_instance
            from orchestrator.graph import build_graph
            graph = build_graph(mock_tools)
            initial_state = {'messages': [HumanMessage(content="What's the weather?")], 'tool_calls_made': 0, 'last_tool_result': None, 'error': None, 'final_answer': None, 'metadata': {}}
            result = await graph.ainvoke(initial_state)
            assert result['final_answer'] == "It's sunny today."
            assert result['tool_calls_made'] >= 1
