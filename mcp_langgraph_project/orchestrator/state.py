from typing import Annotated, Any, Optional
from typing_extensions import TypedDict
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages

class GraphState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]
    tool_calls_made: int
    last_tool_result: Optional[dict[str, Any]]
    error: Optional[str]
    final_answer: Optional[str]
    metadata: dict[str, Any]
