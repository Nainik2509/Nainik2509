"""Refresh the 'Latest Repositories' block in README.md from the GitHub API."""
import json
import os
import re
import subprocess
import sys

README = "README.md"
START, END = "<!-- LATEST-REPOS:START -->", "<!-- LATEST-REPOS:END -->"
LIMIT = 5
ABOUT_MAX = 90


def fetch_repos(user):
    """Return the user's repositories, most recently pushed first."""
    url = f"users/{user}/repos?type=owner&sort=pushed&per_page=30"
    return json.loads(subprocess.check_output(["gh", "api", url], text=True))


def pick_repos(repos, user):
    """Keep own, active repositories and leave out the profile repository."""
    return [
        r for r in repos
        if not r["fork"] and not r["archived"] and r["name"].lower() != user.lower()
    ][:LIMIT]


def shorten(text):
    """Make a description safe for one table cell."""
    text = (text or "-").replace("|", "/")
    if len(text) <= ABOUT_MAX:
        return text
    return text[: ABOUT_MAX - 3].rstrip() + "..."


def render_table(repos):
    rows = ["| Repository | About | Language | Updated |", "| :-- | :-- | :-- | :-- |"]
    for r in repos:
        rows.append(
            f"| [**{r['name']}**]({r['html_url']}) | {shorten(r['description'])} "
            f"| {r['language'] or '-'} | {r['pushed_at'][:10]} |"
        )
    return "\n".join(rows)


def replace_block(readme, table):
    """Swap the text between the markers. Raises ValueError if they are missing."""
    pattern = re.compile(re.escape(START) + r".*?" + re.escape(END), re.S)
    new, count = pattern.subn(lambda _: f"{START}\n{table}\n{END}", readme)
    if not count:
        raise ValueError(f"markers not found in {README}")
    return new


def main():
    user = os.environ.get("GH_USER", "Nainik2509")
    with open(README, encoding="utf-8") as f:
        readme = f.read()
    try:
        new = replace_block(readme, render_table(pick_repos(fetch_repos(user), user)))
    except ValueError as error:
        sys.exit(str(error))
    if new == readme:
        print("no change")
        return
    with open(README, "w", encoding="utf-8") as f:
        f.write(new)
    print("README updated")


if __name__ == "__main__":
    main()
