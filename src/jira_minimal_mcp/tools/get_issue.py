"""Base tool: get issue by key."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from mcp.server.fastmcp import FastMCP

    from jira_minimal_mcp.client import JiraClient

from jira_minimal_mcp.formatters import format_issue


def register_tools(mcp: FastMCP, client: JiraClient) -> None:
    """Register get_issue tool."""

    @mcp.tool()
    def jira_get_issue(issue_key: str) -> str:
        """Get Jira issue by key (e.g., PROJ-123). Returns summary, status, type, assignee, and description."""
        issue = client.get_issue(issue_key)
        return format_issue(issue)
