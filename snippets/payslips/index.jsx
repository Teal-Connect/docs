// Links to a test persona's payslips. The sandbox dates them from today, so the file names are worked out in the
// reader's browser. Monthly personas only.
export const TestPayslips = ({ persona, employer, months }) => {
  const API = "https://api.sandbox.goteal.co/qa/mocks/demo-payslips";
  const now = new Date();
  // Teal checks up to the end of last month. On the last day of a month the sandbox already counts the current
  // month's payslip as one of the newest, so ask it for one more to keep the oldest one we need.
  const list = Array.from({ length: months }, (_, i) => new Date(Date.UTC(now.getUTCFullYear(), now.getUTCMonth() - months + i, 1)));
  return (
    <ul>
      {list.map((d) => {
        const month = d.toISOString().slice(0, 7);
        return (
          <li key={month}>
            <a href={`${API}/${persona}/${employer}-${month}.pdf?months=${months + 1}`}>
              {d.toLocaleDateString("en-GB", { month: "long", year: "numeric", timeZone: "UTC" })} payslip
            </a>
          </li>
        );
      })}
    </ul>
  );
};
