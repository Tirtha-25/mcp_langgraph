from typing import Optional
from fastmcp import FastMCP
from shared.config import settings

def register_search_tools(mcp: FastMCP) -> None:

    @mcp.tool()
    async def web_search(query: str, max_results: int=5, include_answer: bool=True, search_depth: str='basic') -> dict:
        max_results = min(max(max_results, 1), 10)
        if settings.search_provider == 'tavily':
            return await _tavily_search(query, max_results, include_answer, search_depth)
        else:
            return await _serpapi_search(query, max_results)

    @mcp.tool()
    async def fetch_webpage(url: str, extract_text: bool=True) -> dict:
        import httpx
        from bs4 import BeautifulSoup
        try:
            async with httpx.AsyncClient(timeout=15.0, follow_redirects=True) as client:
                headers = {'User-Agent': 'Mozilla/5.0 (compatible; AI-Assistant/1.0)'}
                response = await client.get(url, headers=headers)
                response.raise_for_status()
            content = response.text
            if extract_text:
                soup = BeautifulSoup(content, 'html.parser')
                for tag in soup(['script', 'style', 'nav', 'footer', 'header']):
                    tag.decompose()
                content = soup.get_text(separator='\n', strip=True)
                content = content[:8000] + ('…' if len(content) > 8000 else '')
            return {'success': True, 'url': url, 'status_code': response.status_code, 'content': content, 'content_type': response.headers.get('content-type', '')}
        except Exception as e:
            return {'success': False, 'url': url, 'error': str(e), 'content': ''}

async def _tavily_search(query: str, max_results: int, include_answer: bool, search_depth: str) -> dict:
    import httpx
    payload = {'api_key': settings.search_api_key, 'query': query, 'max_results': max_results, 'include_answer': include_answer, 'search_depth': search_depth}
    async with httpx.AsyncClient(timeout=20.0) as client:
        resp = await client.post('https://api.tavily.com/search', json=payload)
        resp.raise_for_status()
        data = resp.json()
    return {'query': query, 'answer': data.get('answer'), 'results': [{'title': r.get('title'), 'url': r.get('url'), 'snippet': r.get('content'), 'score': r.get('score')} for r in data.get('results', [])]}

async def _serpapi_search(query: str, max_results: int) -> dict:
    import httpx
    params = {'q': query, 'api_key': settings.search_api_key, 'num': max_results, 'engine': 'google'}
    async with httpx.AsyncClient(timeout=20.0) as client:
        resp = await client.get('https://serpapi.com/search', params=params)
        resp.raise_for_status()
        data = resp.json()
    organic = data.get('organic_results', [])
    return {'query': query, 'answer': data.get('answer_box', {}).get('answer'), 'results': [{'title': r.get('title'), 'url': r.get('link'), 'snippet': r.get('snippet'), 'score': None} for r in organic[:max_results]]}
