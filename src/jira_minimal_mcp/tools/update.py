"""Update and assign tools."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from mcp.server.fastmcp import FastMCP

    from jira_minimal_mcp.client import JiraClient


def register_tools(mcp: FastMCP, client: JiraClient) -> None:
    """Register update tools."""

    @mcp.tool()
    def jira_update_issue(
        issue_key: str,
        summary: str | None = None,
        description: str | None = None,
    ) -> str:
        """Update Jira issue fields (summary, description)."""
        fields: dict = {}
        if summary:
            fields["summary"] = summary
        if description:
            fields["description"] = {
                "type": "doc",
                "version": 1,
                "content": [
                    {
                        "type": "paragraph",
                        "content": [{"type": "text", "text": description}],
                    }
                ],
            }
        if not fields:
            return "No fields to update"
        client.update_issue(issue_key, fields)
        return f"Updated issue: {issue_key}"

    @mcp.tool()
    def jira_assign_issue(issue_key: str, account_id: str | None = None) -> str:
        """Assign issue to user by account ID. Pass None to unassign."""
        client.assign_issue(issue_key, account_id)
        action = "Unassigned" if account_id is None else f"Assigned to {account_id}"
        return f"{action}: {issue_key}"
