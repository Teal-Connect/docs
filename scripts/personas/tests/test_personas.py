"""python3 -m unittest discover -s scripts/personas/tests"""
import importlib.util
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location("refresh", ROOT / "scripts/personas/refresh.py")
refresh = importlib.util.module_from_spec(spec)
spec.loader.exec_module(refresh)

TEXT = (ROOT / "snippets/personas/data.jsx").read_text()
PERSONAS = json.loads(TEXT[TEXT.index("{"): TEXT.rindex("}") + 1])["personas"]
DOCS = json.loads((ROOT / "docs.json").read_text())


class Personas(unittest.TestCase):
    def test_only_what_a_reader_enters_is_published(self):
        """This repo is public: notes, environment names and commands never go in it."""
        for p in PERSONAS:
            self.assertEqual(sorted(p), ["id", "inputs", "source"], p["id"])
            self.assertLessEqual({k for k, _ in p["inputs"]}, set(refresh.INPUTS), p["id"])
        self.assertNotRegex(TEXT, r"(?i)staging-\w+|gradlew|scraper|\btrait\.|eyJ[A-Za-z0-9_-]{10,}\.")

    def test_every_persona_has_a_plain_label(self):
        """The page skips a persona without a label, so a new one must be labelled or left out on purpose."""
        labels = set(re.findall(r'^    "([a-z0-9-]+)": "',
                                (ROOT / "snippets/personas/index.jsx").read_text().split("const WHAT = {")[1].split("};")[0], re.M))
        left_out = set(re.findall(r'"([a-z0-9-]+)"', (ROOT / "journeys/personas.mdx").read_text().split("exclude={[")[1].split("]}")[0]))
        self.assertEqual(sorted({p["id"].split(".")[0] for p in PERSONAS} - labels - left_out), [])

    def test_refresh_drops_everything_else(self):
        entries = [
            {"id": "scraper-weekly.cgi", "source": "Payroll sign-in", "description": "note", "outcome": "read",
             "inputs": [["Sign-in username", "scraper-weekly"], ["Generator", "a command"]]},
            {"id": "demo-two-jobs", "source": "Direct Connection", "inputs": [["Name", "hannah price"]]},
            {"id": "control", "source": "Test controls", "inputs": []},
        ]
        self.assertEqual(refresh.persona_index(entries)["personas"],
                         [{"id": "payroll-weekly.cgi", "source": "Payroll sign-in",
                           "inputs": [["Sign-in username", "payroll-weekly"]]}])


class OldJourneyAddresses(unittest.TestCase):
    def test_redirects_lead_to_a_page_that_exists(self):
        redirects = {r["source"]: r["destination"] for r in DOCS["redirects"]}
        self.assertIn("/journeys/gallery", redirects)
        self.assertEqual(sum(s.startswith("/journeys/guides/") for s in redirects), 25)
        for source, destination in redirects.items():
            self.assertFalse((ROOT / f"{source.lstrip('/')}.mdx").exists(), source)
            self.assertTrue((ROOT / f"{destination.lstrip('/')}.mdx").is_file(), destination)


if __name__ == "__main__":
    unittest.main()
