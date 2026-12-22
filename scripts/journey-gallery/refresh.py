#!/usr/bin/env python3
"""Refresh the journey gallery snapshot in this docs repo.

Copies, from a product checkout at a ref (default origin/main), the applicant journey graph, the persona map of one
environment and the persona catalogue entries, plus compressed screenshots of one screenshot run, into:

  snippets/journey-gallery/data.jsx          gallery data (journeys, variations, screenshots, personas, stamp)
  snippets/journey-gallery/personas-data.jsx persona index data (persona_docs.entries from the product tools)
  snippets/journey-gallery/filter.jsx        copy of scripts/journey-gallery/filter.cjs (the filter)
  journeys/guides/<journey>.mdx               one generated guide per journey
  images/journeys/<journey>/*.webp            compressed screenshots
  images/journeys/_console/*.webp             the lender's Console screens (one console walk run), shared by all journeys
  scripts/journey-gallery/snapshot.json      provenance and gaps (missing screenshots, journeys with no persona)

Abandoned journeys (outcome: abandoned) are never copied.

The pages show the short titles in step-text.yaml, not the graph's. Only the capture date is written to the published
data: the environment, runs and commit stay in snapshot.json.

After a wording or layout change, rebuild the pages from the saved data, with no product checkout or screenshots:
  python3 scripts/journey-gallery/refresh.py --rerender

Usage:
  python3 scripts/journey-gallery/refresh.py --product ~/teal/ws1/product-38 \
      --screenshots <webapp run>/walks [--screenshots <later run>/walks ...] \
      --console-screenshots <console run>/walks [--ref origin/main] [--env staging-lucho]

--persona-map and --catalogue take an environment's persona snapshot from local files when the product has none
committed for it (they are recorded in snapshot.json, which is not published).

Screenshots: a later --screenshots folder wins over an earlier one for the same walk. The walker captures the screens
the app leaves by itself (the upload result, the HMRC hand-over) as transient screens. A screen with no picture in its own walks takes the same screen from another walk of
the run (marked `fallback`). The refresh fails if any built, non-external screen still has none (--allow-missing).

Needs Python 3.10+, PyYAML, Pillow (WebP) and node (to evaluate filter.cjs).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import date
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
DOCS = HERE.parent.parent
SNIPPETS = DOCS / "snippets" / "journey-gallery"
GUIDES = DOCS / "journeys" / "guides"
IMAGES = DOCS / "images" / "journeys"
SNAPSHOT = HERE / "snapshot.json"

DEMO_PERSONAS = {"hannah price", "daniel moore", "priya shah"}  # excluded from the resolver on purpose; never shown

OUTCOMES = {
    "verified": "Income verified",
    "not_verified": "Not verified: you review the application",
    "income_from_bank_statements": "Income from bank statements",
    "other": "Other outcome",
}

# Console labels (web-console ConfigSections.tsx) for each requirement the filter knows.
LABELS = {
    "fact.sourcesEnabled.userConnection": "User Connections",
    "fact.sourcesEnabled.docScan": "Payslips (Doc Scan)",
    "fact.sourcesEnabled.hmrc": "HMRC",
    "fact.sourcesEnabled.bankStatement": "Bank statements",
    "trait.config.niNumberCollection": "Ask for the National Insurance number if there's no match",
    "trait.config.p45Scan": "P45",
    "trait.config.p60Scan": "P60",
    "trait.config.universalCreditScan": "Universal Credit statement",
    "fact.affordability.mode": "Affordability",
    "trait.config.callback": "Return address",
}

# Per-user source switches in the Console's user form (UserForm.tsx) and their POST /users fields.
USER_FIELDS = [
    ("fact.sourcesEnabled.userConnection", "User Connections", "payroll_connections_enabled"),
    ("fact.sourcesEnabled.docScan", "Doc Scan", "payslip_upload_enabled"),
    ("fact.sourcesEnabled.bankStatement", "Bank statements", "bank_statement_enabled"),
    ("fact.sourcesEnabled.hmrc", "Gov Connect", "hmrc_enabled"),
]

PHONE_WIDTH = 220  # applicant screens on a guide; a click opens them larger
CONSOLE_WIDTH = 640  # a full Console screen
DIALOG_WIDTH = 320  # a Console screen cropped to its dialog
MAX_IMAGE_WIDTH = 2000  # keeps captures taken at double resolution
# Console steps that are a dialog over a blurred page: the part to keep, as fractions (left, top, right, bottom).
DIALOG_CROP = {"create": (0.281, 0.018, 0.719, 0.982)}

INPUT_LABELS = {
    "provider": "Payroll provider", "employer": "Employer", "username": "Username", "password": "Password",
    "code": "One-time code", "employment_choice": "Employment type", "flow": "HMRC route",
    "files": "Test files", "slot": "Upload slot",
}


def sh(*args, cwd=None, text=True) -> str:
    return subprocess.check_output(list(args), cwd=cwd, text=text)


# Internal references the graph's engineer text carries: issue and pull request numbers. Dropped from public text.
ISSUE_REF = re.compile(r"\b[A-Za-z][\w.-]*#\d+\b")


def public_text(text: str) -> str:
    """Graph text for the docs: no issue references (a parenthesis that only cites them goes, "Since webapp#489, the
    summary" becomes "The summary")."""
    t = " ".join(str(text).split())
    t = re.sub(r"\s*\((?:[^()]*?)\b[A-Za-z][\w.-]*#\d+\b[^()]*\)", "", t)
    t = re.sub(r"\b[Ss]ince [A-Za-z][\w.-]*#\d+,?\s+(\w)", lambda m: m.group(1).upper(), t)
    t = ISSUE_REF.sub("", t)
    return re.sub(r"\s+([.,;:])", r"\1", re.sub(r"\s{2,}", " ", t)).strip()


# What must never reach a docs page: internal notes, decisions and references (checked over every generated file).
INTERNAL = re.compile(r"\b[A-Za-z][\w.-]*#\d+\b|\b(user|owner|product) decision\b|\bexcluded_on\b|\bpersona removed\b|"
                      r"\bresolver\b|\bgap item\b|\bblocked_by\b|\bTD\d\b|"
                      # Teal's own environments: a public page names none (the sandbox is "the sandbox").
                      r"\bstaging-[a-z0-9]+\b|\bsandbox-(?:\d+|staging|production)\b|\bproduction-\d+\b|"
                      # The Direct Connection providers: the docs say "Direct Connections", never which ones.
                      r"\b(?:iris|sage|bright)\b|"
                      # Draft notices belong in the pull request, not on the page.
                      r"\bneeds review\b", re.I)


def short_title(jid: str, text: dict) -> str:
    """The journey's title on the docs: written in step-text.yaml, six words or fewer and no colon (docs standard)."""
    title = str(text.get("journeys", {}).get(jid) or "").strip()
    if not title:
        raise SystemExit(f"no short title for journey {jid}: add it to `journeys` in step-text.yaml")
    if len(title.split()) > 6 or ":" in title:
        raise SystemExit(f"title for journey {jid} must be six words or fewer with no colon: {title!r}")
    return title


def crop_dialog(im, step: str | None):
    if step not in DIALOG_CROP:
        return im
    left, top, right, bottom = DIALOG_CROP[step]
    return im.crop((round(im.width * left), round(im.height * top), round(im.width * right), round(im.height * bottom)))


def esc(text) -> str:
    """Plain text for MDX: braces and angle brackets would be read as JSX."""
    text = " ".join(str(text).split())
    return text.replace("{", "&#123;").replace("}", "&#125;").replace("<", "&lt;").replace(">", "&gt;")


def jsx_export(name: str, data) -> str:
    body = json.dumps(data, indent=1, ensure_ascii=False)
    return f"// Generated by scripts/journey-gallery/refresh.py. Do not edit: run the refresh.\nexport const {name} = {body};\n"


# ---------------------------------------------------------------------------
# Inputs
# ---------------------------------------------------------------------------
def product_checkout(product: Path, ref: str, tmp: Path) -> tuple[Path, str]:
    commit = sh("git", "-C", str(product), "rev-parse", ref).strip()
    dest = tmp / "product"
    sh("git", "-C", str(product), "worktree", "add", "--detach", str(dest), commit)
    return dest, commit


def remove_checkout(product: Path, dest: Path) -> None:
    subprocess.run(["git", "-C", str(product), "worktree", "remove", "--force", str(dest)], check=False)


def persona_entries(root: Path, catalogue: Path) -> list[dict]:
    """The Test personas page's data (persona_docs.entries) from a catalogue snapshot, by the product's own generator."""
    code = r"""
import json, sys
sys.path.insert(0, sys.argv[1] + "/ui/journeys/tools")
import journeys as j
import persona_docs as pd
from pathlib import Path
root = Path(sys.argv[1]) / "ui" / "journeys"
doc = pd.read_catalogue(Path(sys.argv[2]))
graphs = {}
for s in pd.SURFACES:
    g, report = j.build(root, s)
    graphs[s] = g
items = pd.entries(graphs, doc, j.all_variations)
print(json.dumps({"entries": items, "environment": doc.get("environment"), "fetched_at": doc.get("fetched_at")},
                 default=str))
"""
    out = sh(sys.executable, "-c", code, str(root), str(catalogue), cwd=str(root))
    return json.loads(out)


def run_id_for(shots: Path, given: str | None) -> str:
    if given:
        return given
    for parent in [shots, *shots.parents][:5]:
        index = parent / "index.html"
        if index.is_file():
            m = re.search(r"Journey gallery: (\S+?)</", index.read_text(errors="ignore")) or \
                re.search(r"Run (\d{8}T\d{6}Z[\w-]*)", index.read_text(errors="ignore"))
            if m:
                return m.group(1)
    # A product qa/walks run folder (<run id>/walks) names the run itself.
    if shots.name == "walks" and re.match(r"\d{4}-?\d{2}-?\d{2}T\d{4,6}Z", shots.parent.name):
        return shots.parent.name
    raise SystemExit("could not find the screenshot run id: pass --run-id")


def run_date(run_id: str) -> str:
    # The newest run's date (a refresh may merge runs: "<older> + <newer>").
    dates = [f"{m.group(1)}-{m.group(2)}-{m.group(3)}" for m in re.finditer(r"(\d{4})-?(\d{2})-?(\d{2})T", run_id)]
    return max(dates) if dates else run_id


SHOT = re.compile(r"(\d+)-([A-Za-z]+)-(\w+)\.png$")


def walk_dir(shots: list[Path], name: str) -> Path | None:
    """The walk folder from the last run that has screenshots of it (a later --screenshots run wins; a walk that was
    blocked or not run in the later run leaves an empty folder, which does not)."""
    for root in reversed(shots):
        d = root / name
        if d.is_dir() and any(SHOT.match(f.name) for f in d.iterdir()):
            return d
    return None


def walk_shots(shots: list[Path], jid: str, walk: str) -> dict[str, Path]:
    """{node: screenshot} for one walk; the last capture of a node wins (filled over empty).
    A transient capture (--capture-transient) counts only where the walk has no other picture of that node."""
    d = walk_dir(shots, f"{jid}--{walk}--375")
    out: dict[str, Path] = {}
    if not d:
        return out
    files = sorted(d.iterdir())
    for f in sorted(files, key=lambda f: (bool((m := SHOT.match(f.name)) and m.group(3) != "transient"), f.name)):
        m = SHOT.match(f.name)
        if m:
            out[m.group(2)] = f
    return out


# A failure the walker simulates in its browser (qa/walks lib/simulate.js, walk.json `simulated`), in plain words. The
# record's own `why` is an internal note and is never copied.
SIMULATED_WHAT = {"gaps-check": "the check for missing pay periods after the payroll sign-in"}


def simulated_note(dependency: str | None) -> str:
    what = SIMULATED_WHAT.get(dependency or "", "this check")
    return (f"On the test environment this step is simulated in the browser: {what} is made to fail, so you can see "
            "what the applicant sees when it fails. Teal and your setup are unchanged.")


def walk_simulations(shots: list[Path], jid: str, walk: str) -> list[dict]:
    d = walk_dir(shots, f"{jid}--{walk}--375")
    try:
        return json.loads((d / "walk.json").read_text()).get("simulated") or [] if d else []
    except (OSError, ValueError):
        return []


def any_shot(shots: list[Path], node: str, prefer: str, avoid: set[str] = frozenset()) -> Path | None:
    """The same screen from another walk of the runs, for a fallback picture: journey `prefer` first, journeys in
    `avoid` (abandoned ones, whose screens show a cancel or failure) last."""
    names = {}
    for root in shots:
        for d in root.iterdir():
            if d.is_dir() and d.name.endswith("--375"):
                names[d.name] = d
    for name in sorted(names, key=lambda n: (not n.startswith(prefer + "--"), n.split("--")[0] in avoid, n)):
        hits = [f for f in sorted(names[name].iterdir()) if (m := SHOT.match(f.name)) and m.group(2) == node]
        settled = [f for f in hits if not f.name.endswith("-transient.png")]
        if settled or hits:
            return (settled or hits)[-1]
    return None


# ---------------------------------------------------------------------------
# Console (the lender's side): screens from one console walk run (product qa/walks `--surface console`, 1280 px)
# ---------------------------------------------------------------------------
# step -> (title, what the lender does, [(console walk, screenshot file, condition)]). The first entry whose condition
# holds for the journey's main variation is used. Conditions: None (always) or a requirement key that must be true.
CREATE_BY_SOURCE = [
    ("fact.sourcesEnabled.userConnection", "applicant-create--user-connection-only"),
    ("fact.sourcesEnabled.docScan", "applicant-create--doc-scan-only"),
    ("fact.sourcesEnabled.hmrc", "applicant-create--gov-connect-only"),
    ("fact.sourcesEnabled.bankStatement", "applicant-create--bank-statements-only"),
]
CONSOLE_STEPS = {
    "setup": ("Console: choose the sources", "Settings, then Configuration: the income sources the applicant is offered.",
              [("configuration--products-with-refusal", "06-settingsConfig-empty.png", None)]),
    "documents": ("Console: supporting documents", "Configuration: the P45, P60 and Universal Credit statement switches.",
                  [("configuration--products-with-refusal", "07-settingsConfig-filled.png", None)]),
    "create": ("Console: create the user", "Users, then Create new user: the applicant's details and their sources.",
               [(walk, "08-userCreate-filled.png", key) for key, walk in CREATE_BY_SOURCE]
               + [("applicant-create--user-connection-only", "08-userCreate-filled.png", None)]),
    # No picture of the "copy link" dialog: it shows the address of the environment it was captured on.
    "result": ("Console: see the result", "The user's page: who they are, their employer and the income they shared.",
               [("applicant-review--download-payslip-report", "08-userDetail-empty.png", None)]),
}
DOC_KEYS = ("trait.config.p45Scan", "trait.config.p60Scan", "trait.config.universalCreditScan")


def console_screens(console: Path | None, req: dict, image) -> tuple[list[dict], list[dict]]:
    """([setup..., create], [result]) Console tiles for one journey, from its main variation's requires."""
    if not console:
        return [], []

    def tile(step: str) -> dict | None:
        title, what, options = CONSOLE_STEPS[step]
        for walk, fname, cond in options:
            if cond is not None and not req.get(cond):
                continue
            src = console / f"{walk}--1280" / fname
            if src.is_file():
                return {"node": f"console:{step}", "console": True, "title": title, "what": what,
                        "image": image("_console", walk, src, step)}
        raise SystemExit(f"console run has no screenshot for step {step} ({options[0][0]}): pass another --console-screenshots")

    before = [tile("setup")] + ([tile("documents")] if any(req.get(k) for k in DOC_KEYS) else []) + [tile("create")]
    return before, [tile("result")]


# ---------------------------------------------------------------------------
# Build
# ---------------------------------------------------------------------------
# Screens that exist only when a source is switched on (webapp AttemptFlow: sign-in and its options belong to
# User Connections, the payslip upload to canUploadPayslips, ...). A journey that starts part-way through, such as
# uc-fail-payslips at the sign-in, carries no requirement for the source that got the applicant there, so the
# filter adds the one each visited screen implies.
SCREEN_SOURCES = {
    "employerPayroll": "fact.sourcesEnabled.userConnection",
    "signin": "fact.sourcesEnabled.userConnection",
    "mfa": "fact.sourcesEnabled.userConnection",
    "options": "fact.sourcesEnabled.userConnection",
    "reset": "fact.sourcesEnabled.userConnection",
    "providerSite": "fact.sourcesEnabled.userConnection",
    "upload": "fact.sourcesEnabled.docScan",
    "bankStatementsUpload": "fact.sourcesEnabled.bankStatement",
    "hmrcDetails": "fact.sourcesEnabled.hmrc",
    "hmrcNonMtd": "fact.sourcesEnabled.hmrc",
    "hmrcEntry": "fact.sourcesEnabled.hmrc",
    "hmrcSite": "fact.sourcesEnabled.hmrc",
}


# payroll-api presets (default.dsl): the server opens `connect` after the Direct Connection check
# (single-source-left / multi-source-left) and `payrollGapsOptions` (gap-open) only while a fallback source (User
# Connections, HMRC, Doc Scan) is enabled; with none it ends the journey (exhausted) or goes to the summary.
NEEDS_UNTRIED = ("connect", "payrollGapsOptions")
UNTRIED_SOURCES = ("fact.sourcesEnabled.userConnection", "fact.sourcesEnabled.hmrc", "fact.sourcesEnabled.docScan")
CONNECT_NEEDS_UNTRIED = ">= 1"


def untried_allows_one(expr: str) -> bool:
    """True when every count an `untried` expression allows is at least 1."""
    op, n = str(expr).split()
    n = int(n)
    return {"==": n >= 1, ">=": n >= 1, ">": n >= 0, "<": False, "<=": False}[op]


def config_requires(req: dict, nodes: list[str] = ()) -> dict:
    out = {k: v for k, v in req.items() if k.startswith(("fact.sourcesEnabled.", "trait.config.", "fact.affordability."))}
    for node in nodes:
        flag = SCREEN_SOURCES.get(node)
        if not flag:
            continue
        if out.get(flag) is False:
            raise SystemExit(f"screen {node} needs {flag}, but the variation requires it off")
        out[flag] = True
    hit = next((n for n in nodes if n in NEEDS_UNTRIED), None)
    if hit:
        key = "fact.sourcesEnabled.untried"
        if key in out:
            if not untried_allows_one(out[key]):
                raise SystemExit(f"screen {hit} needs a source left to try, but the variation requires untried {out[key]}")
        elif not any(out.get(k) is True for k in UNTRIED_SOURCES):  # nothing on yet that already counts
            out[key] = CONNECT_NEEDS_UNTRIED
    return out


def persona_for(pmap_variation: dict | None) -> dict:
    """The persona card of one variation from the environment's persona map."""
    if not pmap_variation:
        return {"status": "missing"}
    status = pmap_variation.get("status")
    if status != "resolved":
        # The map's own reasons (exclusions, unmet requirements) are internal notes: never copied into the docs.
        return {"status": status}
    personas = {d: p for d, p in (pmap_variation.get("personas") or {}).items() if p}
    identity = None
    for dep in ("direct_connection", "hmrc"):
        wi = (personas.get(dep) or {}).get("walk_inputs") or {}
        if wi.get("first_name"):
            identity = {"persona": personas[dep]["id"], "forename": wi["first_name"], "surname": wi.get("last_name", ""),
                        "date_of_birth": wi.get("date_of_birth", ""), "post_code": wi.get("post_code", ""),
                        "ni_number": wi.get("ni_number", "")}
            break
    others = []
    for dep, p in sorted(personas.items()):
        if dep == "direct_connection":
            continue
        wi = p.get("walk_inputs") or {}
        rows = []
        for key, label in INPUT_LABELS.items():
            if key in wi and wi[key] not in ("", None):
                val = wi[key]
                rows.append([label, ", ".join(val) if isinstance(val, list) else str(val)])
        if wi.get("generator"):
            rows.append(["Test files", "Generated test PDFs; not yet downloadable from these docs"])
        others.append({"dependency": dep, "persona": p["id"], "inputs": rows})
    name = f"{identity['forename']} {identity['surname']}".strip().lower() if identity else ""
    if name in DEMO_PERSONAS:
        raise SystemExit(f"demo persona {name} in the persona map: the gallery must not use it")
    return {"status": "resolved" if (identity or others) else "none_needed", "identity": identity, "others": others}


def build(root: Path, commit: str, env: str, shots: list[Path], run_id: str, console: Path | None = None,
          console_run: str | None = None, persona_map: Path | None = None) -> dict:
    jroot = root / "ui" / "journeys"
    variations = json.loads((jroot / "generated" / "variations.json").read_text())["journeys"]
    nodes = {n["id"]: n for n in yaml.safe_load((jroot / "nodes.yaml").read_text())["nodes"]}
    pmap = json.loads((persona_map or jroot / "observations" / "personas" / f"{env}.json").read_text())
    pvars = {v["id"]: v for v in pmap["variations"]}

    if IMAGES.exists():
        shutil.rmtree(IMAGES)
    IMAGES.mkdir(parents=True)
    copied: dict[Path, str] = {}
    total = {"bytes_in": 0, "bytes_out": 0, "images": 0}

    def image(jid: str, walk: str, src: Path, step: str | None = None) -> str:
        if src not in copied:
            from PIL import Image
            out = IMAGES / jid / f"{walk}--{src.stem}.webp"
            out.parent.mkdir(parents=True, exist_ok=True)
            with Image.open(src) as im:
                im = im.convert("RGB")
                im = crop_dialog(im, step)
                if im.width > MAX_IMAGE_WIDTH:
                    im = im.resize((MAX_IMAGE_WIDTH, round(im.height * MAX_IMAGE_WIDTH / im.width)), Image.LANCZOS)
                im.save(out, "WEBP", quality=80, method=6)
            total["bytes_in"] += src.stat().st_size
            total["bytes_out"] += out.stat().st_size
            total["images"] += 1
            copied[src] = "/" + str(out.relative_to(DOCS))
        return copied[src]

    journeys, missing, no_persona, excluded, fallbacks = [], [], [], [], []
    abandoned = {j["id"] for j in variations
                 if yaml.safe_load((jroot / "journeys" / f"{j['id']}.yaml").read_text()).get("outcome") == "abandoned"}
    for j in variations:
        meta = yaml.safe_load((jroot / "journeys" / f"{j['id']}.yaml").read_text())
        if meta.get("outcome") == "abandoned":
            excluded.append(j["id"])
            continue
        walks_all = sorted({w for v in j["variations"] for w in v["walks"]}, key=lambda w: (w != "most-common", w))
        by_walk = {w: walk_shots(shots, j["id"], w) for w in walks_all}
        vs = []
        for n, v in enumerate(j["variations"], 1):
            order = [w for w in walks_all if w in v["walks"]] + [w for w in walks_all if w not in v["walks"]]
            screens = []
            for node in v["nodes"]:
                kind = nodes.get(node, {}).get("kind")
                src_walk = next((w for w in order if node in by_walk[w]), None)
                shot = image(j["id"], src_walk, by_walk[src_walk][node]) if src_walk else None
                fallback = False
                if not shot and kind != "external":
                    other = any_shot(shots, node, j["id"], abandoned)
                    if other:
                        shot = image(j["id"], other.parent.name.rsplit("--", 1)[0], other)
                        fallback = True
                        fallbacks.append(f"{v['id']}:{node} <- {other.parent.name}")
                if not shot and kind != "external" and v["built"]:
                    missing.append(f"{v['id']}:{node}")
                screens.append({"node": node, "external": kind == "external", "image": shot,
                                **({"fallback": True} if fallback else {}),
                                # a sign-in off the app pictured on a test environment: mock-provider's sandbox test page
                                **({"mock_page": True} if kind == "external" and shot else {})})
            # Screens whose way out the walker simulated: the edges that require a simulated condition.
            sims = next((x for w in order for x in [walk_simulations(shots, j["id"], w)] if x), [])
            for sim in sims:
                key = str(sim.get("requirement", "")).split("=", 1)[0]
                needing = {e["id"] for e in meta.get("edges") or [] if key and key in (e.get("requires") or {})}
                for i, e in enumerate(v.get("edges") or []):
                    if e in needing and i < len(screens):
                        screens[i]["simulated"] = simulated_note(sim.get("dependency"))
            persona = persona_for(pvars.get(v["id"]))
            vs.append({"id": v["id"], "n": n, "weight": v["journey_weight"], "built": v["built"],
                       "requires": config_requires(v["requires"], v["nodes"]),
                       "screens": screens, "persona": persona})
        built = [v for v in vs if v["built"]]
        main_v = max(built or vs, key=lambda v: v["weight"])
        c_before, c_after = console_screens(console, main_v["requires"], image)
        if built and all(v["persona"]["status"] not in ("resolved", "none_needed") for v in built):
            no_persona.append(j["id"])
        journeys.append({"id": j["id"], "title": public_text(meta["title"]), "description": public_text(meta["description"]),
                         "outcome": meta["outcome"], "share": j["entry_share"], "variations": vs,
                         "console_before": c_before, "console_after": c_after})
    journeys.sort(key=lambda x: -x["share"])
    titles = {k: public_text(n.get("title", k)) for k, n in nodes.items()}
    return {
        "stamp": {"product_commit": commit, "persona_env": env, "persona_resolved_at": pmap.get("resolved_at"),
                  "screenshot_run": run_id, "screenshot_date": run_date(run_id), "console_run": console_run},
        "journeys": journeys, "node_titles": titles, "outcomes": OUTCOMES, "labels": LABELS,
        "gaps": {"missing_screenshots": missing, "fallback_screenshots": fallbacks, "no_persona": no_persona,
                 "abandoned_excluded": excluded},
        "images": total,
    }


def bundles_per_journey(data: dict) -> dict:
    """{journey id: [bundle ids it shows under]} from filter.cjs itself."""
    code = """
const f = require(process.argv[1]);
const data = JSON.parse(require('fs').readFileSync(0, 'utf8'));
const out = {};
for (const b of f.BUNDLES) {
  const cfg = f.applyBundle(f.defaultConfig(), b.id);
  for (const j of f.visibleJourneys(data.journeys, cfg)) (out[j.id] = out[j.id] || []).push(b.title);
}
console.log(JSON.stringify(out));
"""
    res = subprocess.run(["node", "-e", code, str(HERE / "filter.cjs")], input=json.dumps(data), text=True,
                         capture_output=True, check=True)
    return json.loads(res.stdout)


# ---------------------------------------------------------------------------
# Guide pages
# ---------------------------------------------------------------------------
def untried_line(expr) -> str:
    """`fact.sourcesEnabled.untried` in words: how many of User Connections, Payslips and HMRC are on."""
    op, n = str(expr).split()
    n = int(n)
    srcs = "User Connections, Payslips (Doc Scan), HMRC"
    words = {("==", 0): f"None of {srcs}: all off", (">=", 1): f"At least one of {srcs}: on",
             (">", 0): f"At least one of {srcs}: on", (">", 1): f"At least two of {srcs}: on",
             (">=", 2): f"At least two of {srcs}: on", ("==", 1): f"Exactly one of {srcs}: on"}
    if (op, n) not in words:
        raise SystemExit(f"no wording for untried {expr}")
    return words[(op, n)]


def setup_lines(req: dict) -> list[str]:
    out = []
    for k, v in sorted(req.items(), key=lambda kv: list(LABELS).index(kv[0]) if kv[0] in LABELS else 99):
        if k == "fact.sourcesEnabled.untried":
            out.append(untried_line(v))
        elif k == "trait.config.bankAsSource":
            out.append("Bank statements beside other sources (set by Teal support, not in the Console)")
        elif k == "trait.config.callback":
            out.append(f"Return address: {'set' if v else 'not set'}")
        elif k == "fact.affordability.mode":
            out.append(f"Affordability: {'Off' if v is False else esc(v)}")
        elif k in LABELS:
            out.append(f"{esc(LABELS[k])}: {'on' if v else 'off'}")
    return out


def persona_inputs(persona: dict) -> dict:
    out = {}
    for o in persona.get("others") or []:
        for label, value in o["inputs"]:
            out.setdefault(label, value)
    return out


def step_do(node: str, nxt: str | None, text: dict, inputs: dict) -> str:
    key = f"{node}>{nxt}"
    do = text.get("transitions", {}).get(key) or text["screens"].get(node, {}).get("do", "")
    extra = []
    if node == "connect" and nxt in ("employerPayroll", "signin") and "Employer" in inputs:
        extra.append(f"Employer: **{esc(inputs['Employer'])}**.")
    if node in ("employerPayroll",) and "Payroll provider" in inputs:
        extra.append(f"Provider: **{esc(inputs['Payroll provider'])}**.")
    if node == "signin":
        for k in ("Username", "Password"):
            if k in inputs:
                extra.append(f"{k}: `{inputs[k]}`.")
    if node == "mfa" and "One-time code" in inputs:
        extra.append(f"Code: `{inputs['One-time code']}`.")
    if node == "hmrcEntry" and "Employment type" in inputs:
        extra.append(f"Choose: **{esc(inputs['Employment type'].replace('_', '-'))}**.")
    if node in ("upload", "bankStatementsUpload", "documentUpload") and "Test files" in inputs:
        extra.append(f"Files: {esc(inputs['Test files'])}.")
    return " ".join([esc(do)] + extra)


def render_steps(v: dict, text: dict, titles: dict) -> list[str]:
    inputs = persona_inputs(v["persona"])
    lines = ["<Steps>"]
    screens = v["screens"]
    for i, s in enumerate(screens):
        node = s["node"]
        nxt = screens[i + 1]["node"] if i + 1 < len(screens) else None
        t = text["screens"].get(node, {"title": titles.get(node, node), "what": "", "do": ""})
        lines.append(f'  <Step title={{{json.dumps(t["title"])}}}>')
        if s["image"]:
            caption = (' caption="A Teal sandbox test page standing in for this sign-in. The real page is HMRC\'s or the payroll provider\'s own."'
                       if s.get("mock_page") else
                       ' caption="The same screen from another walk of this snapshot"' if s.get("fallback") else "")
            lines.append(f'    <Frame{caption}><img src="{s["image"]}" alt={{{json.dumps(t["title"] + ": " + " ".join(t["what"].split()))}}} '
                         f'loading="lazy" style={{{{ width: "{PHONE_WIDTH}px" }}}} /></Frame>')
        elif s["external"]:
            lines.append("    <Info>This happens outside Teal's screens, so there's no screenshot.</Info>")
        else:
            lines.append("    <Warning>Screenshot missing from this snapshot.</Warning>")
        lines.append(f"    {esc(t['what'])}")
        lines.append("")
        if s.get("simulated"):
            lines += [f"    <Info>{esc(s['simulated'])}</Info>", ""]
        lines.append(f"    **Do:** {step_do(node, nxt, text, inputs)}")
        if nxt:
            nt = text["screens"].get(nxt, {}).get("title", titles.get(nxt, nxt))
            lines.append("")
            lines.append(f"    **Next:** {esc(nt)}.")
        lines.append("  </Step>")
    lines.append("</Steps>")
    return lines


def long_date(iso: str) -> str:
    d = date.fromisoformat(iso)
    return f"{d.day} {d:%B %Y}"


def persona_card(v: dict) -> list[str]:
    p = v["persona"]
    if p["status"] == "excluded":
        return ["<Warning>No test persona yet: this path can't be produced on the test environment.</Warning>"]
    if p["status"] not in ("resolved", "none_needed"):
        return ["<Warning>No test persona yet for this path, so there are no replay values.</Warning>"]
    if p["status"] == "none_needed":
        return ["<Info>This path needs no particular test persona.</Info>"]
    return [f"<PersonaCard persona={{{json.dumps(p, ensure_ascii=False)}}} />"]


def api_body(identity: dict | None, req: dict) -> str:
    body = {"forename": identity["forename"] if identity else "<forename>",
            "surname": identity["surname"] if identity else "<surname>",
            "date_of_birth": f"{identity['date_of_birth']}T00:00:00.000Z" if identity else "<date of birth>",
            "post_codes": [identity["post_code"]] if identity else ["<postcode>"],
            "payroll_period_months": 12}
    if identity and identity.get("ni_number"):
        body["ni_number"] = identity["ni_number"]
    for k, _, field in USER_FIELDS:
        if k in req:
            body[field] = bool(req[k])
    return json.dumps(body, indent=2)


def console_frame(tile: dict | None, indent: str = "   ") -> list[str]:
    if not tile:
        return []
    width = DIALOG_WIDTH if tile["node"].split(":", 1)[1] in DIALOG_CROP else CONSOLE_WIDTH
    caption = tile["title"].split(": ", 1)[-1]
    return [f'{indent}<Frame caption={{{json.dumps(caption[:1].upper() + caption[1:])}}}><img src="{tile["image"]}" '
            f'alt={{{json.dumps(tile["title"] + ": " + tile["what"])}}} loading="lazy" '
            f'style={{{{ width: "{width}px" }}}} /></Frame>', ""]


def render_guide(j: dict, text: dict, titles: dict, bundles: list[str], stamp: dict) -> str:
    built = [v for v in j["variations"] if v["built"]]
    # No built variation (every one blocked/not built on this run's environment): the heaviest variation
    # regardless, as `build()` already falls back for `main_v` above.
    main = max(built or j["variations"], key=lambda v: v["weight"])
    identity = (main["persona"].get("identity") or None)
    title = j["title"].replace('"', "'")
    L = ["---", f'title: "{esc(title)}"', f'description: "{esc(OUTCOMES.get(j["outcome"], ""))}. Replay it in sandbox with a test persona."',
         "---", "",
         "import { PersonaCard } from '/snippets/journey-gallery/components.jsx';", "",
         "{/* Generated by scripts/journey-gallery/refresh.py. Do not edit: change step-text.yaml and run the refresh. */}", "",
         esc(j["description"]), "",
         f"**Outcome:** {esc(OUTCOMES.get(j['outcome'], j['outcome']))}. "
         f"**Shown for:** {', '.join(bundles) if bundles else 'Custom setups only'}.", "",
         "## Setup needed", ""]
    lines = setup_lines(main["requires"])
    L += [f"- {x}" for x in lines] if lines else ["- Any setup: this journey doesn't depend on a switch."]
    L += ["", "Set these in the Console under **Settings**, then **Configuration**. Direct Connections is always on.", "",
          "## Test persona", ""] + persona_card(main) + [""]
    tiles = {t["node"].split(":", 1)[1]: t for t in j.get("console_before", []) + j.get("console_after", [])}
    L += ["## Start the journey", "", "<Tabs>", '  <Tab title="Console">', ""]
    if "setup" in tiles:
        L += ["0. In the Console, open **Settings**, then **Configuration**, and turn on the sources above. "
              "Click **Publish changes**.", ""] + console_frame(tiles["setup"]) + console_frame(tiles.get("documents"))
    L += ["1. In the Console, open **Users** and click **Create new user**.",
          "2. Enter the persona's **Forename**, **Surname**, **Date of birth**, **Postcodes** and, if it has one, "
          "**NI number**. Leave the user's source switches matching the setup above. Click **Create user**.", ""]
    L += console_frame(tiles.get("create"))
    L += ["3. The Console shows the link for the new user. Click **Copy link** (later, open the user and click "
          "**Share links**).", ""]
    L += ["4. Open the link in a private browser window. You're now the applicant.", "", "  </Tab>",
          '  <Tab title="API">', "",
          "Create the user with the persona's details, then create a link for it. Replace `<your-sandbox-api-key>` "
          "with your own sandbox key.", "",
          "```bash Create the user", "curl --request POST \\", "  --url https://api.sandbox.goteal.co/users \\",
          "  --header 'Content-Type: application/json' \\", "  --header 'X-API-KEY: <your-sandbox-api-key>' \\",
          f"  --data '{api_body(identity, main['requires'])}'", "```", "",
          "```bash Create a link for the user", "curl --request POST \\", "  --url https://api.sandbox.goteal.co/user-tokens \\",
          "  --header 'Content-Type: application/json' \\", "  --header 'X-API-KEY: <your-sandbox-api-key>' \\",
          "  --data '{\"user_id\": \"<user_id from the first response>\"}'", "```", "",
          "Open the `webapp_link` from the response in a private browser window. The applicant gives consent on the "
          "first screen, which records the authorisation (`POST /authorisations`).", "", "  </Tab>", "</Tabs>", "",
          "## Steps", ""]
    if len(built) == 1:
        L += render_steps(main, text, titles)
    else:
        L += ["The paths split below. Each tab is one path, most common first.", "", "<Tabs>"]
        for v in sorted(built, key=lambda v: -v["weight"]):
            L += [f'<Tab title="Path {v["n"]} ({round(v["weight"] * 100)}%)">', ""]
            diff = [x for x in setup_lines(v["requires"]) if x not in lines]
            if diff:
                L += ["Also needs: " + "; ".join(diff) + ".", ""]
            if v is not main:
                L += persona_card(v) + [""]
            L += render_steps(v, text, titles) + ["", "</Tab>"]
        L += ["</Tabs>"]
    L += ["", "## Check the result", "",
          f"Expected outcome: **{esc(OUTCOMES.get(j['outcome'], j['outcome']))}**.", "",
          "- **Console:** open **Users**, find the persona and open the user to see what was shared.", ""]
    if "result" in tiles:
        L += ["  <Frame caption=\"An example user page (Console). Yours shows this persona and this journey's outcome.\">"
              f'<img src="{tiles["result"]["image"]}" alt={{{json.dumps(tiles["result"]["title"] + ": " + tiles["result"]["what"])}}} '
              f'loading="lazy" style={{{{ width: "{CONSOLE_WIDTH}px" }}}} /></Frame>', ""]
    L += ["- **API:**", "", "```bash", "curl --request GET \\",
          "  --url https://api.sandbox.goteal.co/payroll/<user_id> \\",
          "  --header 'X-API-KEY: <your-sandbox-api-key>'", "```", "",
          f"Screens captured on {long_date(j.get('screenshot_date') or stamp['screenshot_date'])}.", ""]
    return "\n".join(L)


# ---------------------------------------------------------------------------
# Persona index
# ---------------------------------------------------------------------------
PUBLIC_SOURCES = {"Direct Connection", "Payroll sign-in", "OAuth", "Employer search", "HMRC", "Documents",
                  "Bank statements", "Failures", "Test controls"}


# Direct Connection providers a persona id may name; its public id says "direct" instead.
DIRECT_PROVIDER_ID = re.compile(r"^(iris|sage|bright)-", re.I)


def public_persona_id(pid: str) -> str:
    return DIRECT_PROVIDER_ID.sub("direct-", pid)


def persona_index(raw: dict, data: dict) -> dict:
    shown = {j["id"]: j["title"] for j in data["journeys"]}
    out = []
    for e in raw["entries"]:
        if e["source"] not in PUBLIC_SOURCES:
            continue
        # Which Direct Connection holds a persona is not public: the docs name no Direct Connection provider.
        inputs = [[k, v] for k, v in e["inputs"] if k not in ("Generator", "Direct providers")]
        name = next((v for k, v in inputs if k == "Name"), "")
        if name.strip().lower() in DEMO_PERSONAS:
            continue
        webapp = sorted({p["journey"] for p in e["journeys"].get("webapp", [])})
        out.append({"id": public_persona_id(e["id"]), "source": e["source"], "outcome": e["outcome"], "inputs": inputs,
                    "description": public_text(e["description"]) if e.get("description") else None,
                    "journeys": [{"id": jid, "title": shown[jid]} for jid in webapp if jid in shown],
                    "api_journeys": len({p["journey"] for p in e["journeys"].get("api", [])})})
    return {"fetched_at": raw["fetched_at"], "personas": out}


# ---------------------------------------------------------------------------
def write_filter_snippet() -> None:
    src = (HERE / "filter.cjs").read_text()
    body = src.split("// BEGIN FILTER\n")[1].split("// END FILTER")[0]
    SNIPPETS.mkdir(parents=True, exist_ok=True)
    (SNIPPETS / "filter.jsx").write_text(filter_snippet(body))


def filter_snippet(body: str) -> str:
    indented = "".join("  " + line if line.strip() else line for line in body.splitlines(True))
    return ("// Generated by scripts/journey-gallery/refresh.py from scripts/journey-gallery/filter.cjs. Do not edit.\n"
            "export const journeyFilter = (() => {\n" + indented +
            "  return { BUNDLES, BUNDLE_FLAGS, applyBundle, matchBundle, defaultConfig, satisfies, matchingVariations, visibleJourneys };\n"
            "})();\n")


def internal_text() -> list[str]:
    """Every generated docs file (guides, gallery and persona data, the pages) checked for INTERNAL text."""
    files = sorted(GUIDES.glob("*.mdx")) + [SNIPPETS / "data.jsx", SNIPPETS / "personas-data.jsx",
                                            DOCS / "journeys" / "gallery.mdx", DOCS / "journeys" / "personas.mdx"]
    out = []
    for f in files:
        if not f.is_file():
            continue
        for n, line in enumerate(f.read_text().splitlines(), 1):
            for m in INTERNAL.finditer(line):
                out.append(f"{f.relative_to(DOCS)}:{n}: {m.group(0)!r} in {line.strip()[:120]!r}")
    return out


def read_export(path: Path) -> dict:
    src = path.read_text()
    return json.loads(src[src.index("{"): src.rindex("}") + 1])


def write_docs(gallery: dict, personas: dict, bundles: dict, text: dict) -> None:
    """Everything written from the data: the two data files, the filter and one guide per journey."""
    # Data saved by an older version of this script, for example after a merge, is cleaned here too.
    gallery["stamp"] = {"screenshot_date": gallery["stamp"]["screenshot_date"]}
    personas.pop("environment", None)
    for j in gallery["journeys"]:
        j["title"] = short_title(j["id"], text)
        j["console_before"] = [c for c in j["console_before"] if c["node"].split(":", 1)[1] in CONSOLE_STEPS]
    shown = {j["id"]: j["title"] for j in gallery["journeys"]}
    for p in personas["personas"]:
        for j in p["journeys"]:
            j["title"] = shown[j["id"]]
    SNIPPETS.mkdir(parents=True, exist_ok=True)
    (SNIPPETS / "data.jsx").write_text(jsx_export("GALLERY_DATA", gallery))
    (SNIPPETS / "personas-data.jsx").write_text(jsx_export("PERSONA_DATA", personas))
    write_filter_snippet()
    if GUIDES.exists():
        shutil.rmtree(GUIDES)
    GUIDES.mkdir(parents=True)
    for j in gallery["journeys"]:
        (GUIDES / f"{j['id']}.mdx").write_text(render_guide(j, text, gallery["titles"], bundles.get(j["id"], []),
                                                            gallery["stamp"]))
    leaks = internal_text()
    if leaks:
        raise SystemExit("internal text on generated docs pages (fix the source text or public_text):\n  " + "\n  ".join(leaks))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rerender", action="store_true",
                    help="rebuild the pages from the saved data and step-text.yaml; needs no other option")
    ap.add_argument("--product", type=Path)
    ap.add_argument("--ref", default="origin/main")
    ap.add_argument("--env", default="staging-lucho", help="persona map environment (observations/personas/<env>.json)")
    ap.add_argument("--screenshots", type=Path, action="append",
                    help="a webapp run's walks folder; repeat it, a later run wins for the same walk")
    ap.add_argument("--console-screenshots", type=Path, help="a console run's walks folder (--surface console)")
    ap.add_argument("--run-id", help="the screenshot run id(s) to stamp (default: from the run folders)")
    ap.add_argument("--stamp-commit",
                    help="the product commit to name on the pages instead of --ref's, when --ref is a local combination "
                         "that is not on GitHub (a full 40-character SHA)")
    ap.add_argument("--persona-map", type=Path,
                    help="persona resolver output to use instead of the product's observations/personas/<env>.json "
                         "(journeys.py personas --env <env> --clients ... --out FILE)")
    ap.add_argument("--catalogue", type=Path,
                    help="persona catalogue snapshot to use instead of the product's observations/catalogue/<env>.json "
                         "(journeys.py personas --env <env> --save-catalogue FILE)")
    ap.add_argument("--allow-missing", action="store_true", help="write the snapshot even with screens that have no picture")
    args = ap.parse_args(argv)
    text = yaml.safe_load((HERE / "step-text.yaml").read_text())
    if args.rerender:
        gallery = read_export(SNIPPETS / "data.jsx")
        write_docs(gallery, read_export(SNIPPETS / "personas-data.jsx"),
                   json.loads(SNAPSHOT.read_text())["bundles"], text)
        print(f"rebuilt {len(gallery['journeys'])} guides from the saved data")
        return 0
    if not args.product or not args.screenshots:
        ap.error("--product and --screenshots are required (or use --rerender)")
    shots = [p.expanduser() for p in args.screenshots]
    run_id = args.run_id or " + ".join(run_id_for(p, None) for p in shots)
    console = args.console_screenshots.expanduser() if args.console_screenshots else None
    console_run = run_id_for(console, None) if console else None
    product = args.product.expanduser()
    with tempfile.TemporaryDirectory() as tmp:
        root, commit = product_checkout(product, args.ref, Path(tmp))
        if args.stamp_commit:
            commit = args.stamp_commit
        try:
            jroot = root / "ui" / "journeys"
            pmap = args.persona_map.expanduser().resolve() if args.persona_map else None
            catalogue = (args.catalogue.expanduser().resolve() if args.catalogue
                         else jroot / "observations" / "catalogue" / f"{args.env}.json")
            data = build(root, commit, args.env, shots, run_id, console, console_run, pmap)
            raw = persona_entries(root, catalogue)
        finally:
            remove_checkout(product, root)
    if data["gaps"]["missing_screenshots"] and not args.allow_missing:
        raise SystemExit("screens with no picture (re-walk with --capture-transient, or --allow-missing):\n  "
                         + "\n  ".join(data["gaps"]["missing_screenshots"]))
    bundles = bundles_per_journey(data)
    data["stamp"]["step_text"] = text.get("status", "draft")
    data["stamp"]["persona_snapshot"] = "local files" if (args.persona_map or args.catalogue) else "product"
    gallery = {"stamp": {"screenshot_date": data["stamp"]["screenshot_date"]},
               **{k: data[k] for k in ("journeys", "outcomes", "labels")}}
    gallery["titles"] = {k: text["screens"].get(k, {}).get("title", v) for k, v in data["node_titles"].items()}
    write_docs(gallery, persona_index(raw, data), bundles, text)
    SNAPSHOT.write_text(json.dumps({"stamp": data["stamp"], "gaps": data["gaps"], "images": data["images"],
                                    "bundles": bundles, "guides": [j["id"] for j in data["journeys"]]},
                                   indent=1) + "\n")
    img = data["images"]
    print(f"product {commit[:7]}, personas {args.env}, run {run_id}: {len(data['journeys'])} journeys, "
          f"{img['images']} images {img['bytes_in'] / 1e6:.1f} MB -> {img['bytes_out'] / 1e6:.1f} MB; "
          f"{len(data['gaps']['missing_screenshots'])} screens without a screenshot, "
          f"{len(data['gaps']['fallback_screenshots'])} from another walk; "
          f"abandoned excluded: {data['gaps']['abandoned_excluded']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
