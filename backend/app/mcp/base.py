"""Shared MCP server scaffolding."""

from __future__ import annotations

from abc import ABC, abstractmethod

from mcp.server.fastmcp import FastMCP


class MCPServerBase(ABC):
    """Wrap FastMCP creation for CortexFlow processes."""

    name: str

    @abstractmethod
    def register(self, app: FastMCP) -> None:
        """Attach tools, prompts, and resources."""

    def build(self) -> FastMCP:
        """Construct configured FastMCP instance."""

        app = FastMCP(self.name, json_response=True)
        self.register(app)
        return app
