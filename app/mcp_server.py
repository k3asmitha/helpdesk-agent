"""MCP server. Identity comes from the environment set by the app, never from the model.
To add a feature, add one @mcp.tool() function here; the agent discovers it automatically."""
import os
import psycopg
from psycopg.rows import dict_row
from mcp.server.mcpserver import MCPServer

mcp = MCPServer("helpdesk-db")

def _query(sql: str, params: tuple) -> list[dict]:
    with psycopg.connect(os.environ["DATABASE_URL"], row_factory=dict_row) as conn:
        rows = conn.execute(sql, params).fetchall()
    return [{k: str(v) for k, v in row.items()} for row in rows]

def _me() -> str:
    return os.environ["SESSION_EMPLOYEE_ID"]

@mcp.tool()
def get_leave_balance() -> list[dict]:
    """Remaining leave days of the logged-in employee."""
    return _query("SELECT name, annual_leave, leave_used, annual_leave - leave_used AS remaining FROM employees WHERE id=%s", (_me(),))

@mcp.tool()
def get_leave_requests() -> list[dict]:
    """Status of the logged-in employee's leave requests."""
    return _query("SELECT id, start_date, end_date, status FROM leave_requests WHERE employee_id=%s ORDER BY id DESC", (_me(),))

@mcp.tool()
def get_my_tickets() -> list[dict]:
    """Status of the logged-in employee's IT tickets."""
    return _query("SELECT id, title, status FROM tickets WHERE employee_id=%s ORDER BY id DESC", (_me(),))

@mcp.tool()
def create_ticket(title: str) -> list[dict]:
    """Create an IT support ticket with a short title."""
    return _query("INSERT INTO tickets (employee_id, title) VALUES (%s, %s) RETURNING id, title, status", (_me(), title[:120]))

if __name__ == "__main__":
    mcp.run()
