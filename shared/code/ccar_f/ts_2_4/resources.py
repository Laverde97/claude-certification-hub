"""A mock MCP server that exposes a content catalogue as resources, and the call counts with and without it.

Mirrors the protocol shape (spec 2026-07-28): resources are identified by URI; `resources/list` enumerates
them, `resources/read` returns one, `resources/templates/list` returns URI templates (RFC 6570). Nothing here
touches a network.
"""
from __future__ import annotations

from .fixtures import ISSUES, OWNERS


class IssueServer:
    """Counts every call, so two ways of answering one question can be compared."""

    def __init__(self) -> None:
        self.calls: list[str] = []
        self._by_id = {i: {"id": i, "title": t, "status": s, "label": lab, "owner": OWNERS[lab]} for i, t, s, lab in ISSUES}

    # tools: the exploratory path
    def list_issue_ids(self) -> list[str]:
        self.calls.append("tool:list_issue_ids")
        return list(self._by_id)

    def get_issue(self, issue_id: str) -> dict:
        self.calls.append(f"tool:get_issue({issue_id})")
        if issue_id not in self._by_id:
            return {"isError": True, "errorCategory": "validation", "isRetryable": False,
                    "description": f"unknown issue id {issue_id!r}", "hint": "ids look like ISS-101"}
        return dict(self._by_id[issue_id])

    # resources: the catalogue path
    def resources_list(self) -> list[dict]:
        self.calls.append("resources/list")
        return [{"uri": f"issues://{i['id']}", "name": i["id"], "description": f"[{i['status']}] {i['title']}"} for i in self._by_id.values()]

    def resources_templates_list(self) -> list[dict]:
        self.calls.append("resources/templates/list")
        return [{"uriTemplate": "issues://{id}", "name": "issue"}]

    def resources_read(self, uri: str) -> dict:
        self.calls.append(f"resources/read({uri})")
        issue_id = uri.removeprefix("issues://")
        if not uri.startswith("issues://") or issue_id not in self._by_id:
            return {"isError": True, "errorCategory": "validation", "isRetryable": False,
                    "description": f"no resource at {uri!r}", "hint": "take a uri from resources/list"}
        return dict(self._by_id[issue_id])


def answer_by_exploring(server: IssueServer, keyword: str) -> list[dict]:
    """Open issues whose title mentions `keyword`, found by listing ids and fetching each one."""
    found = []
    for issue_id in server.list_issue_ids():
        issue = server.get_issue(issue_id)
        if issue["status"] == "open" and keyword in issue["title"].lower():
            found.append(issue)
    return found


def answer_from_catalogue(server: IssueServer, keyword: str) -> list[dict]:
    """The same question: scan the catalogue's summaries, then read only the matches (for their owner)."""
    matches = [r for r in server.resources_list() if r["description"].startswith("[open]") and keyword in r["description"].lower()]
    return [server.resources_read(r["uri"]) for r in matches]


def catalogue_size() -> int:
    """Characters in the catalogue listing: what it costs to have it in view."""
    return sum(len(r["uri"]) + len(r["description"]) for r in IssueServer().resources_list())
