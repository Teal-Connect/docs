// Journey gallery components (Mintlify snippets). Data and filter come in as props, because a snippet
// cannot import another snippet.


export const PersonaCard = ({ persona }) => {
  const C = { border: "rgba(127,127,127,0.25)", muted: "rgba(127,127,127,0.9)", chip: "rgba(13,148,136,0.12)", accent: "#0D9488" };
  const [copied, setCopied] = useState("");
  const copyValue = (value, key) => (
    <span style={{ display: "inline-flex", alignItems: "center", gap: "6px", flexWrap: "wrap" }}>
      <code>{value}</code>
      <button
        type="button"
        aria-label={`Copy ${value}`}
        onClick={() => {
          try { navigator.clipboard.writeText(value); setCopied(key); setTimeout(() => setCopied(""), 1200); } catch (e) { setCopied(""); }
        }}
        style={{ fontSize: "12px", padding: "2px 8px", minHeight: "28px", borderRadius: "6px", border: `1px solid ${C.border}`, background: "transparent", cursor: "pointer", color: "inherit" }}
      >
        {copied === key ? "Copied" : "Copy"}
      </button>
    </span>
  );
  if (!persona) return null;
  const id = persona.identity;
  const rows = [];
  if (id) {
    rows.push(["Forename", id.forename], ["Surname", id.surname], ["Date of birth", id.date_of_birth],
      ["Postcode", id.post_code]);
    if (id.ni_number) rows.push(["NI number", id.ni_number]);
  }
  (persona.others || []).forEach((o) => o.inputs.forEach(([k, v]) => rows.push([k, v])));
  const ids = [id && id.persona].concat((persona.others || []).map((o) => o.persona)).filter(Boolean);
  return (
    <div style={{ border: `1px solid ${C.border}`, borderRadius: "12px", padding: "12px 16px", margin: "12px 0" }}>
      <div style={{ fontSize: "13px", color: C.muted, marginBottom: "8px" }}>
        Test persona: {ids.map((x) => <code key={x} style={{ marginRight: "6px" }}>{x}</code>)}
      </div>
      {!id && <div style={{ fontSize: "14px", marginBottom: "8px" }}>No applicant identity needed for this path.</div>}
      <div style={{ display: "grid", gridTemplateColumns: "minmax(110px, max-content) 1fr", gap: "6px 12px", fontSize: "14px" }}>
        {rows.map(([k, v], i) => [
          <div key={`k${i}`} style={{ color: C.muted }}>{k}</div>,
          <div key={`v${i}`} style={{ minWidth: 0, overflowWrap: "anywhere" }}>
            {k === "Test files" || k === "Upload slot" ? v : copyValue(v, `p${i}`)}
          </div>,
        ])}
      </div>
    </div>
  );
};

