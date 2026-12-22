// Journey filter: which journeys a Console setup produces.
// Source of truth for the gallery. `refresh` copies the body between the
// BEGIN/END markers into snippets/journey-gallery/filter.jsx, and the tests
// check the copy is identical.

// BEGIN FILTER
const BUNDLE_FLAGS = [
  "fact.sourcesEnabled.userConnection",
  "fact.sourcesEnabled.hmrc",
  "fact.sourcesEnabled.docScan",
  "trait.config.p45Scan",
  "trait.config.p60Scan",
  "trait.config.universalCreditScan",
  "fact.sourcesEnabled.bankStatement",
];

// The Console's "Recommended settings" (web-console templates.ts). A bundle
// sets only these seven on/off flags.
const BUNDLES = [
  { id: "essentials", title: "Essentials", on: ["fact.sourcesEnabled.hmrc"] },
  {
    id: "standard",
    title: "Standard",
    on: ["fact.sourcesEnabled.userConnection", "fact.sourcesEnabled.hmrc", "fact.sourcesEnabled.docScan"],
  },
  { id: "full", title: "Full evidence", on: BUNDLE_FLAGS.slice() },
];

// Sources the "untried" count is made of (fact.sourcesEnabled.untried).
const UNTRIED = ["fact.sourcesEnabled.userConnection", "fact.sourcesEnabled.hmrc", "fact.sourcesEnabled.docScan"];

// Requirements that are not a Console choice: always false in the gallery.
const NOT_CONSOLE = ["trait.config.bankAsSource"];

// Requirements that never change which screens show.
const IGNORED = ["trait.config.windowMonths"];

function applyBundle(cfg, bundleId) {
  const b = BUNDLES.find((x) => x.id === bundleId);
  const next = Object.assign({}, cfg);
  if (!b) return next;
  BUNDLE_FLAGS.forEach((f) => {
    next[f] = b.on.indexOf(f) >= 0;
  });
  if (!next["fact.sourcesEnabled.bankStatement"] && next["fact.affordability.mode"] === "bank") {
    next["fact.affordability.mode"] = "off";
  }
  return next;
}

function matchBundle(cfg) {
  const b = BUNDLES.find((x) => BUNDLE_FLAGS.every((f) => !!cfg[f] === (x.on.indexOf(f) >= 0)));
  return b ? b.id : "custom";
}

function defaultConfig() {
  return applyBundle(
    { "trait.config.niNumberCollection": true, "fact.affordability.mode": "off", "trait.config.callback": false },
    "standard"
  );
}

function compare(n, expr) {
  const m = /^(==|>=|<=|>|<)\s*(\d+)$/.exec(String(expr).trim());
  if (!m) return true;
  const x = Number(m[2]);
  return { "==": n === x, ">=": n >= x, "<=": n <= x, ">": n > x, "<": n < x }[m[1]];
}

// A variation matches when every configuration key it requires agrees with
// the setup; a missing key matches anything. Applicant and provider traits
// (trait.direct.*, fact.gaps.*, ...) are not setup and always match.
function satisfies(requires, cfg) {
  return Object.keys(requires || {}).every((k) => {
    const v = requires[k];
    if (IGNORED.indexOf(k) >= 0) return true;
    if (NOT_CONSOLE.indexOf(k) >= 0) return v === false;
    if (k === "fact.sourcesEnabled.untried") return compare(UNTRIED.filter((id) => cfg[id]).length, v);
    if (k === "fact.affordability.mode") return (cfg[k] || "off") === (v === false ? "off" : v);
    if (k.indexOf("fact.sourcesEnabled.") === 0 || k.indexOf("trait.config.") === 0) return !!cfg[k] === v;
    return true;
  });
}

function matchingVariations(journey, cfg) {
  if (journey.outcome === "abandoned") return [];
  // The refresh writes the variations most common first.
  return journey.variations.filter((v) => v.built && satisfies(v.requires, cfg));
}

function visibleJourneys(journeys, cfg) {
  return journeys.filter((j) => matchingVariations(j, cfg).length > 0);
}
// END FILTER

if (typeof module !== "undefined") {
  module.exports = {
    BUNDLES, BUNDLE_FLAGS, applyBundle, matchBundle, defaultConfig, satisfies, matchingVariations, visibleJourneys,
  };
}
