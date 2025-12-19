"""Jira REST API client."""

from __future__ import annotations

import httpx


class JiraClient:
    """Simple Jira REST API client using httpx."""

    def __init__(self, url: str, username: str, token: str):
        self.base_url = url.rstrip("/")
        self.auth = (username, token)
        self._client = httpx.Client(auth=self.auth, timeout=30.0)

    def _api(self, endpoint: str) -> str:
        return f"{self.base_url}/rest/api/3/{endpoint}"

    def get_issue(self, issue_key: str, expand: str = "renderedFields") -> dict:
        """Get issue by key."""
        resp = self._client.get(
            self._api(f"issue/{issue_key}"),
            params={"expand": expand},
        )
        resp.raise_for_status()
        return resp.json()

    def search(
        self,
        jql: str,
        max_results: int = 50,
        fields: list[str] | None = None,
    ) -> dict:
        """Search issues by JQL."""
        params: dict = {"jql": jql, "maxResults": max_results}
        if fields:
            params["fields"] = ",".join(fields)
        resp = self._client.get(self._api("search"), params=params)
        resp.raise_for_status()
        return resp.json()

    def create_issue(
        self,
        project_key: str,
        summary: str,
        issue_type: str,
        description: str | None = None,
    ) -> dict:
        """Create new issue."""
        payload: dict = {
            "fields": {
                "project": {"key": project_key},
                "summary": summary,
                "issuetype": {"name": issue_type},
            }
        }
        if description:
            payload["fields"]["description"] = {
                "type": "doc",
                "version": 1,
                "content": [
                    {
                        "type": "paragraph",
                        "content": [{"type": "text", "text": description}],
                    }
                ],
            }
        resp = self._client.post(self._api("issue"), json=payload)
        resp.raise_for_status()
        return resp.json()

    def update_issue(self, issue_key: str, fields: dict) -> None:
        """Update issue fields."""
        resp = self._client.put(
            self._api(f"issue/{issue_key}"),
            json={"fields": fields},
        )
        resp.raise_for_status()

    def assign_issue(self, issue_key: str, account_id: str | None) -> None:
        """Assign issue to user (None = unassign)."""
        resp = self._client.put(
            self._api(f"issue/{issue_key}/assignee"),
            json={"accountId": account_id},
        )
        resp.raise_for_status()

    def get_comments(self, issue_key: str) -> dict:
        """Get issue comments."""
        resp = self._client.get(self._api(f"issue/{issue_key}/comment"))
        resp.raise_for_status()
        return resp.json()

    def add_comment(self, issue_key: str, body: str) -> dict:
        """Add comment to issue."""
        payload = {
            "body": {
                "type": "doc",
                "version": 1,
                "content": [
                    {
                        "type": "paragraph",
                        "content": [{"type": "text", "text": body}],
                    }
                ],
            }
        }
        resp = self._client.post(
            self._api(f"issue/{issue_key}/comment"),
            json=payload,
        )
        resp.raise_for_status()
        return resp.json()
