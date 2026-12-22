import unittest

from update_latest import END, START, pick_repos, render_table, replace_block


def repo(name, **overrides):
    base = {
        "name": name, "html_url": f"https://github.com/u/{name}", "description": None,
        "language": None, "pushed_at": "2026-01-02T03:04:05Z", "fork": False, "archived": False,
    }
    return {**base, **overrides}


class UpdateLatestTest(unittest.TestCase):
    def test_skips_forks_archived_and_profile_repo(self):
        repos = [repo("U"), repo("f", fork=True), repo("a", archived=True), repo("keep")]
        self.assertEqual([r["name"] for r in pick_repos(repos, "u")], ["keep"])

    def test_row_escapes_pipes_and_backslashes(self):
        readme = f"x\n{START}\nold\n{END}\ny"
        new = replace_block(readme, render_table([repo("r", description=r"a|b \d")]))
        self.assertIn(r"| a/b \d | - | 2026-01-02 |", new)
        self.assertNotIn("old", new)

    def test_missing_markers(self):
        with self.assertRaises(ValueError):
            replace_block("nothing here", "t")


if __name__ == "__main__":
    unittest.main()
