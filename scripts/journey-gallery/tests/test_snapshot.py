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
        s = DATA["stamp"]
        self.assertRegex(s["product_commit"], r"^[0-9a-f]{40}$")
        self.assertRegex(s["screenshot_date"], r"^\d{4}-\d{2}-\d{2}$")
        self.assertEqual(s["persona_env"], "staging-lucho")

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
        self.assertTrue(DATA["stamp"].get("console_run"))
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

    def test_create_user_examples_use_the_split_hmrc_settings(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("refresh", ROOT / "scripts/journey-gallery/refresh.py")
        refresh = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(refresh)
        body = json.loads(refresh.api_body(None, {"fact.sourcesEnabled.hmrc": True}))
        self.assertEqual((body.get("hmrc_paye_enabled"), body.get("hmrc_self_employed_enabled")), (True, True))
        self.assertNotIn("hmrc_enabled", body)
        stale = [p.name for p in (ROOT / "journeys/guides").glob("*.mdx") if '"hmrc_enabled"' in p.read_text()]
        self.assertEqual(stale, [], "guides still send the deprecated hmrc_enabled")

    def test_create_user_example_follows_a_paye_only_variation(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("refresh", ROOT / "scripts/journey-gallery/refresh.py")
        refresh = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(refresh)
        req = {"fact.sourcesEnabled.hmrc": True, "trait.config.hmrcPaye": True, "trait.config.hmrcSelfEmployed": False}
        body = json.loads(refresh.api_body(None, req))
        self.assertEqual((body["hmrc_paye_enabled"], body["hmrc_self_employed_enabled"]), (True, False))

    def test_create_user_example_falls_back_to_aggregate_hmrc_for_an_unset_trait(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("refresh", ROOT / "scripts/journey-gallery/refresh.py")
        refresh = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(refresh)
        req = {"fact.sourcesEnabled.hmrc": True, "trait.config.hmrcSelfEmployed": True}
        body = json.loads(refresh.api_body(None, req))
        self.assertEqual((body["hmrc_paye_enabled"], body["hmrc_self_employed_enabled"]), (True, True))

    def test_create_user_example_omits_hmrc_when_the_variation_does_not_set_it(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("refresh", ROOT / "scripts/journey-gallery/refresh.py")
        refresh = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(refresh)
        body = json.loads(refresh.api_body(None, {"fact.sourcesEnabled.docScan": True}))
        self.assertNotIn("hmrc_paye_enabled", body)
        self.assertNotIn("hmrc_self_employed_enabled", body)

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
