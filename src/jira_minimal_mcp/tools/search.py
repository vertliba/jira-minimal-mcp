"""Search tool: JQL queries."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from mcp.server.fastmcp import FastMCP

    from jira_minimal_mcp.client import JiraClient

from jira_minimal_mcp.formatters import format_search_results


def register_tools(mcp: FastMCP, client: JiraClient) -> None:
    """Register search tool."""

    @mcp.tool()
    def jira_search(jql: str, max_results: int = 20) -> str:
        """Search Jira issues using JQL query. Example: 'project = PROJ AND status = Open'"""
        results = client.search(jql, max_results=max_results)
        return format_search_results(results)
