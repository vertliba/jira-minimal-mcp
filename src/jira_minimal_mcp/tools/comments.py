"""Comment tools."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from mcp.server.fastmcp import FastMCP

    from jira_minimal_mcp.client import JiraClient


def register_tools(mcp: FastMCP, client: JiraClient) -> None:
    """Register comment tools."""

    @mcp.tool()
    def jira_get_comments(issue_key: str) -> str:
        """Get all comments for a Jira issue."""
        result = client.get_comments(issue_key)
        comments = result.get("comments", [])

        if not comments:
            return f"No comments on {issue_key}"

        lines = [f"Comments on {issue_key}:\n"]
        for c in comments:
            author = c.get("author", {}).get("displayName", "Unknown")
            created = c.get("created", "")[:10]
            body = c.get("body", {})
            text = _extract_comment_text(body)
            lines.append(f"**{author}** ({created}):\n{text}\n")

        return "\n".join(lines)

    @mcp.tool()
    def jira_add_comment(issue_key: str, comment: str) -> str:
        """Add a comment to a Jira issue."""
        client.add_comment(issue_key, comment)
        return f"Comment added to {issue_key}"


def _extract_comment_text(body: dict) -> str:
    """Extract text from comment body (ADF format)."""
    if not isinstance(body, dict):
        return str(body) if body else ""

    texts = []
    for node in body.get("content", []):
        if node.get("type") == "paragraph":
            for child in node.get("content", []):
                if child.get("type") == "text":
                    texts.append(child.get("text", ""))
    return " ".join(texts)
