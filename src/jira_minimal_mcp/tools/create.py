"""Create issue tool."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from mcp.server.fastmcp import FastMCP

    from jira_minimal_mcp.client import JiraClient


def register_tools(mcp: FastMCP, client: JiraClient) -> None:
    """Register create_issue tool."""

    @mcp.tool()
    def jira_create_issue(
        project_key: str,
        summary: str,
        issue_type: str = "Task",
        description: str | None = None,
    ) -> str:
        """Create a new Jira issue. Returns the created issue key."""
        result = client.create_issue(project_key, summary, issue_type, description)
        return f"Created issue: {result['key']}"
