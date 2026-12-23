"""python3 -m unittest discover -s scripts/personas/tests"""
import argparse
import importlib.util
import json
import re
import subprocess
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
        """A label is how a person approves a persona for this public repo. Without one, it isn't published."""
        labels = set(re.findall(r'^    "([a-z0-9-]+)": "',
                                (ROOT / "snippets/personas/index.jsx").read_text().split("const WHAT = {")[1].split("};")[0], re.M))
        self.assertEqual(sorted({p["id"].split(".")[0] for p in PERSONAS} - labels), [])

    def test_refresh_drops_everything_else(self):
        entries = [
            {"id": "scraper-weekly.cgi", "source": "Payroll sign-in", "description": "note", "outcome": "read",
             "inputs": [["Sign-in username", "scraper-weekly"], ["Generator", "a command"]]},
            {"id": "demo-two-jobs", "source": "Direct Connection", "inputs": [["Name", "hannah price"]]},
            {"id": "control", "source": "Test controls", "inputs": []},
            {"id": "scraper-locked.cgi", "source": "Failures", "inputs": [["Payroll provider", "cgi"]]},
            {"id": "scraper-locked.hero", "source": "Failures", "inputs": [["Payroll provider", "hero"]]},
            {"id": "scraper-outage.brightpaycloud", "source": "Failures", "inputs": [["Payroll provider", "BrightPayCloud"]]},
            {"id": "scraper-gap-recent-nomfa", "source": "Payroll sign-in",
             "inputs": [["Employer", "Accuride"], ["Payroll provider", "BrightPayCloud"]]},
            {"id": "direct-new-and-unlabelled", "source": "Direct Connection", "inputs": [["Name", "someone new"]]},
        ]
        self.assertEqual(refresh.persona_index(entries)["personas"],
                         [{"id": "payroll-weekly.cgi", "source": "Payroll sign-in",
                           "inputs": [["Sign-in username", "payroll-weekly"]]},
                          {"id": "payroll-locked.cgi", "source": "Failures", "inputs": [["Payroll provider", "cgi"]]},
                          {"id": "payroll-gap-recent-nomfa", "source": "Payroll sign-in",
                           "inputs": [["Employer", "AO World"], ["Payroll provider", "adpihcm"]]}])


class OldJourneyAddresses(unittest.TestCase):
    def test_refresh_only_accepts_a_full_commit(self):
        self.assertEqual(refresh.full_commit("a" * 40), "a" * 40)
        for value in ["origin/main", "main", "abc1234", "--force"]:
            with self.assertRaises(argparse.ArgumentTypeError):
                refresh.full_commit(value)

    def test_redirects_lead_to_a_page_that_exists(self):
        redirects = {r["source"]: r["destination"] for r in DOCS["redirects"]}
        self.assertIn("/journeys/gallery", redirects)
        self.assertEqual(sum(s.startswith("/journeys/guides/") for s in redirects), 25)
        for source, destination in redirects.items():
            self.assertFalse((ROOT / f"{source.lstrip('/')}.mdx").exists(), source)
            self.assertTrue((ROOT / f"{destination.lstrip('/')}.mdx").is_file(), destination)

    def test_every_page_in_the_menu_exists_and_every_journey_is_in_it(self):
        def pages(node):
            if isinstance(node, str):
                return [node]
            return ([node["root"]] if "root" in node else []) + [p for child in node.get("pages", []) for p in pages(child)]
        menu = [p for t in DOCS["navigation"]["tabs"] for g in t["groups"] for p in pages(g) if not p.startswith(("GET ", "POST ", "PUT ", "PATCH ", "DELETE "))]
        self.assertIn("hosted-webapp", menu)
        self.assertIn("teal-api", menu)
        for page in {p.stem for p in (ROOT / "journeys").glob("*.mdx")}:
            self.assertIn(f"journeys/{page}", menu)
        for page in menu:
            self.assertTrue((ROOT / f"{page}.mdx").is_file(), page)


class TestPayslipLinks(unittest.TestCase):
    """The file names are worked out in the browser, so check them against the months Teal asks for."""
    def links(self, today):
        code = (ROOT / "snippets/payslips/index.jsx").read_text()
        body = code[code.index("const now"):code.index("  return (")].replace("new Date();", f'new Date("{today}T12:00:00Z");', 1)
        script = f"const months = 3; {body} console.log(list.map((d) => d.toISOString().slice(0, 7)).join())"
        return subprocess.run(["node", "-e", script], capture_output=True, text=True, check=True).stdout.strip()

    def test_newest_payslip_is_last_month(self):
        self.assertEqual(self.links("2026-12-22"), "2026-09,2026-10,2026-11")
        self.assertEqual(self.links("2026-12-31"), "2026-09,2026-10,2026-11")
        self.assertEqual(self.links("2027-01-15"), "2026-10,2026-11,2026-12")
        self.assertEqual(self.links("2027-02-28"), "2026-11,2026-12,2027-01")


if __name__ == "__main__":
    unittest.main()
