"""Offline checks for maintained Markdown and the MCP endpoint reference."""
from __future__ import annotations

import ast
import re
import sys
from collections import Counter
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[3]


def prose(text: str) -> str:
    """Exclude fenced examples from link and heading checks."""
    return re.sub(r"(?ms)^(`{3,}|~{3,})[^\n]*\n.*?^\1\s*$", "", text)


def anchors(text: str) -> set[str]:
    seen: Counter[str] = Counter()
    result = set()
    for heading in re.findall(r"(?m)^#{1,6}\s+(.+?)\s*#*\s*$", prose(text)):
        heading = re.sub(r"\[([^]]+)\]\([^)]*\)", r"\1", heading)
        slug = re.sub(r"[^\w\- ]", "", heading.lower()).replace(" ", "-")
        count = seen[slug]
        seen[slug] += 1
        result.add(slug if count == 0 else f"{slug}-{count}")
    result.update(re.findall(r'(?:id|name)=["\x27]([^"\x27]+)', text))
    return result


def check_markdown(path: Path) -> list[str]:
    text = path.read_text()
    errors = []
    fence = None
    for number, line in enumerate(text.splitlines(), 1):
        marker = re.match(r"^\s*(`{3,}|~{3,})", line)
        if marker:
            token = marker[1]
            if fence is None:
                fence = token
            elif token[0] == fence[0] and len(token) >= len(fence):
                fence = None
        if line.rstrip() != line and not line.endswith("  "):
            errors.append(f"{path.relative_to(ROOT)}:{number}: trailing whitespace")
    if fence:
        errors.append(f"{path.relative_to(ROOT)}: unclosed code fence")
    body = prose(text)
    targets = re.findall(r"!?\[[^\]\n]*\]\(([^)\n]+)\)", body)
    targets += re.findall(r"(?m)^\s*\[[^]]+\]:\s*(\S+)", body)
    for raw in targets:
        target = raw.split(' "', 1)[0].strip().strip("<>")
        url = urlsplit(target)
        if url.scheme or url.netloc:
            continue
        dest = (path.parent / unquote(url.path)).resolve() if url.path else path
        if not dest.exists():
            errors.append(f"{path.relative_to(ROOT)}: missing local target {target}")
        elif url.fragment and dest.suffix == ".md":
            if unquote(url.fragment) not in anchors(dest.read_text()):
                errors.append(f"{path.relative_to(ROOT)}: missing heading {target}")
    return errors


def check_endpoints() -> list[str]:
    tree = ast.parse((ROOT / "src/adcs/api/mcp_gateway.py").read_text())
    methods: dict[str, set[str]] = {}
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        for decorator in node.decorator_list:
            if not (isinstance(decorator, ast.Call)
                    and isinstance(decorator.func, ast.Attribute)
                    and isinstance(decorator.func.value, ast.Name)
                    and decorator.func.value.id == "router"
                    and decorator.args and isinstance(decorator.args[0], ast.Constant)):
                continue
            route = decorator.args[0].value
            if isinstance(route, str) and route.endswith("/mcp/v1/streamable-http"):
                if route != "/mcp/v1/streamable-http":
                    methods.setdefault(route, set()).add(decorator.func.attr)
    table = (ROOT / "MCP-SERVER.md").read_text().split("## Product endpoints\n", 1)[1]
    table = table.split("### Total composition", 1)[0]
    documented = re.findall(r"\| `(/[^`]+/mcp/v1/streamable-http)` \|", table)
    errors = []
    for route in sorted(set(methods) ^ set(documented)):
        errors.append(f"MCP endpoint table and registered routes disagree: {route}")
    for route, verbs in methods.items():
        if not {"get", "post"} <= verbs:
            errors.append(f"MCP endpoint lacks GET or POST: {route}")
    if len(documented) != len(set(documented)):
        errors.append("MCP endpoint table contains duplicate routes")
    return errors


def main() -> int:
    files = sorted([*ROOT.glob("*.md"), *(ROOT / "docs").rglob("*.md"),
                    *(ROOT / "infra").rglob("*.md")])
    errors = [error for path in files for error in check_markdown(path)]
    errors.extend(check_endpoints())
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(f"Documentation checks passed: {len(files)} Markdown files and MCP route coverage.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
