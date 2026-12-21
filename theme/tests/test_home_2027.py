"""Contracts of the Home 2027 publisher that do not need a built site."""
import importlib.util
import re
import sys
import unittest
from pathlib import Path

THEME = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(THEME))
spec = importlib.util.spec_from_file_location("home_2027", THEME / "publish-home-2027.py")
home = importlib.util.module_from_spec(spec)
spec.loader.exec_module(home)
CSS = (THEME / "home-2027.css").read_text(encoding="utf-8")


def luminance(colour):
    colour = colour.lstrip("#")
    if len(colour) == 3:
        colour = "".join(c * 2 for c in colour)
    channels = [int(colour[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    r, g, b = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


class Home2027(unittest.TestCase):
    def test_languages_have_the_same_texts(self):
        keys = set(home.T["it"])
        for loc in home.LOCALES:
            self.assertEqual(set(home.T[loc]), keys, loc)
            self.assertEqual(len(home.T[loc]["goals"]), len(home.SKILLS))
            self.assertEqual(len(home.T[loc]["parts"]), 3)

    def test_exercise_matches_the_approved_answer(self):
        _, entry = home.approved_copy()
        for loc in home.LOCALES:
            t = home.T[loc]
            sentence = " ".join([t["before"], *t["parts"]])
            self.assertEqual(re.sub(r"\W+", " ", sentence).strip(), re.sub(r"\W+", " ", entry[loc]["response"]).strip())
            invented = t["parts"][2].split()[-1]
            self.assertNotIn(f" {invented} ", f" {entry[loc]['source']} ".replace(".", " ").replace("a las", ""))

    def test_courses_exist_in_every_language(self):
        for loc in home.LOCALES:
            ids = {row["id"] for row in home.inventory(loc)}
            self.assertLessEqual({*home.LESSONS, *home.SKILLS, "teaching", "build-safely"}, ids)

    def test_text_contrast_is_at_least_aa(self):
        token = dict(re.findall(r"--([\w-]+):(#[0-9a-f]{3,6})", CSS))
        pairs = [("ink", "paper"), ("soft", "paper"), ("soft", "soft-blue"), ("soft", "soft-teal"), ("soft", "soft-orange"),
                 ("paper", "blue"), ("paper", "teal"), ("paper", "coral"), ("ink", "invented"), ("blue-deep", "soft-blue")]
        for a, b in pairs:
            hi, lo = sorted((luminance(token[a]), luminance(token[b])), reverse=True)
            self.assertGreaterEqual((hi + 0.05) / (lo + 0.05), 4.5, f"{a} on {b}")

    def test_motion_and_focus_preferences(self):
        self.assertIn(":focus-visible", CSS)
        self.assertIn("prefers-reduced-motion:reduce", CSS)
        self.assertNotIn("gradient(", CSS)


if __name__ == "__main__":
    unittest.main()
