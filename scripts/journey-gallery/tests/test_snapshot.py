"""python3 -m unittest discover -s scripts/journey-gallery/tests"""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SNAP = json.loads((ROOT / "scripts/journey-gallery/snapshot.json").read_text())
src = (ROOT / "snippets/journey-gallery/data.jsx").read_text()
DATA = json.loads(src[src.index("{"): src.rindex("}") + 1])
psrc = (ROOT / "snippets/journey-gallery/personas-data.jsx").read_text()
PERSONAS = json.loads(psrc[psrc.index("{"): psrc.rindex("}") + 1])
DEMO = {"hannah price", "daniel moore", "priya shah"}


class Snapshot(unittest.TestCase):
    def test_stamp(self):
        self.assertEqual(list(DATA["stamp"]), ["screenshot_date"])
        self.assertRegex(DATA["stamp"]["screenshot_date"], r"^\d{4}-\d{2}-\d{2}$")

    def test_no_shares_environments_or_commands_are_published(self):
        """This repo is public: estimated traffic, environment names and private commands never go in it."""
        for j in DATA["journeys"]:
            self.assertNotIn("share", j, j["id"])
            for v in j["variations"]:
                self.assertNotIn("weight", v, v["id"])
        self.assertEqual(list(PERSONAS), ["personas"])
        for p in PERSONAS["personas"]:
            self.assertNotIn("trait.", p["outcome"], p["id"])
        files = [ROOT / "sandbox.mdx", ROOT / "scripts/journey-gallery/snapshot.json", ROOT / "scripts/journey-gallery/step-text.yaml"]
        files += [f for d in ("journeys", "snippets/journey-gallery") for f in (ROOT / d).rglob("*") if f.is_file()]
        for f in files:
            self.assertNotRegex(f.read_text(), r"(?i)staging-\w+|draft, needs review|gradlew|lifetime_seconds|Path \d+ \(\d+%\)", f.name)

    def test_withheld_journeys_are_nowhere(self):
        redirected = {r["source"] for r in json.loads((ROOT / "docs.json").read_text())["redirects"]}
        for jid in ("direct-identity-mismatch",):
            self.assertFalse((ROOT / f"journeys/guides/{jid}.mdx").exists())
            self.assertFalse((ROOT / f"images/journeys/{jid}").exists())
            self.assertNotIn(jid, json.dumps(DATA) + json.dumps(PERSONAS) + json.dumps(SNAP))
            self.assertIn(f"/journeys/guides/{jid}", redirected)

    def test_no_abandoned_journey_anywhere(self):
        self.assertTrue(SNAP["gaps"]["abandoned_excluded"])
        for j in DATA["journeys"]:
            self.assertNotEqual(j["outcome"], "abandoned")
        for jid in SNAP["gaps"]["abandoned_excluded"]:
            self.assertFalse((ROOT / f"journeys/guides/{jid}.mdx").exists())
            self.assertFalse(any(j["id"] == jid for p in PERSONAS["personas"] for j in p["journeys"]))
            self.assertFalse((ROOT / f"images/journeys/{jid}").exists())

    def test_every_journey_has_a_guide_and_screenshots_that_exist(self):
        for j in DATA["journeys"]:
            self.assertTrue((ROOT / f"journeys/guides/{j['id']}.mdx").exists(), j["id"])
            shots = [s["image"] for v in j["variations"] for s in v["screens"] if s["image"]]
            self.assertTrue(shots, f"{j['id']} has no screenshot")
            for img in shots:
                self.assertTrue((ROOT / img.lstrip("/")).exists(), img)

    def test_every_screen_has_a_picture(self):
        # Every built screen inside Teal's app has a screenshot: no "Screenshot missing" placeholder ships.
        self.assertEqual(SNAP["gaps"]["missing_screenshots"], [])
        for j in DATA["journeys"]:
            for v in j["variations"]:
                if not v["built"]:
                    continue
                for s in v["screens"]:
                    if not s["external"]:
                        self.assertTrue(s["image"], f"{v['id']}:{s['node']}")
        for jid in SNAP["guides"]:
            self.assertNotIn("Screenshot missing", (ROOT / f"journeys/guides/{jid}.mdx").read_text(), jid)

    def test_console_screens_in_every_journey(self):
        for j in DATA["journeys"]:
            before = [c["node"] for c in j["console_before"]]
            self.assertEqual(before[0], "console:setup", j["id"])
            self.assertEqual(before[-2:], ["console:create", "console:link"], j["id"])
            self.assertEqual([c["node"] for c in j["console_after"]], ["console:result"], j["id"])
            for c in j["console_before"] + j["console_after"]:
                self.assertTrue(c["image"].startswith("/images/journeys/_console/"), c["image"])
                self.assertTrue((ROOT / c["image"].lstrip("/")).exists(), c["image"])
            guide = (ROOT / f"journeys/guides/{j['id']}.mdx").read_text()
            self.assertIn("/images/journeys/_console/", guide, j["id"])

    def test_no_internal_text_on_any_page(self):
        # Decisions, exclusions and issue references are internal notes: never on a docs page.
        import importlib.util
        spec = importlib.util.spec_from_file_location("refresh", ROOT / "scripts/journey-gallery/refresh.py")
        refresh = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(refresh)
        self.assertEqual(refresh.internal_text(), [])
        for raw, want in {"Since webapp#489 the summary lists credits.": "The summary lists credits.",
                          "the client takes them back (webapp#489).": "the client takes them back.",
                          "No reference here.": "No reference here."}.items():
            self.assertEqual(refresh.public_text(raw), want)

    def test_off_app_sign_ins_pictured_are_marked_test_pages(self):
        pictured = [(j["id"], s["node"]) for j in DATA["journeys"] for v in j["variations"] for s in v["screens"]
                    if s["external"] and s["image"]]
        self.assertTrue(pictured, "no mock sign-in page pictured")
        for j in DATA["journeys"]:
            for v in j["variations"]:
                for s in v["screens"]:
                    if s["external"] and s["image"]:
                        self.assertTrue(s.get("mock_page"), (v["id"], s["node"]))
        guides = "".join((ROOT / f"journeys/guides/{jid}.mdx").read_text() for jid in {j for j, _ in pictured})
        self.assertIn("A Teal sandbox test page standing in for this sign-in", guides)

    def test_simulated_screens_say_so_in_plain_words(self):
        sim = [(j["id"], v["id"]) for j in DATA["journeys"] for v in j["variations"] for s in v["screens"] if s.get("simulated")]
        self.assertTrue(sim, "no simulated screen (the uc-connect gaps-check paths)")
        for jid, _ in sim:
            self.assertIn("simulated in the browser", (ROOT / f"journeys/guides/{jid}.mdx").read_text())

    def test_hmrc_and_mtd_journeys_have_guides(self):
        for jid in ["employed-hmrc-only", "hmrc-failure", "hmrc-window-blocked", "self-employed-hmrc",
                    "uc-fail-hmrc", "payroll-signin-unavailable"]:
            self.assertTrue((ROOT / f"journeys/guides/{jid}.mdx").exists(), jid)
        self.assertIn("Making Tax Digital", (ROOT / "journeys/guides/self-employed-hmrc.mdx").read_text())

    def test_no_direct_connection_provider_in_a_persona_id(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("refresh", ROOT / "scripts/journey-gallery/refresh.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        self.assertEqual(module.public_persona_id("sage-bei-only-employment"), "direct-bei-only-employment")
        self.assertEqual(module.public_persona_id("scraper-locked.adpihcm"), "scraper-locked.adpihcm")
        for p in PERSONAS["personas"]:
            self.assertNotRegex(p["id"], r"(?i)^(iris|sage|bright)-")

    def test_no_demo_personas(self):
        text = (json.dumps(DATA) + json.dumps(PERSONAS)).lower()
        for name in DEMO:
            self.assertNotIn(name, text)

    def test_guides_in_nav(self):
        nav = json.dumps(json.loads((ROOT / "docs.json").read_text()))
        for j in DATA["journeys"]:
            self.assertIn(f"journeys/guides/{j['id']}", nav)

    def test_no_secrets_in_snapshot(self):
        text = json.dumps(DATA) + json.dumps(PERSONAS)
        self.assertNotRegex(text, r"eyJ[A-Za-z0-9_-]{10,}\.")  # JWT
        self.assertNotRegex(text, r"(?i)x-qa-token|api[_-]?key\"\s*:\s*\"[A-Za-z0-9]{16,}")


if __name__ == "__main__":
    unittest.main()
