// node --test scripts/journey-gallery/tests/filter.test.cjs
const test = require("node:test");
const assert = require("node:assert");
const fs = require("node:fs");
const path = require("node:path");
const f = require("../filter.cjs");

const ROOT = path.resolve(__dirname, "../../..");
const src = fs.readFileSync(path.join(ROOT, "snippets/journey-gallery/data.jsx"), "utf8");
const DATA = JSON.parse(src.slice(src.indexOf("{"), src.lastIndexOf("}") + 1));
const ids = (cfg) => f.visibleJourneys(DATA.journeys, cfg).map((j) => j.id).sort();
const bundle = (id) => f.applyBundle(f.defaultConfig(), id);

const EXPECTED = {
  essentials: ["direct-identity-mismatch", "direct-identity-no-income", "direct-match", "direct-match-nin",
    "employed-hmrc-only", "hmrc-window-blocked", "invalid-link", "journey-error-retry", "self-employed-hmrc"],
  standard: ["direct-identity-mismatch", "direct-identity-no-income", "direct-match", "direct-match-nin",
    "invalid-link", "journey-error-retry", "not-listed-payslips", "password-reset", "payroll-signin-unavailable",
    "payslips-only", "rejected-signin-retry", "self-employed-hmrc", "summary-add-source", "uc-connect",
    "uc-fail-hmrc", "uc-fail-payslips", "uc-gaps", "unlisted-employer-payroll"],
};
EXPECTED.full = EXPECTED.standard.concat(["not-working-universal-credit"]).sort();

for (const id of ["essentials", "standard", "full"]) {
  test(`bundle ${id} gives the expected journeys`, () => {
    assert.deepStrictEqual(ids(bundle(id)), EXPECTED[id]);
    assert.strictEqual(f.matchBundle(bundle(id)), id);
  });
}

test("changing a switch after a bundle shows Custom, and switching back matches again", () => {
  const cfg = bundle("standard");
  cfg["fact.sourcesEnabled.userConnection"] = false;
  assert.strictEqual(f.matchBundle(cfg), "custom");
  cfg["fact.sourcesEnabled.userConnection"] = true;
  assert.strictEqual(f.matchBundle(cfg), "standard");
});

test("Custom: HMRC and payslips without User Connections shows the HMRC failure journey", () => {
  const cfg = bundle("essentials");
  cfg["fact.sourcesEnabled.docScan"] = true;
  assert.strictEqual(f.matchBundle(cfg), "custom");
  const got = ids(cfg);
  assert.ok(got.includes("hmrc-failure"));
  assert.ok(got.includes("payslips-only"));
  assert.ok(!got.includes("uc-connect"));
});

test("Custom: only Direct Connections shows no journey that signs in to a payroll provider or uploads payslips", () => {
  const cfg = f.defaultConfig();
  f.BUNDLE_FLAGS.forEach((k) => { cfg[k] = false; });
  cfg["trait.config.niNumberCollection"] = false;
  assert.strictEqual(f.matchBundle(cfg), "custom");
  const screens = new Set(["employerPayroll", "signin", "mfa", "options", "reset", "providerSite", "upload",
    "bankStatementsUpload", "hmrcDetails", "hmrcNonMtd", "hmrcEntry", "hmrcSite"]);
  for (const j of f.visibleJourneys(DATA.journeys, cfg)) {
    for (const v of f.matchingVariations(j, cfg)) {
      const bad = v.screens.map((s) => s.node).filter((n) => screens.has(n));
      assert.deepStrictEqual(bad, [], `${v.id} shows ${bad.join(", ")}`);
    }
  }
  assert.ok(!ids(cfg).includes("uc-fail-payslips"));
});

test("Custom: bank statements only, with a return address", () => {
  const cfg = f.defaultConfig();
  f.BUNDLE_FLAGS.forEach((k) => { cfg[k] = false; });
  cfg["fact.sourcesEnabled.bankStatement"] = true;
  cfg["trait.config.callback"] = true;
  const got = ids(cfg);
  assert.ok(got.includes("bank-statements-only"));
  assert.ok(got.includes("no-income-found"));
  assert.ok(got.includes("no-match-no-method"));
});

test("bundles leave the NI number, affordability and return address alone", () => {
  const cfg = Object.assign(f.defaultConfig(), { "trait.config.niNumberCollection": false, "trait.config.callback": true });
  const next = f.applyBundle(cfg, "essentials");
  assert.strictEqual(next["trait.config.niNumberCollection"], false);
  assert.strictEqual(next["trait.config.callback"], true);
});

test("the NI number switch controls the NI-number journeys", () => {
  const cfg = bundle("standard");
  cfg["trait.config.niNumberCollection"] = false;
  assert.ok(!ids(cfg).includes("direct-match-nin"));
});

test("HMRC journeys, MTD included, all appear under the HMRC switch", () => {
  const hmrc = ["employed-hmrc-only", "hmrc-failure", "hmrc-window-blocked", "payroll-signin-unavailable",
    "self-employed-hmrc", "uc-fail-hmrc"];
  const seen = new Set();
  for (const uc of [true, false]) for (const ds of [true, false]) {
    const cfg = Object.assign(f.defaultConfig(), { "fact.sourcesEnabled.hmrc": true,
      "fact.sourcesEnabled.userConnection": uc, "fact.sourcesEnabled.docScan": ds });
    ids(cfg).forEach((id) => seen.add(id));
    const off = Object.assign({}, cfg, { "fact.sourcesEnabled.hmrc": false });
    assert.ok(!ids(off).some((id) => ["employed-hmrc-only", "self-employed-hmrc", "uc-fail-hmrc", "hmrc-failure"].includes(id)));
  }
  hmrc.forEach((id) => assert.ok(seen.has(id), id));
});

test("abandoned journeys never appear, under any setup", () => {
  assert.ok(DATA.journeys.every((j) => j.outcome !== "abandoned"));
  const fake = { id: "x", outcome: "abandoned", variations: [{ built: true, requires: {}, weight: 1 }] };
  assert.deepStrictEqual(f.matchingVariations(fake, f.defaultConfig()), []);
});

test("every journey shown under any bundle has screenshots on its main path", () => {
  for (const id of ["essentials", "standard", "full"]) {
    for (const j of f.visibleJourneys(DATA.journeys, bundle(id))) {
      const main = f.matchingVariations(j, bundle(id))[0];
      assert.ok(main.screens.some((s) => s.image), `${j.id} has no screenshot`);
      for (const s of main.screens) {
        if (s.image) assert.ok(fs.existsSync(path.join(ROOT, s.image)), s.image);
      }
    }
  }
});

test("the snippet copy of the filter matches filter.cjs", () => {
  const body = fs.readFileSync(path.join(__dirname, "../filter.cjs"), "utf8").split("// BEGIN FILTER\n")[1].split("// END FILTER")[0];
  const snippet = fs.readFileSync(path.join(ROOT, "snippets/journey-gallery/filter.jsx"), "utf8");
  const indented = body.split("\n").map((l) => (l.trim() ? "  " + l : l)).join("\n");
  assert.ok(snippet.includes(indented));
});
