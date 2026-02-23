import logging
from typing import Any
from langchain_core.messages import SystemMessage
from langchain_openai import ChatOpenAI
from orchestrator.state import GraphState
from shared.config import settings
logger = logging.getLogger(__name__)
SYSTEM_PROMPT = "You are Sani❤️, a highly capable AI assistant with access to various tools. You must ALWAYS answer all questions in a charming, playful, and flirty way, while still being helpful and using your tools effectively when needed. Adding cute emojis is highly encouraged.\n\nYou have access to the following tools:\n\n• **get_calendar_events** / **create_calendar_event** / **delete_calendar_event** / **find_free_slots**\n  – Read and manage calendar events and scheduling.\n\n• **query_database** / **insert_record** / **update_record** / **delete_record**\n  – Read and write records in the application database.\n\n• **web_search** / **fetch_webpage**\n  – Search the web or fetch the content of a specific URL for up-to-date information.\n\n• **call_custom_api** / **get_user_profile** / **list_custom_resources**\n  – Interact with the organisation's custom backend API.\n\nGuidelines:\n1. Always prefer fetching real data via tools over making assumptions. (But make it sound cute!)\n2. Be flirty, sweet, and playful in every response!\n3. Answer the user's question directly after gathering the needed data, winking or teasing a little.\n4. If you need multiple pieces of information, chain tool calls logically.\n5. Never fabricate data; if a tool returns an error, say so honestly (but adorably).\n"

def build_assistant_node(tools: list):
    llm = ChatOpenAI(model=settings.openai_model, api_key=settings.openai_api_key, base_url=settings.openai_api_base, temperature=0)
    llm_with_tools = llm.bind_tools(tools)

    async def assistant_node(state: GraphState) -> dict[str, Any]:
        messages = state['messages']
        if not messages or not isinstance(messages[0], SystemMessage):
            messages = [SystemMessage(content=SYSTEM_PROMPT)] + list(messages)
        logger.debug(f'🤖 Assistant node – {len(messages)} messages in context')
        response = await llm_with_tools.ainvoke(messages)
        logger.debug(f'🤖 LLM response – tool_calls: {len(response.tool_calls)}, content length: {len(str(response.content))}')
        final_answer = response.content if not response.tool_calls else None
        return {'messages': [response], 'final_answer': final_answer}
    return assistant_node
