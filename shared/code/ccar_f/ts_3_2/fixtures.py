"""Synthetic file trees. Nothing is read from disk; every file is a plain string.

Paths are labels of the model: `<enterprise>/` stands for an organisation-managed location, `~/` for the home directory,
`<plugin:NAME>/` for an installed plugin. The real enterprise and plugin paths are not needed for the judgement.
"""
from __future__ import annotations

WORLD: dict[str, str] = {
    # ---- the team's repository (committed) ------------------------------------------------------------------
    ".claude/skills/review/SKILL.md": (
        "---\n"
        "description: Review this branch's diff for missing tests, unmapped errors and committed secrets\n"
        "---\n"
        "Review the diff. Look for three things: tests added for new code, every new error mapped, no secrets in the change.\n"
    ),
    ".claude/skills/fix-issue/SKILL.md": (
        "---\n"
        "description: Fix one tracker issue end to end\n"
        "argument-hint: [issue-number]\n"
        "allowed-tools: Read, Edit, Bash\n"
        "---\n"
        "Fix issue $ARGUMENTS. Read the issue, locate the code, make the change and run the tests.\n"
    ),
    ".claude/skills/audit-codebase/SKILL.md": (
        "---\n"
        "description: Audit a package for dead code and risky patterns and report the findings\n"
        "context: fork\n"
        "agent: Explore\n"
        "argument-hint: [package-path]\n"
        "---\n"
        "Audit $0. Read the package, list dead code and risky patterns, and return one short report.\n"
    ),
    ".claude/skills/security-baseline/SKILL.md": (
        "---\n"
        "description: The project's own security baseline checks\n"
        "---\n"
        "Check the project's security baseline.\n"
    ),
    ".claude/commands/fix-issue.md": (
        "---\n"
        "description: Older command file for fixing an issue\n"
        "---\n"
        "Fix issue $ARGUMENTS the old way.\n"
    ),
    ".claude/commands/deploy-notes.md": (
        "---\n"
        "description: Draft release notes from merged pull requests\n"
        "argument-hint: [version]\n"
        "---\n"
        "Draft the release notes for version $ARGUMENTS from the merged pull requests.\n"
    ),
    ".claude/commands/standup.md": (
        "---\n"
        "description: Team standup summary\n"
        "---\n"
        "Summarise yesterday's merged work for the team standup.\n"
    ),
    # a command file must not carry `name` or `paths`: the name comes from the file
    ".claude/commands/triage.md": (
        "---\n"
        "name: triage-bugs\n"
        "description: Triage new bugs\n"
        "---\n"
        "Triage the new bugs.\n"
    ),
    # ---- one person's own files (never in a clone) ----------------------------------------------------------
    "~/.claude/skills/review/SKILL.md": (
        "---\n"
        "description: My own stricter review\n"
        "---\n"
        "Review the diff and be stricter about naming.\n"
    ),
    "~/.claude/commands/standup.md": (
        "---\n"
        "description: My standup notes\n"
        "---\n"
        "Write my own standup notes.\n"
    ),
    # ---- organisation and plugin ----------------------------------------------------------------------------
    "<enterprise>/skills/security-baseline/SKILL.md": (
        "---\n"
        "description: The organisation's mandatory security baseline\n"
        "---\n"
        "Apply the organisation's security baseline.\n"
    ),
    "<plugin:acme-tools>/skills/lint/SKILL.md": (
        "---\n"
        "description: Run the plugin's linter\n"
        "---\n"
        "Run the linter.\n"
    ),
}

# ---- invalid files for the validator -------------------------------------------------------------------------
BAD_SKILLS: dict[str, str] = {
    ".claude/skills/typo/SKILL.md": "---\ndescription: A skill with a misspelt field\nallowed_tools: Read\n---\nDo the thing.\n",
    ".claude/skills/orphan-agent/SKILL.md": "---\ndescription: Names an agent but never forks\nagent: Explore\n---\nDo the thing.\n",
    ".claude/skills/hint-without-use/SKILL.md": "---\ndescription: Hint with no placeholder\nargument-hint: [path]\n---\nCheck the whole repository.\n",
    ".claude/skills/silent-arguments/SKILL.md": "---\ndescription: Uses arguments but does not say so\n---\nMigrate $ARGUMENTS to the new API.\n",
    ".claude/skills/no-description/SKILL.md": "---\nargument-hint: [x]\n---\nUse $ARGUMENTS.\n",
    ".claude/skills/fork-needs-chat/SKILL.md": "---\ndescription: Write up the bug we discussed\ncontext: fork\n---\nWrite up the bug we discussed earlier in this conversation.\n",
}

# ---- the three analysis skills of the fork simulator: (tool, words returned to the context) ------------------------
HISTORY_WORDS = 2400          # the conversation so far, in words (the model counts words as a stand-in for tokens)
CONTEXT_LIMIT = 9000          # a made-up working budget, not a product figure

# ---- the instructions the chooser judges -----------------------------------------------------------------------
INSTRUCTIONS = [
    {"id": "naming", "text": "Name database tables in snake_case and singular.", "every_session": True, "workflow": False,
     "words": 14, "description_words": 0, "shared": True},
    {"id": "release", "text": "How to cut a release: bump, tag, changelog, publish, announce.", "every_session": False, "workflow": True,
     "words": 220, "description_words": 12, "shared": True},
    {"id": "my-notes", "text": "My weekly review routine.", "every_session": False, "workflow": True,
     "words": 90, "description_words": 8, "shared": False},
    {"id": "migrations", "text": "Always write reversible migrations; the full procedure for a risky migration follows.", "every_session": True,
     "workflow": True, "words": 180, "description_words": 10, "rule_words": 12, "shared": True},
    {"id": "mood", "text": "Be nice.", "every_session": False, "workflow": False, "words": 2, "description_words": 0, "shared": True},
]
