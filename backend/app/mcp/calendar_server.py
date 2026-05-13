"""Calendar MCP server exposing scheduling tools."""

from __future__ import annotations

import json

from mcp.server.fastmcp import FastMCP

from app.mcp import calendar_tools as cal
from app.mcp.base import MCPServerBase


class CalendarMCPServer(MCPServerBase):
    """Registers calendar tools, resources, and prompts."""

    name = "cortexflow-calendar"

    def register(self, app: FastMCP) -> None:
        """Attach MCP primitives."""

        @app.tool()
        def list_events(day: str = "today") -> str:
            """List calendar events for the requested day."""

            return json.dumps(cal.list_events(day))

        @app.tool()
        def find_free_slot(day_hint: str, duration_minutes: int = 30) -> str:
            """Find next synthetic free slot."""

            return json.dumps(cal.find_free_slot(day_hint, duration_minutes))

        @app.tool()
        def create_event(title: str, start_iso: str, end_iso: str) -> str:
            """Persist a mock calendar block."""

            return json.dumps(cal.create_event(title, start_iso, end_iso))

        @app.resource("calendar://events/today")
        def resource_events_today() -> str:
            """Serialized agenda for today."""

            return cal.events_today_resource()

        @app.prompt()
        def scheduling_assistant(request: str) -> str:
            """Prompt scaffold for calendar reasoning."""

            return f"Plan calendar actions for: {request}"


def main() -> None:
    """Launch stdio MCP server."""

    server = CalendarMCPServer()
    app = server.build()
    app.run()


if __name__ == "__main__":
    main()
