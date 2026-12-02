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

export const PersonaIndex = ({ data }) => {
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
  const [q, setQ] = useState("");
  const [source, setSource] = useState("");
  const [journey, setJourney] = useState("");
  const sources = Array.from(new Set(data.personas.map((p) => p.source)));
  const journeys = {};
  data.personas.forEach((p) => p.journeys.forEach((j) => { journeys[j.id] = j.title; }));
  const needle = q.trim().toLowerCase();
  const rows = data.personas.filter((p) => {
    if (source && p.source !== source) return false;
    if (journey && !p.journeys.some((j) => j.id === journey)) return false;
    if (!needle) return true;
    const hay = [p.id, p.source, p.outcome, p.description || ""]
      .concat(p.inputs.map(([k, v]) => `${k} ${v}`))
      .concat(p.journeys.map((j) => `${j.id} ${j.title}`))
      .join(" ").toLowerCase();
    return hay.indexOf(needle) >= 0;
  });
  const field = { minHeight: "40px", borderRadius: "8px", border: `1px solid ${C.border}`, background: "transparent", color: "inherit", padding: "0 10px", fontSize: "14px", maxWidth: "100%" };
  return (
    <div>
      <div style={{ display: "flex", flexWrap: "wrap", gap: "8px", margin: "8px 0 12px" }}>
        <input type="search" placeholder="Search name, NI number, employer, outcome…" aria-label="Search personas"
          value={q} onChange={(e) => setQ(e.target.value)} style={Object.assign({}, field, { flex: "1 1 240px" })} />
        <select aria-label="Source" value={source} onChange={(e) => setSource(e.target.value)} style={field}>
          <option value="">All sources</option>
          {sources.map((s) => <option key={s} value={s}>{s}</option>)}
        </select>
        <select aria-label="Journey" value={journey} onChange={(e) => setJourney(e.target.value)} style={field}>
          <option value="">All journeys</option>
          {Object.keys(journeys).sort().map((id) => <option key={id} value={id}>{journeys[id]}</option>)}
        </select>
      </div>
      <div style={{ fontSize: "14px", color: C.muted, marginBottom: "8px" }}>{rows.length} of {data.personas.length} personas</div>
      {rows.map((p) => (
        <details key={p.id} style={{ borderTop: `1px solid ${C.border}`, padding: "10px 0" }}>
          <summary style={{ cursor: "pointer", fontSize: "15px" }}>
            <code>{p.id}</code> · {p.source} · {p.outcome}
            {p.journeys.length > 0 ? ` · ${p.journeys.length} ${p.journeys.length === 1 ? "journey" : "journeys"}` : ""}
          </summary>
          <div style={{ padding: "8px 0 0 4px", fontSize: "14px" }}>
            {p.description && <p style={{ margin: "0 0 8px" }}>{p.description}</p>}
            <div style={{ display: "grid", gridTemplateColumns: "minmax(110px, max-content) 1fr", gap: "6px 12px" }}>
              {p.inputs.map(([k, v], i) => [
                <div key={`k${i}`} style={{ color: C.muted }}>{k}</div>,
                <div key={`v${i}`} style={{ minWidth: 0, overflowWrap: "anywhere" }}>{copyValue(v, `${p.id}-${i}`)}</div>,
              ])}
            </div>
            {p.journeys.length > 0 && (
              <ul style={{ margin: "8px 0 0" }}>
                {p.journeys.map((j) => <li key={j.id}><a href={`/journeys/guides/${j.id}`}>{j.title}</a></li>)}
              </ul>
            )}
          </div>
        </details>
      ))}
    </div>
  );
};
