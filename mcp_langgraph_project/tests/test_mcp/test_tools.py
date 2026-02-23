import json
'\ntests/test_mcp/test_tools.py\n──────────────────────────────\nUnit tests for each MCP tool module.\nTools are tested in isolation without spinning up the full server.\n\nRun:\n    pytest tests/test_mcp/ -v\n'
import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from fastmcp import FastMCP

def ext_res(res):
    if type(res) is dict:
        return res
    if hasattr(res, 'structured_content') and res.structured_content:
        return res.structured_content
    import json
    return json.loads(res.content[0].text)

@pytest.fixture
def mcp():
    return FastMCP(name='test-server')

class TestCalendarTools:

    @pytest.mark.asyncio
    async def test_tools_register(self, mcp):
        from mcp_server.tools.calendar_tool import register_calendar_tools
        register_calendar_tools(mcp)
        tool_names = [t.name for t in await mcp.list_tools()]
        assert 'get_calendar_events' in str(tool_names)

    @pytest.mark.asyncio
    async def test_get_calendar_events_returns_events(self, mcp):
        from mcp_server.tools.calendar_tool import register_calendar_tools
        register_calendar_tools(mcp)
        result = ext_res(await mcp.call_tool('get_calendar_events', {'start_date': '2025-01-15T00:00:00', 'end_date': '2025-01-15T23:59:59'}))
        assert 'events' in result
        assert isinstance(result['events'], list)

    @pytest.mark.asyncio
    async def test_create_calendar_event(self, mcp):
        from mcp_server.tools.calendar_tool import register_calendar_tools
        register_calendar_tools(mcp)
        result = ext_res(await mcp.call_tool('create_calendar_event', {'title': 'Test Meeting', 'start_time': '2025-01-15T10:00:00', 'end_time': '2025-01-15T11:00:00'}))
        assert result['success'] is True
        assert result['event']['title'] == 'Test Meeting'

    @pytest.mark.asyncio
    async def test_find_free_slots(self, mcp):
        from mcp_server.tools.calendar_tool import register_calendar_tools
        register_calendar_tools(mcp)
        result = ext_res(await mcp.call_tool('find_free_slots', {'date': '2025-01-15', 'duration_minutes': 30}))
        assert 'free_slots' in result
        assert isinstance(result['free_slots'], list)

class TestDatabaseTools:

    @pytest.mark.asyncio
    async def test_query_database_handles_error_gracefully(self, mcp):
        from mcp_server.tools.database_tool import register_database_tools
        register_database_tools(mcp)
        result = ext_res(await mcp.call_tool('query_database', {'table': 'nonexistent_table_xyz'}))
        assert result['success'] is False
        assert 'error' in result

    @pytest.mark.asyncio
    async def test_limit_is_capped_at_100(self, mcp):
        from mcp_server.tools.database_tool import register_database_tools
        captured_limit = {}

        async def mock_execute(sql, params):
            captured_limit['limit'] = params.get('limit')
            mock = MagicMock()
            mock.fetchall.return_value = []
            return mock
        register_database_tools(mcp)
        with patch('mcp_server.utils.db.get_db') as mock_db:
            mock_session = AsyncMock()
            mock_session.execute = mock_execute
            mock_db.return_value.__aenter__ = AsyncMock(return_value=mock_session)
            mock_db.return_value.__aexit__ = AsyncMock(return_value=False)
            await mcp.call_tool('query_database', {'table': 'notes', 'limit': 999})
        assert captured_limit.get('limit', 999) <= 100

class TestSearchTools:

    @pytest.mark.asyncio
    async def test_web_search_calls_tavily(self, mcp):
        from mcp_server.tools.search_tool import register_search_tools
        register_search_tools(mcp)
        mock_response = {'answer': '42', 'results': [{'title': 'Test', 'url': 'https://example.com', 'content': 'snippet', 'score': 0.9}]}
        with patch('httpx.AsyncClient') as mock_client_cls:
            mock_resp = AsyncMock()
            mock_resp.json = MagicMock(return_value=mock_response)
            mock_resp.raise_for_status = MagicMock()
            mock_client_cls.return_value.__aenter__ = AsyncMock(return_value=MagicMock(post=AsyncMock(return_value=mock_resp)))
            mock_client_cls.return_value.__aexit__ = AsyncMock(return_value=False)
            result = ext_res(await mcp.call_tool('web_search', {'query': 'test query'}))
        assert 'results' in result
        assert result['answer'] == '42'

class TestCustomApiTools:

    @pytest.mark.asyncio
    async def test_call_custom_api_get(self, mcp):
        from mcp_server.tools.custom_api_tool import register_custom_api_tools
        register_custom_api_tools(mcp)
        with patch('httpx.AsyncClient') as mock_client_cls:
            mock_resp = AsyncMock()
            mock_resp.is_success = True
            mock_resp.status_code = 200
            mock_resp.reason_phrase = 'OK'
            mock_resp.json = MagicMock(return_value={'key': 'value'})
            mock_client_cls.return_value.__aenter__ = AsyncMock(return_value=MagicMock(request=AsyncMock(return_value=mock_resp)))
            mock_client_cls.return_value.__aexit__ = AsyncMock(return_value=False)
            result = ext_res(await mcp.call_tool('call_custom_api', {'endpoint': '/test', 'method': 'GET'}))
        assert result['success'] is True
        assert result['status_code'] == 200

    @pytest.mark.asyncio
    async def test_call_custom_api_timeout(self, mcp):
        from mcp_server.tools.custom_api_tool import register_custom_api_tools
        import httpx
        register_custom_api_tools(mcp)
        with patch('httpx.AsyncClient') as mock_client_cls:
            mock_client_cls.return_value.__aenter__ = AsyncMock(return_value=MagicMock(request=AsyncMock(side_effect=httpx.TimeoutException('timeout'))))
            mock_client_cls.return_value.__aexit__ = AsyncMock(return_value=False)
            result = ext_res(await mcp.call_tool('call_custom_api', {'endpoint': '/slow'}))
        assert result['success'] is False
        assert result['status_code'] == 408