export const JourneyGallery = ({ data, filter, titles }) => {
  const C = { border: "rgba(127,127,127,0.25)", muted: "rgba(127,127,127,0.9)", chip: "rgba(13,148,136,0.12)", accent: "#0D9488" };
  const JG_SWITCHES = [
    ["fact.sourcesEnabled.userConnection", "User Connections"],
    ["fact.sourcesEnabled.docScan", "Payslips (Doc Scan)"],
    ["fact.sourcesEnabled.hmrc", "HMRC"],
    ["trait.config.niNumberCollection", "Ask for the National Insurance number if there's no match"],
    ["trait.config.p45Scan", "P45"],
    ["trait.config.p60Scan", "P60"],
    ["trait.config.universalCreditScan", "Universal Credit statement"],
    ["fact.sourcesEnabled.bankStatement", "Bank statements"],
    ["trait.config.callback", "Return address set"],
  ];

  const renderSwitch = ({ key, label, checked, onChange, locked, disabled, help }) => (
    <label
      key={key}
      title={help}
      style={{
        display: "inline-flex", alignItems: "center", gap: "8px", padding: "6px 10px", minHeight: "40px", maxWidth: "100%", boxSizing: "border-box",
        border: `1px solid ${C.border}`, borderRadius: "999px", fontSize: "14px",
        cursor: locked || disabled ? "default" : "pointer", opacity: disabled ? 0.5 : 1,
        background: checked ? C.chip : "transparent",
      }}
    >
      <input
        type="checkbox"
        checked={checked}
        disabled={locked || disabled}
        onChange={(e) => onChange && onChange(e.target.checked)}
        style={{ width: "16px", height: "16px", accentColor: C.accent }}
      />
      <span style={{ minWidth: 0, overflowWrap: "anywhere" }}>{label}{locked ? " (always on)" : ""}</span>
    </label>
  );

  // The lender's Console screens (1280 px captures) around the applicant's phone screens: wider tiles with a badge.
  const renderConsole = (c) => (
    <figure key={c.node} style={{ flex: "0 0 auto", width: "240px", margin: 0, scrollSnapAlign: "start" }}>
      <div style={{ position: "relative" }}>
        <img
          src={c.image}
          alt={`${c.title}: ${c.what}`}
          loading="lazy"
          style={{ width: "240px", height: "150px", objectFit: "cover", objectPosition: "top left",
            borderRadius: "10px", border: `1px solid ${C.border}`, display: "block", margin: 0 }}
        />
        <span style={{ position: "absolute", top: "6px", left: "6px", fontSize: "11px", fontWeight: 600, padding: "2px 8px",
          borderRadius: "999px", background: C.accent, color: "#fff" }}>Console</span>
      </div>
      <figcaption style={{ fontSize: "12px", marginTop: "4px", lineHeight: 1.3 }}>
        {(() => { const t = c.title.replace(/^Console: /, ""); return t.charAt(0).toUpperCase() + t.slice(1); })()}
      </figcaption>
    </figure>
  );

  const renderRow = ({ journey, variation, count, titles, onOpen }) => {
    const persona = variation.persona || {};
    const who = persona.identity
      ? `${persona.identity.forename} ${persona.identity.surname}`
      : (persona.others || []).map((o) => o.persona).join(", ") || "No test persona yet";
    const href = `/journeys/guides/${journey.id}`;
    return (
      <section key={journey.id} style={{ minWidth: 0, maxWidth: "100%", borderTop: `1px solid ${C.border}`, padding: "16px 0" }}>
        <a href={href} style={{ textDecoration: "none", color: "inherit", display: "block" }}>
          <div style={{ fontWeight: 600, fontSize: "16px" }}>{journey.title}</div>
          <div style={{ fontSize: "13px", color: C.muted, marginTop: "2px" }}>
            {count} {count === 1 ? "variation" : "variations"} · Persona: {who} · Open the guide →
          </div>
        </a>
        <div
          role="region"
          aria-label={`${journey.title}: screens`}
          tabIndex={0}
          onClick={() => onOpen(href)}
          style={{
            position: "relative", display: "flex", gap: "12px", overflowX: "auto", maxWidth: "100%", padding: "12px 2px 6px", cursor: "pointer",
            scrollSnapType: "x proximity", WebkitOverflowScrolling: "touch",
          }}
        >
          {(journey.console_before || []).map((c) => renderConsole(c))}
          {variation.screens.map((s, i) => (
            <figure key={i} style={{ flex: "0 0 auto", width: "150px", margin: 0, scrollSnapAlign: "start", position: "relative" }}>
              {(s.mock_page || s.simulated) && (
                <span title={s.mock_page ? "A Teal sandbox test page standing in for this sign-in" : "Simulated in the browser on the test environment"}
                  style={{ position: "absolute", top: "6px", left: "6px", zIndex: 1, fontSize: "11px", fontWeight: 600, padding: "2px 8px",
                    borderRadius: "999px", background: s.mock_page ? "#6B7280" : "#B45309", color: "#fff" }}>
                  {s.mock_page ? "Test page" : "Simulated"}
                </span>
              )}
              {s.image ? (
                <img
                  src={s.image}
                  alt={titles[s.node] || s.node}
                  loading="lazy"
                  style={{ width: "150px", height: "325px", objectFit: "cover", objectPosition: "top",
                    borderRadius: "10px", border: `1px solid ${C.border}`, display: "block", margin: 0 }}
                />
              ) : (
                <div style={{ width: "150px", height: "325px", borderRadius: "10px", border: `1px dashed ${C.border}`,
                  display: "flex", alignItems: "center", justifyContent: "center", textAlign: "center", padding: "8px",
                  fontSize: "12px", color: C.muted }}>
                  {s.external ? "Outside Teal (no screenshot)" : "Screenshot missing"}
                </div>
              )}
              <figcaption style={{ fontSize: "12px", marginTop: "4px", lineHeight: 1.3 }}>
                {i + 1}. {titles[s.node] || s.node}
              </figcaption>
            </figure>
          ))}
          {(journey.console_after || []).map((c) => renderConsole(c))}
        </div>
      </section>
    );
  };

  const [cfg, setCfg] = useState(filter.defaultConfig());
  const bundle = filter.matchBundle(cfg);
  const set = (k, v) => {
    const next = Object.assign({}, cfg, { [k]: v });
    if (k === "fact.sourcesEnabled.bankStatement" && !v && next["fact.affordability.mode"] === "bank") {
      next["fact.affordability.mode"] = "off";
    }
    setCfg(next);
  };
  const rows = data.journeys
    .map((j) => ({ j, vs: filter.matchingVariations(j, cfg) }))
    .filter((r) => r.vs.length > 0);
  const open = (href) => { window.location.href = href; };
  const bankOn = !!cfg["fact.sourcesEnabled.bankStatement"];
  return (
    <div style={{ position: "relative", width: "100%", maxWidth: "100%", minWidth: 0, overflow: "hidden" }}>
      <div style={{ border: `1px solid ${C.border}`, borderRadius: "12px", padding: "12px", margin: "8px 0 16px" }}>
        <div role="radiogroup" aria-label="Recommended settings" style={{ display: "flex", flexWrap: "wrap", gap: "8px", marginBottom: "12px" }}>
          {filter.BUNDLES.map((b) => (
            <button
              key={b.id}
              type="button"
              role="radio"
              aria-checked={bundle === b.id}
              onClick={() => setCfg(filter.applyBundle(cfg, b.id))}
              style={{
                padding: "8px 14px", minHeight: "40px", borderRadius: "8px", fontSize: "14px", fontWeight: 600, cursor: "pointer",
                border: `1px solid ${bundle === b.id ? C.accent : C.border}`,
                background: bundle === b.id ? C.chip : "transparent", color: "inherit",
              }}
            >
              {b.title}
            </button>
          ))}
          <span
            role="radio"
            aria-checked={bundle === "custom"}
            aria-disabled="true"
            style={{
              padding: "8px 14px", minHeight: "40px", borderRadius: "8px", fontSize: "14px", fontWeight: 600,
              border: `1px dashed ${bundle === "custom" ? C.accent : C.border}`,
              background: bundle === "custom" ? C.chip : "transparent", display: "inline-flex", alignItems: "center",
            }}
          >
            Custom
          </span>
        </div>
        <div style={{ display: "flex", flexWrap: "wrap", gap: "8px" }}>
          {renderSwitch({ key: "direct", label: "Direct Connections", checked: true, locked: true })}
          {JG_SWITCHES.map(([k, label]) => renderSwitch({ key: k, label, checked: !!cfg[k], onChange: (v) => set(k, v) }))}
          <label style={{ display: "inline-flex", alignItems: "center", flexWrap: "wrap", gap: "8px", fontSize: "14px", minHeight: "40px", padding: "0 6px", maxWidth: "100%" }}>
            Affordability
            <select
              value={cfg["fact.affordability.mode"] || "off"}
              onChange={(e) => set("fact.affordability.mode", e.target.value)}
              style={{ minHeight: "36px", borderRadius: "6px", border: `1px solid ${C.border}`, background: "transparent", color: "inherit", padding: "0 6px", maxWidth: "100%" }}
            >
              <option value="off">Off (no affordability check)</option>
              <option value="bank" disabled={!bankOn}>Bank statements{bankOn ? "" : " (turn on Bank statements)"}</option>
            </select>
          </label>
        </div>
      </div>
      <div style={{ fontSize: "14px", color: C.muted, marginBottom: "4px" }}>
        {rows.length} {rows.length === 1 ? "journey" : "journeys"} for this setup.
      </div>
      {rows.length === 0 && <div style={{ padding: "16px 0" }}>No journey matches this setup.</div>}
      {rows.map(({ j, vs }) => (
        renderRow({ journey: j, variation: vs[0], count: vs.length, titles, onOpen: open })
      ))}
    </div>
  );
};

