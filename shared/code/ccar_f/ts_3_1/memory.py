"""A memory loader: which CLAUDE.md files are read, in what order, and which `@` imports are expanded.

TEACHING MODEL over an in-memory file tree. Documented behaviours it follows (Claude Code memory documentation,
re-verified 2026-11-29; discrepancies X-05 and X-06):

* levels: managed policy, user (`~/.claude/CLAUDE.md`), project (`./CLAUDE.md` or `./.claude/CLAUDE.md`) and
  `./CLAUDE.local.md` (yours only; the documentation asks you to add it to .gitignore);
* the working directory and every directory above it load at launch, and `CLAUDE.local.md` is appended after
  `CLAUDE.md` in the same directory;
* files are concatenated, not overriding: the ones closer to the launch directory are read later; conflicting
  instructions may be resolved arbitrarily, so the model never picks a winner;
* a CLAUDE.md in a subdirectory loads when Claude reads, writes or edits a file in that subdirectory;
* `@path` imports resolve relative to the importing file, to a maximum of four hops, are skipped inside code spans
  and code blocks, and an import outside the project triggers an approval dialog;
* `.claude/rules/` is discovered recursively (also `~/.claude/rules/`); a rule without `paths` loads at launch.
  Path-scoped rules are TS 3.3: the model only reports them as not loaded at launch.

TEACHING CHOICES (not statements about the product): the order managed, user, then the project files from the root
down to the launch directory; inside one directory `CLAUDE.md` before `.claude/CLAUDE.md`, then rules; an import needs a `.` or a `/` in
it to count as a path; a file imported twice is loaded once; a cycle is cut where it closes; a hop counts from 0 for a
file loaded directly.
"""
from __future__ import annotations

import posixpath
import re
from dataclasses import dataclass, field

MAX_HOPS = 4
MANAGED_PATH = "<managed>/CLAUDE.md"

SHARING = {
    "managed": "set by the organisation",
    "user": "only you, all projects, not shared",
    "project": "the team, through version control",
    "local": "only you, this project, keep it in .gitignore",
}


def scope_of(path: str) -> str:
    if path.startswith("<managed>/"):
        return "managed"
    if path.startswith("~/"):
        return "user"
    if posixpath.basename(path) == "CLAUDE.local.md":
        return "local"
    return "project"


def is_memory_candidate(path: str) -> bool:
    base = posixpath.basename(path)
    return base in ("CLAUDE.md", "CLAUDE.local.md") or path.endswith("/.claude/CLAUDE.md") or path == ".claude/CLAUDE.md"


def _mask_code(text: str) -> list[str]:
    """Lines with fenced blocks and inline code spans blanked out (line numbers are preserved)."""
    out, fenced = [], False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            fenced = not fenced
            out.append("")
        elif fenced:
            out.append("")
        else:
            out.append(re.sub(r"`[^`\n]*`", "", line))
    return out


def find_imports(text: str) -> list[tuple[int, str]]:
    """(line number, reference) for every `@path` outside code. An `@` glued to a word (an address) is not an import."""
    found = []
    for n, line in enumerate(_mask_code(text), 1):
        for m in re.finditer(r"(?:^|(?<=\s))@(\S+)", line):
            ref = m.group(1).rstrip(".,;:)")
            if "/" in ref or "." in ref:
                found.append((n, ref))
    return found


def resolve(importer: str, ref: str) -> str:
    """Relative to the importing file; `~/` starts at the user's home."""
    if ref.startswith("~/"):
        return ref
    return posixpath.normpath(posixpath.join(posixpath.dirname(importer), ref))


def parse_frontmatter_paths(text: str) -> bool:
    """True when the file starts with front matter that declares `paths` (a path-scoped rule, TS 3.3)."""
    if not text.startswith("---\n"):
        return False
    head = text.split("\n---", 1)[0]
    return re.search(r"^paths\s*:", head, re.M) is not None


@dataclass
class Loaded:
    path: str
    scope: str
    why: str
    hop: int
    text: str

    @property
    def lines(self) -> int:
        return len(self.text.splitlines())


