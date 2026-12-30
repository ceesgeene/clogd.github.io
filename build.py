# /// script
# requires-python = ">=3.12"
# dependencies = ["markdown-it-py==4.2.0", "mdit-py-plugins==0.8.0"]
# ///
"""Build clogd.github.io: the landing page and every released version of the spec.

    uv run build.py --spec PATH --out DIR

PATH is a clone of clogd/clogd-spec with its tags. Each minor version is built from its
highest vX.Y.Z tag into DIR/spec/X.Y/; DIR/spec/ redirects to the newest. Only what a tag
holds is used, so a version's pages never change after its release, apart from the page
layout and the version list.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import shutil
import subprocess
from pathlib import Path

from markdown_it import MarkdownIt
from mdit_py_plugins.anchors import anchors_plugin

ROOT = Path(__file__).resolve().parent
REPO = "https://github.com/clogd/clogd-spec"
TAG = re.compile(r"^v(\d+)\.(\d+)\.(\d+)$")
LINK = re.compile(r"\]\(([^)\s]+)\)")
SITE = "https://clogd.github.io/"
SCHEMA = "vectors.schema.json"
# The schema's path in the repository: conformance/schema.json until 0.1, then its current name.
SCHEMAS = {"../conformance/schema.json", f"../conformance/{SCHEMA}"}

md = (
    MarkdownIt("commonmark", {"html": False, "typographer": False})
    .enable("table")
    .enable("strikethrough")
    .use(anchors_plugin, min_level=1, max_level=4)
)


def git(spec: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(spec), *args], check=True, capture_output=True, text=True
    ).stdout


def versions(spec: Path) -> dict[str, str]:
    """Minor version ("0.2") to its highest release tag ("v0.2.1"), oldest first."""
    best: dict[tuple[int, int], tuple[int, str]] = {}
    for tag in git(spec, "tag", "--list", "v*").split():
        if m := TAG.match(tag):
            major, minor, patch = map(int, m.groups())
            if patch >= best.get((major, minor), (-1, ""))[0]:
                best[(major, minor)] = (patch, tag)
    return {f"{a}.{b}": tag for (a, b), (_, tag) in sorted(best.items())}


def links(text: str, tag: str) -> str:
    """Point the spec's relative links at the built pages, or at the repository for the rest."""

    def target(m: re.Match[str]) -> str:
        url = m.group(1)
        if re.match(r"^[a-z]+:|^#", url):
            return m.group(0)
        path, _, fragment = url.partition("#")
        fragment = f"#{fragment}" if fragment else ""
        if "/" not in path and path.endswith(".md"):
            page = "index" if path == "README.md" else path[:-3]
            return f"]({page}.html{fragment})"
        if "/" not in path:
            return m.group(0)  # copied next to the pages, such as grammar.ebnf
        if path in SCHEMAS:
            return f"](conformance/{SCHEMA}{fragment})"
        path = path.removeprefix("../")
        kind = "tree" if path.endswith("/") else "blob"
        return f"]({REPO}/{kind}/{tag}/{path}{fragment})"

    return LINK.sub(target, text)


def title(text: str) -> str:
    m = re.search(r"^# (.+)$", text, re.MULTILINE)
    return m.group(1).strip() if m else "CLOGD"


def page(name: str, body: str, *, base: str, nav: str = "", head: str = "") -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(name)}</title>
<link rel="stylesheet" href="{base}style.css">
{head}</head>
<body>
<header><a class="home" href="{base}">CLOGD</a>{nav}</header>
<main>
{body}</main>
<footer>MIT licence · <a href="https://github.com/clogd">github.com/clogd</a></footer>
</body>
</html>
"""


def build_version(
    spec: Path, out: Path, minor: str, tag: str, all_versions: dict[str, str]
) -> None:
    target = out / "spec" / minor
    target.mkdir(parents=True)
    files = git(spec, "ls-tree", "--name-only", tag, "spec/", "conformance/vectors/").split()
    chapters = [f for f in files if f.startswith("spec/") and f.endswith(".md")]

    readme = git(spec, "show", f"{tag}:spec/README.md")
    order = re.findall(r"\]\(([\w-]+\.md)\)", readme)
    menu = "".join(
        f'<a href="{c[:-3]}.html">{html.escape(title(git(spec, "show", f"{tag}:spec/{c}")))}</a>'
        for c in order
    )
    others = "".join(
        f'<a href="../{v}/"{' aria-current="page"' if v == minor else ""}>{v}</a>'
        for v in reversed(all_versions)
    )
    nav = (
        f'<nav class="chapters">{menu}<a href="grammar.ebnf">Grammar</a></nav>'
        f'<nav class="versions"><span>Version</span>{others}</nav>'
    )
    for chapter in chapters:
        text = links(git(spec, "show", f"{tag}:{chapter}"), tag)
        name = Path(chapter).stem
        file = "index.html" if name == "README" else f"{name}.html"
        (target / file).write_text(
            page(f"{title(text)} · CLOGD {minor}", md.render(text), base="../../", nav=nav)
        )

    (target / "grammar.ebnf").write_text(git(spec, "show", f"{tag}:spec/grammar.ebnf"))

    # The conformance files at their repository paths, with the schema under its current name.
    vectors = target / "conformance" / "vectors"
    vectors.mkdir(parents=True)
    for f in files:
        if f.startswith("conformance/vectors/"):
            (vectors / Path(f).name).write_text(git(spec, "show", f"{tag}:{f}"))
    schema = next(
        git(spec, "show", f"{tag}:{p.removeprefix('../')}")
        for p in sorted(SCHEMAS, key=len, reverse=True)
        if git(spec, "ls-tree", "--name-only", tag, p.removeprefix("../"))
    )
    (target / "conformance" / SCHEMA).write_text(schema)
    # Also at the address its $id gives, which released packages keep (0.1: spec/0.1/schema.json).
    own = json.loads(schema).get("$id", "")
    if own.startswith(SITE) and not (out / own.removeprefix(SITE)).exists():
        (out / own.removeprefix(SITE)).write_text(schema)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument(
        "--spec", type=Path, required=True, help="clone of clogd/clogd-spec with tags"
    )
    parser.add_argument("--out", type=Path, default=ROOT / "_site")
    args = parser.parse_args()

    shutil.rmtree(args.out, ignore_errors=True)
    args.out.mkdir(parents=True)
    (args.out / ".nojekyll").touch()
    shutil.copy(ROOT / "site" / "style.css", args.out / "style.css")

    all_versions = versions(args.spec)
    if not all_versions:
        raise SystemExit(f"no release tags (vX.Y.Z) in {args.spec}")
    for minor, tag in all_versions.items():
        build_version(args.spec, args.out, minor, tag, all_versions)
        print(f"spec/{minor}/ from {tag}")

    latest = next(reversed(all_versions))
    (args.out / "spec" / "index.html").write_text(
        page(
            "CLOGD specification",
            f'<p>The newest version is <a href="{latest}/">{latest}</a>.</p>\n',
            base="../",
            head=f'<meta http-equiv="refresh" content="0; url={latest}/">\n'
            f'<link rel="canonical" href="{latest}/">\n',
        )
    )
    landing = (ROOT / "site" / "index.md").read_text().replace("{latest}", latest)
    (args.out / "index.html").write_text(page("CLOGD", md.render(landing), base=""))
    print(f"index.html, spec/ → {latest}")


if __name__ == "__main__":
    main()
