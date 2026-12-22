// Download buttons for a test persona's payslips. The sandbox dates them from today, one for each month end,
// so the file names are worked out in the reader's browser. Monthly personas only.
export const TestPayslips = ({ persona, employer, months }) => {
  const API = "https://api.sandbox.goteal.co/qa/mocks/demo-payslips";
  const now = new Date();
  const y = now.getUTCFullYear(), m = now.getUTCMonth();
  // On the last day of a month, that month's payslip is already out.
  const last = now.getUTCDate() === new Date(Date.UTC(y, m + 1, 0)).getUTCDate() ? m : m - 1;
  const list = Array.from({ length: months }, (_, i) => new Date(Date.UTC(y, last - months + 1 + i, 1)));
  return (
    <ul>
      {list.map((d) => {
        const month = d.toISOString().slice(0, 7);
        return (
          <li key={month}>
            <a href={`${API}/${persona}/${employer}-${month}.pdf?months=${months}`}>
              {d.toLocaleDateString("en-GB", { month: "long", year: "numeric", timeZone: "UTC" })} payslip
            </a>
          </li>
        );
      })}
    </ul>
  );
};
