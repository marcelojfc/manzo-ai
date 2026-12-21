"""Regression tests for the account-migration URL rewrite."""
import importlib.util
import tempfile
import unittest
from pathlib import Path

THEME = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("rewrite_owner_urls", THEME / "rewrite-owner-urls.py")
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class RewriteOwnerUrlsTest(unittest.TestCase):
    def rewrite(self, text: str) -> str:
        with tempfile.TemporaryDirectory() as folder:
            page = Path(folder) / "index.html"
            page.write_text(text, encoding="utf-8")
            MODULE.rewrite(Path(folder), "manzo8b", "marcelojfc")
            return page.read_text(encoding="utf-8")

    def test_portfolio_urls_from_both_former_names(self):
        for name in ("marcelus", "marcelus-v-v01"):
            for path in ("library/", "it/library/", "es/library/", "it/about/"):
                with self.subTest(name=name, path=path):
                    self.assertEqual(
                        self.rewrite(f"https://manzo8b.github.io/{name}/{path}"),
                        f"https://marcelojfc.github.io/portfolio/{path}",
                    )
            with self.subTest(name=name, host="github.com"):
                self.assertEqual(
                    self.rewrite(f"https://github.com/manzo8b/{name}/blob/abc/prompts/formazione.md#L54"),
                    "https://github.com/marcelojfc/portfolio/blob/abc/prompts/formazione.md#L54",
                )

    def test_other_projects_keep_their_name(self):
        self.assertEqual(
            self.rewrite("https://manzo8b.github.io/manzo-ai/it/"),
            "https://marcelojfc.github.io/manzo-ai/it/",
        )


if __name__ == "__main__":
    unittest.main()
