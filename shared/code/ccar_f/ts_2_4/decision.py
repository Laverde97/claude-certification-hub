"""Community server or custom server? A small decision helper that returns its reasons."""
from __future__ import annotations


def choose_server(need: dict) -> dict:
    """need keys: standard_integration (bool), community_server_exists (bool), team_specific_workflow (bool).

    Rule of thumb from the guide: take an existing community server for a standard integration and keep custom
    servers for workflows specific to the team. The helper adds the checks a community choice still needs.
    """
    reasons: list[str] = []
    if need["team_specific_workflow"]:
        reasons.append("the workflow is specific to this team, so no community server can already encode it")
        return {"choice": "custom", "reasons": reasons, "checks": ["scope the tools narrowly (TS 2.3)", "write precise descriptions (TS 2.1)"]}
    if need["standard_integration"] and need["community_server_exists"]:
        reasons.append("a standard integration with an existing server: building it again duplicates maintained work")
        return {"choice": "community", "reasons": reasons,
                "checks": ["read the tool list and permissions before enabling it", "pass credentials only through ${VAR}", "pin or review the version you run"]}
    if need["standard_integration"]:
        reasons.append("a standard integration, but no existing server was found: search again before building")
        return {"choice": "custom (after a second search)", "reasons": reasons, "checks": ["record why none fit", "keep the server small"]}
    reasons.append("not a standard integration and not a team-specific workflow: clarify the need first")
    return {"choice": "undecided", "reasons": reasons, "checks": ["state what the agent must be able to do"]}
