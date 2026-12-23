// The searchable list on journeys/personas.mdx. Its data is written by scripts/personas/refresh.py.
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
    "direct-timeout": "The payroll provider takes too long",
    "direct-token-failure": "The payroll provider can't be reached",
    "direct-two-employers": "Two jobs at once",
    "direct-upstream-error": "The payroll provider is down",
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
    "payroll-fortnightly": "Fortnightly pay, no gaps",
    "payroll-fourweekly": "Four-weekly pay, no gaps",
    "payroll-full-window": "Monthly pay, no gaps",
    "payroll-full-window-nomfa": "Monthly pay, with no code to enter",
    "payroll-gap-middle": "A month missing in the middle",
    "payroll-gap-recent": "The two latest months missing",
    "payroll-gap-recent-nomfa": "The two latest months missing, with no code to enter",
    "payroll-locked": "Account locked",
    "payroll-low-income": "Low pay",
    "payroll-outage": "The payroll provider is down",
    "payroll-partial-retrieval": "Only some pay could be retrieved",
    "payroll-password-change-required": "Password change due, but still connects",
    "payroll-rate-limited": "Too many attempts",
    "payroll-slow": "Slow payroll provider",
    "payroll-stale": "Last payslip is too old",
    "payroll-unknown-error": "Unexpected error",
    "payroll-weekly": "Weekly pay, no gaps",
    "payroll-wrong-code": "Wrong code",
    "payroll-wrong-password": "Wrong password",
    "payroll-wrong-then-right-code": "Wrong code first, then the right one",
    "payroll-wrong-then-right-password": "Wrong password first, then the right one",
    "payroll-zero-net": "Take-home pay of zero",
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
