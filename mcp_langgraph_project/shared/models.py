from datetime import datetime
from typing import Any, Optional
from pydantic import BaseModel, Field

class CalendarEvent(BaseModel):
    id: Optional[str] = None
    title: str
    start_time: datetime
    end_time: datetime
    location: Optional[str] = None
    description: Optional[str] = None
    attendees: list[str] = Field(default_factory=list)

class CalendarQuery(BaseModel):
    start_date: datetime
    end_date: datetime
    calendar_id: str = 'primary'

class DatabaseRecord(BaseModel):
    table: str
    id: Optional[int] = None
    data: dict[str, Any] = Field(default_factory=dict)

class QueryResult(BaseModel):
    success: bool
    rows: list[dict[str, Any]] = Field(default_factory=list)
    row_count: int = 0
    error: Optional[str] = None

class SearchResult(BaseModel):
    title: str
    url: str
    snippet: str
    score: Optional[float] = None

class SearchResponse(BaseModel):
    query: str
    results: list[SearchResult]
    answer: Optional[str] = None

class ApiRequest(BaseModel):
    endpoint: str
    method: str = 'GET'
    params: dict[str, Any] = Field(default_factory=dict)
    body: Optional[dict[str, Any]] = None

class ApiResponse(BaseModel):
    status_code: int
    data: Any
    error: Optional[str] = None

class Message(BaseModel):
    role: str
    content: str
    tool_name: Optional[str] = None
    tool_call_id: Optional[str] = None
