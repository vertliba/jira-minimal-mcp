"""Format Jira API responses to readable text."""

from __future__ import annotations


def format_issue(issue: dict) -> str:
    """Format issue to markdown."""
    fields = issue.get("fields", {})
    rendered = issue.get("renderedFields", {})

    # Parse description
    description = rendered.get("description") or ""
    if not description and fields.get("description"):
        description = parse_adf(fields["description"])

    assignee = fields.get("assignee")
    assignee_name = (
        assignee.get("displayName", "Unassigned") if assignee else "Unassigned"
    )

    return f"""# {issue['key']}: {fields.get('summary', '')}

**Status:** {fields.get('status', {}).get('name', '')}
**Type:** {fields.get('issuetype', {}).get('name', '')}
**Assignee:** {assignee_name}
**Priority:** {fields.get('priority', {}).get('name', '')}

## Description
{description}
"""


def format_search_results(results: dict) -> str:
    """Format search results to markdown."""
    issues = results.get("issues", [])
    total = results.get("total", 0)

    lines = [f"Found {total} issues:\n"]
    for issue in issues:
        key = issue["key"]
        summary = issue["fields"].get("summary", "")
        status = issue["fields"].get("status", {}).get("name", "")
        lines.append(f"- **{key}**: {summary} [{status}]")

    return "\n".join(lines)


def parse_adf(adf: dict) -> str:
    """Parse Atlassian Document Format to plain text."""
    if not isinstance(adf, dict):
        return str(adf) if adf else ""

    result = []
    for node in adf.get("content", []):
        node_type = node.get("type", "")

        if node_type == "paragraph":
            text = "".join(_extract_text(node))
            if text:
                result.append(text)
        elif node_type == "heading":
            level = node.get("attrs", {}).get("level", 1)
            text = "".join(_extract_text(node))
            result.append(f"{'#' * level} {text}")
        elif node_type == "bulletList":
            for item in node.get("content", []):
                text = "".join(_extract_text(item))
                result.append(f"- {text}")
        elif node_type == "orderedList":
            for i, item in enumerate(node.get("content", []), 1):
                text = "".join(_extract_text(item))
                result.append(f"{i}. {text}")
        elif node_type == "codeBlock":
            text = "".join(_extract_text(node))
            result.append(f"```\n{text}\n```")

    return "\n\n".join(result)


def _extract_text(node: dict) -> list[str]:
    """Recursively extract text from ADF node."""
    texts = []
    if node.get("type") == "text":
        texts.append(node.get("text", ""))
    for child in node.get("content", []):
        texts.extend(_extract_text(child))
    return texts
