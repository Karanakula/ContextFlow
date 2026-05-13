"""Email MCP server."""

from __future__ import annotations

import json

from mcp.server.fastmcp import FastMCP

from app.mcp import email_tools as mail
from app.mcp.base import MCPServerBase


class EmailMCPServer(MCPServerBase):
    """Mock Gmail-like tooling."""

    name = "cortexflow-email"

    def register(self, app: FastMCP) -> None:
        """Register tools/resources."""

        @app.tool()
        def list_inbox() -> str:
            """Return inbox snapshot."""

            return json.dumps(mail.list_inbox())

        @app.tool()
        def get_email(email_id: str) -> str:
            """Fetch email body."""

            msg = mail.get_email(email_id)
            return json.dumps(msg or {})

        @app.tool()
        def draft_reply(email_id: str, body: str) -> str:
            """Store draft response."""

            return json.dumps(mail.draft_reply(email_id, body))

        @app.tool()
        def send_email(email_id: str) -> str:
            """Simulate send."""

            return json.dumps(mail.send_email(email_id))

        @app.resource("email://inbox/unread")
        def unread_stream() -> str:
            """Unread subjects."""

            return mail.unread_resource()

        @app.prompt()
        def reply_prompt(subject: str, tone: str = "professional") -> str:
            """Drafting scaffold."""

            return f"Write a {tone} reply regarding: {subject}"


def main() -> None:
    """Launch stdio MCP server."""

    server = EmailMCPServer()
    app = server.build()
    app.run()


if __name__ == "__main__":
    main()
