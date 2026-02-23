from datetime import datetime, timedelta
from typing import Optional
from fastmcp import FastMCP

def register_calendar_tools(mcp: FastMCP) -> None:

    @mcp.tool()
    async def get_calendar_events(start_date: str, end_date: str, calendar_id: str='primary') -> dict:
        start = datetime.fromisoformat(start_date)
        end = datetime.fromisoformat(end_date)
        stub_events = [{'id': 'evt_001', 'title': 'Team Standup', 'start_time': (start + timedelta(hours=9)).isoformat(), 'end_time': (start + timedelta(hours=9, minutes=30)).isoformat(), 'location': 'Zoom', 'attendees': ['alice@example.com', 'bob@example.com']}, {'id': 'evt_002', 'title': 'Product Review', 'start_time': (start + timedelta(hours=14)).isoformat(), 'end_time': (start + timedelta(hours=15)).isoformat(), 'location': 'Conference Room A', 'attendees': ['alice@example.com']}]
        return {'calendar_id': calendar_id, 'range': {'start': start_date, 'end': end_date}, 'events': stub_events, 'count': len(stub_events)}

    @mcp.tool()
    async def create_calendar_event(title: str, start_time: str, end_time: str, location: Optional[str]=None, description: Optional[str]=None, attendees: Optional[list[str]]=None) -> dict:
        import uuid
        event_id = f'evt_{uuid.uuid4().hex[:8]}'
        return {'success': True, 'event': {'id': event_id, 'title': title, 'start_time': start_time, 'end_time': end_time, 'location': location, 'description': description, 'attendees': attendees or []}}

    @mcp.tool()
    async def delete_calendar_event(event_id: str, calendar_id: str='primary') -> dict:
        return {'success': True, 'deleted_event_id': event_id}

    @mcp.tool()
    async def find_free_slots(date: str, duration_minutes: int=60, working_hours_start: int=9, working_hours_end: int=17) -> dict:
        from datetime import date as dt_date
        day = dt_date.fromisoformat(date)
        free_slots = [{'start': f'{day}T10:00:00', 'end': f'{day}T11:00:00', 'duration_minutes': 60}, {'start': f'{day}T13:00:00', 'end': f'{day}T14:00:00', 'duration_minutes': 60}]
        return {'date': date, 'duration_requested_minutes': duration_minutes, 'free_slots': [s for s in free_slots if s['duration_minutes'] >= duration_minutes]}
