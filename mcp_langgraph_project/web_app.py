import asyncio
import logging
from aiohttp import web
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from orchestrator.graph import build_graph
from orchestrator.utils.mcp_client import get_mcp_tools
from orchestrator.state import GraphState

logging.basicConfig(level=logging.INFO)

# Global variables to hold our app state
graph = None
tools_context = None
sessions = {}  # In-memory session store for messages

async def render_index(request):
    return web.FileResponse('static/index.html')

async def init_app():
    global graph, tools_context
    try:
        tools_context = get_mcp_tools()
        tools = await tools_context.__aenter__()
        graph = build_graph(tools)
        logging.info("Graph built and tools loaded successfully.")
    except Exception as e:
        logging.error(f"Failed to initialize graph: {e}")

async def cleanup_app(app):
    global tools_context
    if tools_context:
        await tools_context.__aexit__(None, None, None)

async def handle_chat(request):
    data = await request.json()
    session_id = data.get('session_id', 'default')
    user_message = data.get('message', '').strip()

    if not user_message:
        return web.json_response({'error': 'Message cannot be empty'}, status=400)

    if session_id not in sessions:
        sessions[session_id] = []

    sessions[session_id].append(HumanMessage(content=user_message))

    initial_state = {
        'messages': sessions[session_id],
        'tool_calls_made': 0,
        'last_tool_result': None,
        'error': None,
        'final_answer': None,
        'metadata': {}
    }

    try:
        result = await graph.ainvoke(initial_state)
        
        answer = result.get('final_answer')
        if not answer:
            for msg in reversed(result['messages']):
                 if hasattr(msg, 'content') and msg.content and not getattr(msg, 'tool_calls', []):
                     answer = msg.content
                     break

        # answer might be a list of dicts, or string
        if isinstance(answer, list) and len(answer) > 0 and isinstance(answer[0], dict) and 'text' in answer[0]:
            answer_text = answer[0]['text']
        else:
            answer_text = str(answer) if answer else "I couldn't generate an answer."

        sessions[session_id] = list(result['messages'])
        return web.json_response({'response': answer_text})

    except Exception as e:
         error_str = str(e)
         logging.error(f"Error invoking graph: {error_str}")
         if "RESOURCE_EXHAUSTED" in error_str or "429" in error_str:
             return web.json_response({'response': "I'm sorry, but my API quota has been exhausted. Please check your Gemini API plan, or wait a while before trying again."})
         return web.json_response({'error': error_str}, status=500)

app = web.Application()
app.router.add_get('/', render_index)
app.router.add_post('/chat', handle_chat)
app.router.add_static('/static/', path='static', name='static')

app.on_startup.append(lambda _: init_app())
app.on_cleanup.append(cleanup_app)

if __name__ == '__main__':
    web.run_app(app, host='0.0.0.0', port=8001)