@dataclass
class Memory:
    files: dict[str, str]
    launch: str = ""
    approved_external: frozenset = frozenset()
    loaded: list[Loaded] = field(default_factory=list)
    skipped: list[tuple[str, str]] = field(default_factory=list)

    def __post_init__(self) -> None:
        self._load_launch()

    # ---- loading ------------------------------------------------------------------------------------------
    def _dirs_to_launch(self) -> list[str]:
        parts = [p for p in self.launch.split("/") if p]
        return [""] + ["/".join(parts[:i]) for i in range(1, len(parts) + 1)]

    def _rule_files(self, prefix: str) -> list[str]:
        return sorted(p for p in self.files if p.startswith(prefix) and p.endswith(".md"))

    def _load_launch(self) -> None:
        if MANAGED_PATH in self.files:
            self._load(MANAGED_PATH, "launch", 0, ())
        if "~/.claude/CLAUDE.md" in self.files:
            self._load("~/.claude/CLAUDE.md", "launch", 0, ())
        self._load_rules("~/.claude/rules/")
        for d in self._dirs_to_launch():
            why = "launch" if d == self.launch else "launch (parent directory)"
            for name in ("CLAUDE.md", ".claude/CLAUDE.md"):
                self._load_if_present(posixpath.join(d, name), why)
            if d == "":
                self._load_rules(".claude/rules/")
            self._load_if_present(posixpath.join(d, "CLAUDE.local.md"), why)

    def _load_if_present(self, path: str, why: str) -> None:
        if path in self.files:
            self._load(path, why, 0, ())

    def _load_rules(self, prefix: str) -> None:
        for path in self._rule_files(prefix):
            if parse_frontmatter_paths(self.files[path]):
                self.skipped.append((path, "path-scoped rule: not loaded at launch (TS 3.3)"))
            else:
                self._load(path, "rules, no paths", 0, ())

    def _is_loaded(self, path: str) -> bool:
        return any(item.path == path for item in self.loaded)

    def _load(self, path: str, why: str, hop: int, chain: tuple) -> None:
        if self._is_loaded(path):
            return
        text = self.files[path]
        self.loaded.append(Loaded(path, scope_of(path), why, hop, text))
        for _, ref in find_imports(text):
            target = resolve(path, ref)
            label = f"@{ref} (from {path})"
            if target in chain or target == path:
                self.skipped.append((label, "import cycle: already being loaded"))
            elif hop + 1 > MAX_HOPS:
                self.skipped.append((label, f"beyond {MAX_HOPS} hops"))
            elif target not in self.files:
                self.skipped.append((label, "file not found"))
            elif self._external(path, target) and target not in self.approved_external:
                self.skipped.append((label, "outside the project: waits for approval"))
            else:
                self._load(target, f"import from {path}", hop + 1, chain + (path,))

    def _external(self, importer: str, target: str) -> bool:
        outside = target.startswith(("~/", "<managed>/", "../"))
        return outside and scope_of(importer) in ("project", "local")

    # ---- loading on demand ----------------------------------------------------------------------------------
    def touch(self, file_path: str) -> list[str]:
        """Claude reads, writes or edits `file_path`: CLAUDE.md files of its directories load, root first."""
        newly = []
        parts = posixpath.dirname(file_path).split("/") if "/" in file_path else []
        for i in range(1, len(parts) + 1):
            d = "/".join(parts[:i])
            for name in ("CLAUDE.md", ".claude/CLAUDE.md", "CLAUDE.local.md"):
                p = posixpath.join(d, name)
                if p in self.files and not self._is_loaded(p):
                    before = len(self.loaded)
                    self._load(p, f"touched {file_path}", 0, ())
                    newly.extend(item.path for item in self.loaded[before:])
        return newly

    # ---- views ---------------------------------------------------------------------------------------------
    def order(self) -> list[str]:
        return [item.path for item in self.loaded]

    def text(self) -> str:
        return "\n".join(f"<!-- {item.path} -->\n{item.text}" for item in self.loaded)

    def sources_of(self, snippet: str) -> list[Loaded]:
        return [item for item in self.loaded if snippet in item.text]

    def not_loaded(self) -> list[tuple[str, str]]:
        rows = []
        for path in sorted(self.files):
            if is_memory_candidate(path) and not self._is_loaded(path):
                rows.append((path, "its directory has not been touched yet (loads when a file there is read, written or edited)"))
        return rows + list(self.skipped)