// Turns the catalogue into a list a reader can use: grouped by product, one row per persona (the same
// username at several payroll providers is one row), plain-language outcomes, and only what they need to enter.
export const PersonaIndex = ({ data, exclude = [] }) => {
  const C = { border: "rgba(127,127,127,0.25)", muted: "rgba(127,127,127,0.9)" };
  const PRODUCTS = ["Direct Connections", "User Connections", "Gov Connect"];
  const PROVIDERS = {
    cgi: "CGI iPayView", adpihcm: "ADP - IHCM", adpmyadp: "ADP - MyAdp",
    adpglobalview: "ADP - GlobalView", hero: "Employment Hero", deel: "Deel", newpayroll: "Newpayroll",
  };
  const WHAT = {
    "direct-director": "Monthly pay, and a company director",
    "direct-fortnightly-covered": "Fortnightly pay, no gaps",
    "direct-found-no-income": "Job found, but no pay",
    "direct-fourweekly-covered": "Four-weekly pay, no gaps",
    "direct-gap-middle": "A month missing in the middle",
    "direct-gap-recent": "The two latest months missing",
    "direct-job-change": "Changed jobs",
    "direct-leaver": "Left their job recently",
    "direct-low-income": "Low pay",
    "direct-monthly-covered": "Monthly pay, no gaps",
    "direct-ni-only-match": "Found by NI number, with a different postcode on record",
    "direct-non-gbp": "Paid in another currency",
    "direct-short-tenure": "Started their job recently",
    "direct-stale": "Job found, but no recent pay",
    "direct-timeout": "The payroll system takes too long",
    "direct-token-failure": "The payroll system can't be reached",
    "direct-two-employers": "Two jobs at once",
    "direct-upstream-error": "The payroll system is down",
    "direct-weekly-covered": "Weekly pay, no gaps",
    "direct-zero-net": "Take-home pay of zero",
    "sage-bei-only-employment": "Two jobs, one with no payslips",
    "employer-not-listed": "Employer isn't listed",
    "hmrc-employed-failed": "Employed: HMRC authorisation fails",
    "hmrc-employed-no-record": "Employed: HMRC has no record",
    "hmrc-employed-pensioner": "Employed: a job, a workplace pension and State Pension",
    "hmrc-employed-two-employments": "Employed: two jobs",
    "hmrc-mixed-employed-self-employed": "Employed and self-employed",
    "hmrc-not-closing-gaps": "Employed: older tax years only",
    "hmrc-self-employed-denied": "Self-employed: cancels at HMRC",
    "hmrc-self-employed-no-record": "Self-employed: HMRC has no record",
    "hmrc-self-employed-state-benefits": "Self-employed: State Pension and other benefits",
    "hmrc-upstream-error": "HMRC is unavailable",
    "oauth-consent": "Signs in on the provider's own page",
    "oauth-provider-error": "Sign-in fails on the provider's own page",
    "scraper-fortnightly": "Fortnightly pay, no gaps",
    "scraper-fourweekly": "Four-weekly pay, no gaps",
    "scraper-full-window": "Monthly pay, no gaps",
    "scraper-full-window-nomfa": "Monthly pay, with no code to enter",
    "scraper-gap-middle": "A month missing in the middle",
    "scraper-gap-recent": "The two latest months missing",
    "scraper-gap-recent-nomfa": "The two latest months missing, with no code to enter",
    "scraper-locked": "Account locked",
    "scraper-low-income": "Low pay",
    "scraper-outage": "The payroll provider is down",
    "scraper-partial-retrieval": "Only some pay could be collected",
    "scraper-password-change-required": "Password change due, but still connects",
    "scraper-rate-limited": "Too many attempts",
    "scraper-slow": "Slow payroll provider",
    "scraper-stale": "Last payslip is too old",
    "scraper-unknown-error": "Unexpected error",
    "scraper-weekly": "Weekly pay, no gaps",
    "scraper-wrong-code": "Wrong code",
    "scraper-wrong-password": "Wrong password",
    "scraper-wrong-then-right-code": "Wrong code first, then the right one",
    "scraper-wrong-then-right-password": "Wrong password first, then the right one",
    "scraper-zero-net": "Take-home pay of zero",
  };
  const SHOWN = ["Employer", "Name", "Date of birth", "NI number", "Postcode", "Payroll provider", "Sign-in username", "MFA code", "HMRC flow"];
  const productOf = (id) =>
    /^(direct|sage)-/.test(id) ? "Direct Connections" : /^hmrc-/.test(id) ? "Gov Connect" : "User Connections";
  const [q, setQ] = useState("");
  const [copied, setCopied] = useState("");
  const rows = {};
  data.personas.forEach((p) => {
    const key = p.id.split(".")[0];
    // Retired provider: its sign-ins no longer work.
    if (p.inputs.some(([k, v]) => k === "Payroll provider" && v.toLowerCase() === "brightpaycloud")) return;
    if (!WHAT[key] || exclude.indexOf(key) >= 0) return;
    const row = rows[key] || (rows[key] = { key, product: productOf(key), what: WHAT[key], name: "", inputs: {} });
    p.inputs.forEach(([k, v]) => {
      if (SHOWN.indexOf(k) < 0) return;
      let value = k === "Payroll provider" ? PROVIDERS[v.toLowerCase()] || v : v;
      if (k === "Name") {
        if (row.product === "Gov Connect") return;
        value = v.replace(/(^|[ -])([a-z])/g, (m, a, b) => a + b.toUpperCase());
        row.name = value;
      }
      const seen = row.inputs[k] || (row.inputs[k] = []);
      if (seen.indexOf(value) < 0) seen.push(value);
    });
  });
  const needle = q.trim().toLowerCase();
  const all = Object.keys(rows).map((k) => rows[k]);
  const shown = all.filter((r) => !needle ||
    [r.key, r.product, r.what].concat(Object.keys(r.inputs).map((k) => r.inputs[k].join(" "))).join(" ").toLowerCase().indexOf(needle) >= 0);
  const copyValue = (value, key) => (
    <span key={key} style={{ display: "inline-flex", alignItems: "center", gap: "6px", marginRight: "10px" }}>
      <code>{value}</code>
      <button type="button" aria-label={`Copy ${value}`}
        onClick={() => {
          if (!navigator.clipboard) return;
          navigator.clipboard.writeText(value).then(() => { setCopied(key); setTimeout(() => setCopied(""), 1200); }, () => setCopied(""));
        }}
        style={{ fontSize: "12px", padding: "2px 8px", minHeight: "28px", borderRadius: "6px", border: `1px solid ${C.border}`, background: "transparent", cursor: "pointer", color: "inherit" }}>
        {copied === key ? "Copied" : "Copy"}
      </button>
    </span>
  );
  return (
    <div>
      <input type="search" placeholder="Search by name, situation or username" aria-label="Search test personas"
        value={q} onChange={(e) => setQ(e.target.value)}
        style={{ width: "100%", minHeight: "40px", borderRadius: "8px", border: `1px solid ${C.border}`, background: "transparent", color: "inherit", padding: "0 12px", fontSize: "14px", margin: "8px 0 12px" }} />
      {shown.length === 0 && <p>No test persona matches that search.</p>}
      {PRODUCTS.map((product) => {
        const list = shown.filter((r) => r.product === product);
        if (!list.length) return null;
        return (
          <details key={`${product}-${needle ? "open" : "closed"}`} open={needle ? true : undefined} style={{ borderTop: `1px solid ${C.border}`, padding: "12px 0" }}>
            <summary style={{ cursor: "pointer", fontSize: "16px", fontWeight: 600 }}>{product} ({list.length})</summary>
            {list.map((r) => (
              <details key={r.key} style={{ borderTop: `1px solid ${C.border}`, padding: "10px 0", margin: "10px 0 0 16px" }}>
                <summary style={{ cursor: "pointer", fontSize: "15px" }}>{r.name ? `${r.name}: ${r.what.charAt(0).toLowerCase()}${r.what.slice(1)}` : r.what}</summary>
                <div style={{ display: "grid", gridTemplateColumns: "minmax(110px, max-content) 1fr", gap: "6px 12px", padding: "8px 0 0 4px", fontSize: "14px" }}>
                  {SHOWN.filter((k) => r.inputs[k]).map((k) => [
                    <div key={`k-${k}`} style={{ color: C.muted }}>{k === "MFA code" ? "Code" : k}</div>,
                    <div key={`v-${k}`} style={{ minWidth: 0, overflowWrap: "anywhere" }}>{r.inputs[k].map((v) => copyValue(v, `${r.key}-${k}-${v}`))}{k === "HMRC flow" ? (r.inputs[k].length > 1 ? "non_mtd for employed, mtd for self-employed" : r.inputs[k][0] === "mtd" ? "Self-employed" : "Employed") : null}</div>,
                  ])}
                </div>
              </details>
            ))}
          </details>
        );
      })}
    </div>
  );
};
