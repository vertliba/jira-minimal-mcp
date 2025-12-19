#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["mcp[cli]", "httpx"]
# ///
"""MCP server entry point with CLI argument parsing."""

import argparse
import os
import sys

from mcp.server.fastmcp import FastMCP

from jira_minimal_mcp.client import JiraClient


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Minimal Jira MCP Server")

    # Jira credentials (can also be set via env)
    parser.add_argument(
        "--url",
        default=os.environ.get("JIRA_URL"),
        help="Jira URL (or JIRA_URL env)",
    )
    parser.add_argument(
        "--username",
        default=os.environ.get("JIRA_USERNAME"),
        help="Jira username/email (or JIRA_USERNAME env)",
    )
    parser.add_argument(
        "--token",
        default=os.environ.get("JIRA_API_TOKEN"),
        help="Jira API token (or JIRA_API_TOKEN env)",
    )

    # Feature flags
    parser.add_argument(
        "--enable-search",
        action="store_true",
        help="Enable jira_search tool",
    )
    parser.add_argument(
        "--enable-create",
        action="store_true",
        help="Enable jira_create_issue tool",
    )
    parser.add_argument(
        "--enable-update",
        action="store_true",
        help="Enable jira_update_issue, jira_assign_issue tools",
    )
    parser.add_argument(
        "--enable-comments",
        action="store_true",
        help="Enable jira_add_comment, jira_get_comments tools",
    )
    parser.add_argument(
        "--enable-all",
        action="store_true",
        help="Enable all optional tools",
    )

    return parser.parse_args()


def main():
    args = parse_args()

    # Validate required credentials
    if not all([args.url, args.username, args.token]):
        print(
            "Error: JIRA_URL, JIRA_USERNAME, JIRA_API_TOKEN required",
            file=sys.stderr,
        )
        sys.exit(1)

    # Create client and server
    client = JiraClient(args.url, args.username, args.token)
    mcp = FastMCP("jira-minimal")

    # Always register base tool
    from jira_minimal_mcp.tools.get_issue import register_tools as register_get_issue

    register_get_issue(mcp, client)

    # Conditionally register optional tools
    if args.enable_all or args.enable_search:
        from jira_minimal_mcp.tools.search import register_tools as register_search

        register_search(mcp, client)

    if args.enable_all or args.enable_create:
        from jira_minimal_mcp.tools.create import register_tools as register_create

        register_create(mcp, client)

    if args.enable_all or args.enable_update:
        from jira_minimal_mcp.tools.update import register_tools as register_update

        register_update(mcp, client)

    if args.enable_all or args.enable_comments:
        from jira_minimal_mcp.tools.comments import register_tools as register_comments

        register_comments(mcp, client)

    mcp.run()


if __name__ == "__main__":
    main()
