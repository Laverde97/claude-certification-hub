"""Resolve MCP server configuration: merge by scope, expand ${VAR} and ${VAR:-default}, lint secrets.

Teaching model of documented behaviour (Claude Code MCP page, consulted 2026-11-28): project servers live in
`.mcp.json`, user servers in `~/.claude.json`, `${VAR}` / `${VAR:-default}` expand in command, args, env, url
and headers, and when a name exists in several scopes the whole entry of the winning scope is used (the docs
order local > project > user; this model has only project and user, and never merges fields). What is a
TEACHING CHOICE here: a server with an unset variable is reported as unavailable. Claude Code itself warns and
still loads the server with the `${VAR}` text unexpanded; the model is deliberately stricter.
"""
from __future__ import annotations

import re

SCOPES = ("project", "user")
PRECEDENCE = ("project", "user")  # documented order (local > project > user, restricted to the two modelled scopes): first wins
EXPANDABLE = ("command", "args", "env", "url", "headers")
_VAR = re.compile(r"\$\{([A-Za-z_][A-Za-z0-9_]*)(?::-([^}]*))?\}")
_SECRET_KEY = re.compile(r"(token|secret|password|passwd|api[-_]?key|authorization|credential)", re.I)
_DEFAULT = re.compile(r"\$\{[A-Za-z_][A-Za-z0-9_]*:-[^}]+\}")
_SECRET_ARG = re.compile(r"^--?(token|api[-_]?key|password|secret)=(.+)$", re.I)


def expand(value: str, env: dict[str, str]) -> tuple[str, list[str]]:
    """Expand ${VAR} and ${VAR:-default}. Returns the text and the names that were unset and had no default."""
    missing: list[str] = []

    def sub(m: re.Match) -> str:
        name, default = m.group(1), m.group(2)
        if name in env:
            return env[name]
        if default is not None:
            return default
        missing.append(name)
        return m.group(0)

    return _VAR.sub(sub, value), missing


def expand_server(server: dict, env: dict[str, str]) -> tuple[dict, list[str]]:
    """Expand the documented fields of one server entry."""
    out, missing = dict(server), []
    for field in EXPANDABLE:
        if field not in server:
            continue
        value = server[field]
        if isinstance(value, str):
            out[field], m = expand(value, env)
            missing += m
        elif isinstance(value, list):
            pairs = [expand(v, env) for v in value]
            out[field] = [p[0] for p in pairs]
            missing += [n for p in pairs for n in p[1]]
        elif isinstance(value, dict):
            pairs = {k: expand(v, env) for k, v in value.items()}
            out[field] = {k: p[0] for k, p in pairs.items()}
            missing += [n for p in pairs.values() for n in p[1]]
    return out, missing


def resolve(project: dict, user: dict, env: dict[str, str]) -> dict:
    """Merge the two scopes. Returns {'servers': {name: {...}}, 'unavailable': {name: [vars]}}.

    A server whose variables cannot be expanded is reported as unavailable. Claude Code warns and loads it
    with the text unexpanded; reporting it as unavailable is a deliberately stricter teaching choice.
    """
    by_scope = {"project": project.get("mcpServers", {}), "user": user.get("mcpServers", {})}
    servers: dict[str, dict] = {}
    unavailable: dict[str, list[str]] = {}
    names = sorted({n for s in by_scope.values() for n in s})
    for name in names:
        defined_in = [s for s in PRECEDENCE if name in by_scope[s]]
        winner = defined_in[0]
        config, missing = expand_server(by_scope[winner][name], env)
        if missing:
            unavailable[name] = sorted(set(missing))
            continue
        servers[name] = {"scope": winner, "shadowed": defined_in[1:], "config": config}
    return {"servers": servers, "unavailable": unavailable}


def needs_approval(scope: str, interactive: bool) -> bool:
    """Interactive sessions ask before using a project-scoped server; `claude -p` and Agent SDK runs load
    project servers without asking unless something blocks them (documented, consulted 2026-11-28)."""
    return scope == "project" and interactive


def lint_secrets(project: dict) -> list[str]:
    """Findings for literal secrets in a project file meant to be committed. A plain ${VAR} reference is fine;
    a ${VAR:-default} with a non-empty default in a secret-looking field is flagged, because the default is a literal."""
    findings: list[str] = []
    for name, server in sorted(project.get("mcpServers", {}).items()):
        for section in ("env", "headers"):
            for key, value in sorted(server.get(section, {}).items()):
                if _SECRET_KEY.search(key) and "${" not in value:
                    findings.append(f"{name}.{section}.{key}: literal value for a secret-looking field")
                elif _SECRET_KEY.search(key) and _DEFAULT.search(value):
                    findings.append(f"{name}.{section}.{key}: default value inside a reference to a secret-looking field")
        for arg in server.get("args", []):
            m = _SECRET_ARG.match(arg)
            if m and "${" not in m.group(2):
                findings.append(f"{name}.args: literal value after --{m.group(1)}=")
            elif m and _DEFAULT.search(m.group(2)):
                findings.append(f"{name}.args: default value inside a reference after --{m.group(1)}=")
        url = server.get("url", "")
        if re.search(r"://[^/@\s]+:[^/@\s]+@", url):
            findings.append(f"{name}.url: credentials embedded in the URL")
    return findings
