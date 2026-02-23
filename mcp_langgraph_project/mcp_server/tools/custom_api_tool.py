from typing import Any, Optional
from fastmcp import FastMCP
from shared.config import settings

def register_custom_api_tools(mcp: FastMCP) -> None:

    @mcp.tool()
    async def call_custom_api(endpoint: str, method: str='GET', params: Optional[dict[str, Any]]=None, body: Optional[dict[str, Any]]=None) -> dict:
        import httpx
        url = f"{settings.custom_api_url.rstrip('/')}/{endpoint.lstrip('/')}"
        headers = {'Authorization': f'Bearer {settings.custom_api_key}', 'Content-Type': 'application/json', 'Accept': 'application/json'}
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                response = await client.request(method=method.upper(), url=url, headers=headers, params=params, json=body)
            try:
                data = response.json()
            except Exception:
                data = response.text
            return {'success': response.is_success, 'status_code': response.status_code, 'data': data, 'error': None if response.is_success else response.reason_phrase}
        except httpx.TimeoutException:
            return {'success': False, 'status_code': 408, 'data': None, 'error': 'Request timed out'}
        except Exception as e:
            return {'success': False, 'status_code': 500, 'data': None, 'error': str(e)}

    @mcp.tool()
    async def get_user_profile(user_id: int) -> dict:
        import httpx
        url = f"{settings.custom_api_url.rstrip('/')}/users/{user_id}"
        headers = {'Authorization': f'Bearer {settings.custom_api_key}'}
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.get(url, headers=headers)
                resp.raise_for_status()
            return {'success': True, 'user': resp.json()}
        except Exception as e:
            return {'success': False, 'error': str(e), 'user': None}

    @mcp.tool()
    async def list_custom_resources(resource_type: str, page: int=1, page_size: int=20, filters: Optional[dict[str, str]]=None) -> dict:
        import httpx
        page_size = min(page_size, 100)
        params = {'page': page, 'page_size': page_size, **(filters or {})}
        url = f"{settings.custom_api_url.rstrip('/')}/{resource_type}"
        headers = {'Authorization': f'Bearer {settings.custom_api_key}'}
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                resp = await client.get(url, headers=headers, params=params)
                resp.raise_for_status()
            data = resp.json()
            return {'success': True, 'resource_type': resource_type, 'data': data}
        except Exception as e:
            return {'success': False, 'error': str(e), 'data': None}
