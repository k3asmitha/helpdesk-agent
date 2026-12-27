import asyncio, os, sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from .config import ROOT, DATABASE_URL

async def _run(employee_id, action):
    params = StdioServerParameters(
        command=sys.executable, args=["-m", "app.mcp_server"], cwd=str(ROOT),
        env={**os.environ, "DATABASE_URL": DATABASE_URL, "SESSION_EMPLOYEE_ID": employee_id})
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            return await action(session)

def list_tools(employee_id: str) -> list[dict]:
    result = asyncio.run(_run(employee_id, lambda s: s.list_tools()))
    return [{"type": "function", "function": {"name": t.name, "description": t.description, "parameters": t.input_schema}}
            for t in result.tools]

def call_tool(employee_id: str, name: str, args: dict) -> str:
    result = asyncio.run(_run(employee_id, lambda s: s.call_tool(name, args)))
    if result.is_error:
        raise RuntimeError("Tool failed")
    return "\n".join(c.text for c in result.content if c.type == "text")
