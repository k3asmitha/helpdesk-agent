"""Real MCP server against real Postgres."""
import os
import pytest
from app import mcp_client

URL = os.getenv("TEST_DATABASE_URL")
pytestmark = pytest.mark.skipif(not URL, reason="TEST_DATABASE_URL not set")

@pytest.fixture(autouse=True)
def database(monkeypatch):
    monkeypatch.setattr(mcp_client, "DATABASE_URL", URL)

def test_each_employee_sees_own_balance():
    assert "Ravi" in mcp_client.call_tool("E102", "get_leave_balance", {})
    other = mcp_client.call_tool("E101", "get_leave_balance", {})
    assert "Asha" in other and "Ravi" not in other

def test_tools_accept_no_employee_id():
    for tool in mcp_client.list_tools("E102"):
        assert "employee_id" not in str(tool["function"]["parameters"])
