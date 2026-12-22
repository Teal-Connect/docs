# Docs standard

Our docs are for people. Follow this page whether you're a person, an agent or a script.

## Who we write for

- **Business:** wants to know what Teal does and what they'd need to do.
- **PM and operations:** choose a setup and try it out.
- **Developers:** integrate, test and go live.

A business reader should be able to stop after the first few lines. A developer should be able to jump straight to the detail.

## Where things go

The menu follows how Teal works, not who's reading.

| Group | What belongs there |
|---|---|
| Get started | What Teal is, how a check works, and a first request |
| Journeys | The main routes an applicant can take, each one started from the Console. Less common routes go in the list on Choose a journey |
| Products | One page for each: Direct Connections, User Connections, Doc Scan, Gov Connect |
| Ways to use Teal | Teal Console, hosted webapp, API |
| In every check | What every product needs or returns: applicants, authorisations, results, webhooks |
| Optional extras | What you can add to a check: recurring checks, affordability |
| Test and go live | Sandbox, test personas, failures, go-live checklist |

The API reference uses the same names for the groups it needs: Products, In every check and Optional extras. It adds Settings.

Not sure where something goes? Ask: does it bring in income (Products), does every check need it (In every check), or can you do without it (Optional extras)?

## How every guide is built

1. **In a nutshell.** What it is and when to use it, in about three sentences. No code or IDs.
2. **How it works.** The main path in about five steps, and what the reader needs to decide.
3. **Try it and go deeper.** Persona, API calls and edge cases, in tabs or collapsed.

Endpoint pages in the API reference don't need the three layers.

**Journeys** follow one format, so people can compare them: what the applicant does, how to try it from the Console, what you get, and how to use it with your applicants. API calls are collapsed. Name each one after the route, in neutral words: "Payslips as a backup", not "They can't sign in".

Steps in the Console go in the journey. Steps with the API go on the product page. Each links to the other.

Use `user-connections.mdx` as the model for a product page.

## Limits

- **Page titles:** six words or fewer, no colon.
- **Length:** about 600 words before tabs or collapsed content. The Sandbox guide is the exception, because developers use it to copy each call.
- **Facts:** explain each one on one page. Other pages link to it.
- **New pages:** only when no existing page fits, and a person agrees.

## Words

| Use | Not |
|---|---|
| applicant | end user, borrower |
| hosted webapp | WebUI, modal, hosted flow |
| authorisation | consent |
| Direct Connections, User Connections, Doc Scan, Gov Connect | other names for the sources |

Quote on-screen labels and API values exactly, even when they use another word.

Write in UK English. Use short sentences and say "you". Say what the reader can do, not how the system works inside.

## Screenshots

- Use one only where someone has to do or decide something. Never show a loading screen.
- **Phone screens:** about 220 px wide, side by side in step order. Two fit on a row, so use one, two or four.
- **Reuse them:** keep phone screens in `images/screens/`, one file for each screen, so a change only has to be made once.
- **Console screens:** crop to the relevant panel. Highlight the control to use if there's more than one. Keep them in `images/console/`.
- Capture at double resolution, so text stays sharp.
- Show Northgate Loans as the lender, with test personas only.
- **Caption:** step number and action in bold, then one line on why it matters.

> **2. Find your employer**
> The applicant searches by company name. If it isn't listed, they can upload payslips instead.

## Test personas

- Lead with a few main examples. Put the full list below them, for people who need more.
- Give each one a realistic name and a short story: "Nadia Holt, employed, one job". Never "Hmrc Persona01".
- Lead with the name. Show an ID only where the reader has to type it.
- Say which details decide the result: "Use this NI number exactly. The name doesn't affect the result."

## When something changes

Update the page that already covers it. Don't add a section just because something shipped.

| What changed | Where it goes |
|---|---|
| Endpoint, field or error | API reference. Change a guide only if the reader must do something differently. |
| Webhook event | Webhooks and the API reference |
| Setting | The page for the product or extra it controls, and the API reference |
| Recommended settings in the Console | The table on Teal Console |
| Applicant journey | Its page in Journeys if it's one of the six. If not, the list of less common ones on Choose a journey |
| Provider | The page for that product |
| Test persona | The index on Test personas. Give it a plain label in `snippets/personas/index.jsx`, and change the main examples only if a person agrees. |
| Main path for a source | "How it works" on that source's page |
| Edge case | "Go deeper" on that source's page, or When a check fails |
| Something removed | Every page that mentions it, plus a redirect if a page goes |
| Nothing the reader would notice | No change to the docs |

Scripts write to the API reference and the test persona index only. A person writes or edits every guide.

## Never publish

- Draft notices, internal environment names, or links to private repositories.
- Real customer data, credentials or working API keys.
- How our checks detect fraud.

This repository is public, so the same applies to pull requests and comments.

## Before you merge

**Must pass**
- [ ] The facts match the latest code, and the pull request says which commit you checked.
- [ ] The change is on the right page and doesn't explain something another page already covers.
- [ ] Titles, length, words, screenshots and test personas follow this standard.
- [ ] Nothing from "Never publish" is included.
- [ ] `mint validate` and `mint broken-links` pass, and you've looked at the page in the preview.

**A person decides**
- [ ] A business reader would understand the nutshell on its own.
- [ ] The page got clearer, not just longer.
