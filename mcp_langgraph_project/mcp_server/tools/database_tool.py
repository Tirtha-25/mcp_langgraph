from typing import Any, Optional
from fastmcp import FastMCP

def register_database_tools(mcp: FastMCP) -> None:

    @mcp.tool()
    async def query_database(table: str, filters: Optional[dict[str, Any]]=None, limit: int=10, offset: int=0) -> dict:
        from mcp_server.utils.db import get_db
        from sqlalchemy import text
        limit = min(limit, 100)
        filters = filters or {}
        where_clauses = ' AND '.join([f'{col} = :{col}' for col in filters.keys()])
        where_sql = f'WHERE {where_clauses}' if where_clauses else ''
        sql = text(f'SELECT * FROM {table} {where_sql} LIMIT :limit OFFSET :offset')
        params = {**filters, 'limit': limit, 'offset': offset}
        try:
            async with get_db() as db:
                result = await db.execute(sql, params)
                rows = [dict(row._mapping) for row in result.fetchall()]
            return {'success': True, 'table': table, 'filters': filters, 'rows': rows, 'row_count': len(rows), 'limit': limit, 'offset': offset}
        except Exception as e:
            return {'success': False, 'error': str(e), 'rows': [], 'row_count': 0}

    @mcp.tool()
    async def insert_record(table: str, data: dict[str, Any]) -> dict:
        from mcp_server.utils.db import get_db
        from sqlalchemy import text
        if not data:
            return {'success': False, 'error': 'data cannot be empty'}
        columns = ', '.join(data.keys())
        placeholders = ', '.join((f':{k}' for k in data.keys()))
        sql = text(f'INSERT INTO {table} ({columns}) VALUES ({placeholders}) RETURNING *')
        try:
            async with get_db() as db:
                result = await db.execute(sql, data)
                row = dict(result.fetchone()._mapping)
            return {'success': True, 'table': table, 'inserted': row}
        except Exception as e:
            return {'success': False, 'error': str(e)}

    @mcp.tool()
    async def update_record(table: str, record_id: int, data: dict[str, Any], id_column: str='id') -> dict:
        from mcp_server.utils.db import get_db
        from sqlalchemy import text
        if not data:
            return {'success': False, 'error': 'data cannot be empty'}
        set_clauses = ', '.join((f'{col} = :{col}' for col in data.keys()))
        sql = text(f'UPDATE {table} SET {set_clauses} WHERE {id_column} = :__id RETURNING *')
        params = {**data, '__id': record_id}
        try:
            async with get_db() as db:
                result = await db.execute(sql, params)
                row = result.fetchone()
                if not row:
                    return {'success': False, 'error': f'Record {record_id} not found'}
            return {'success': True, 'table': table, 'updated': dict(row._mapping)}
        except Exception as e:
            return {'success': False, 'error': str(e)}

    @mcp.tool()
    async def delete_record(table: str, record_id: int, id_column: str='id') -> dict:
        from mcp_server.utils.db import get_db
        from sqlalchemy import text
        sql = text(f'DELETE FROM {table} WHERE {id_column} = :id RETURNING {id_column}')
        try:
            async with get_db() as db:
                result = await db.execute(sql, {'id': record_id})
                deleted = result.fetchone()
                if not deleted:
                    return {'success': False, 'error': f'Record {record_id} not found'}
            return {'success': True, 'deleted_id': record_id}
        except Exception as e:
            return {'success': False, 'error': str(e)}
