# Docs standard

Our docs are for people first, and clear enough for a client's AI agent to build from. Follow this page whether you're a person, an agent or a script.

## Who we write for

- **Business:** wants to know what Teal does and what they'd need to do.
- **PM and operations:** choose a setup and try it out.
- **Developers:** understand how it fits together, integrate, test and go live.
- **AI agents working for a client:** build the whole integration without having to guess.

A business reader should be able to stop after the first few lines. A developer should be able to jump straight to the detail. Agents need exact detail more than extra pages, so put it in the API reference and the developer pages, and keep the guides short.

## Where things go

The menu follows how Teal works, not who's reading.

| Group | What belongs there |
|---|---|
| Get started | What Teal is, and how to check an applicant |
| Products | One page for each: Direct Connections, User Connections, Doc Scan, Gov Connect. Add-ons (recurring checks, affordability) are in a submenu |
| Ways to use Teal | Teal Console (for your team), hosted webapp (for applicants), Teal API (for developers). The Quickstart and Test with the API are in a submenu under Teal API |
| Run a check | What every check needs or returns: applicants, authorisations, results, webhooks, failures |
| Test and go live | Sandbox, example journeys (in a submenu), test personas, go-live checklist |

The API reference follows the order of a check: Start a check, Products (with Add-ons in a submenu), Read the result, then Configuration (webhooks and settings). Every endpoint sits in a submenu. Name each endpoint page after what it does, as a verb and a thing: "Submit a sign-in code", not "MFA".

Endpoint names follow one pattern:

- **Say which data it covers:** "Get payroll data" and "Get HMRC data", not "Get income" for either.
- **Use the same verb for the same job:** Create, Get, List, Update and Delete for what Teal holds. **Refresh** retrieves new data from a source. **Submit** sends something the applicant gave you.
- **Say applicant, not user**, and explain once that the API calls them a `user`.
- **Match the group:** a name should make sense under its menu heading.
- **Each product's group shows how to start with it:** the endpoints that connect, look up or submit. If two products share an endpoint, give each its own page, named for that product.
- **Under "Read the result":** Income and employment holds payroll data and HMRC data. Documents holds the other documents and every uploaded file. Connected accounts holds the payroll and HMRC accounts an applicant has connected. "Get HMRC data" is listed under Gov Connect too, because only that product returns it.

Someone new to Teal should be able to read the menu from top to bottom and learn a little more with each page.

### Does it belong here?

Before you add a line, row, note or link, ask: **would someone reading this page need this here?** If not, move it to the page where they would, or leave it out.

- A note about testing repeat checks doesn't belong on the go-live checklist. It belongs with recurring checks.
- An optional feature doesn't need a row on every product page. Explain it once, on its own page.
- "Further details" is for the next step on the same topic. It isn't a place for leftovers.

## How every guide is built

1. **In a nutshell.** What it is and when to use it, in about three sentences. No code or IDs.
2. **How it works.** The main path in about five steps, and what the reader needs to decide.
3. **Try it, then further details.** Persona, API calls and edge cases, in tabs or collapsed.

Endpoint pages in the API reference don't need the three layers.

**Journeys** follow one format, so people can compare them: what the applicant does, how to test it from the Console, what you get, and how to use it with your applicants. API calls are collapsed. Name each one after the route, in neutral words: "Payslips as a backup", not "They can't sign in".

Steps in the Console go in the journey. Steps with the API go on the product page. Each links to the other.

Use `user-connections.mdx` as the model for a product page.

## What every endpoint needs

Developers and AI agents build from `api-reference/openapi.yaml`, so it has to be complete without a guide next to it.

- **A clear name:** the summary matches the page title, unless two pages share the endpoint, with its own `operationId` and a tag for its menu group.
- **Every field:** what it means, whether it's required, and whether it can be empty.
- **Allowed values:** list them all, spelled exactly as the API returns them.
- **Lists:** the default and highest `limit`.
- **Errors:** every status it can return, what caused it and what to do next.
- **Sending it twice:** say so if a second call isn't safe.
- **Webhooks:** which event follows, if any, and an example of it.
- **Examples:** realistic, fictional, and the same as what the sandbox returns. NI numbers start with `QQ`, except a test persona's, which must be exactly what the sandbox expects.

Check each one against the code, not against the old docs.

## Limits

- **Page titles:** six words or fewer, no colon. An endpoint can have more if it needs them to say which data it covers.
- **Length:** about 600 words before tabs or collapsed content. Test with the API is the exception, because developers copy each call from it.
- **Facts:** explain each one on one page. Other pages link to it.
- **New pages:** only when no existing page fits, and a person agrees.

## Words

Use the words our product and website use. Don't invent new names.

| Use | Not |
|---|---|
| applicant | end user, borrower |
| income and employment, for everything a check gives you | income on its own, pay and employment |
| payroll data, for results from Direct Connections, User Connections and payslips | pay and employment, payroll income |
| HMRC data, for results from Gov Connect | HMRC income, HMRC record |
| Teal retrieves, gets or finds | Teal collects data |
| payroll provider | payroll system |
| check | verification, unless you're quoting the API or a screen |
| direct match | instant match, background match |
| trust score (High is good) | fraud score, risk score |
| tax records, to explain what HMRC data contains | tax record, for the whole result |
| hosted webapp | WebUI, modal, hosted flow |
| authorisation | consent |
| infrastructure, API | platform |
| Direct Connections, User Connections, Doc Scan, Gov Connect | other names for the sources |

Quote on-screen labels and API values exactly, even when they use another word.

Write in UK English. Say what the reader can do, not how the system works inside.

## Tone

Write like API documentation: professional, precise and neutral. Keep it plain too, with short sentences and "you". Contractions are fine. Don't write the way you'd chat, tell a story or sell.

| Use | Not |
|---|---|
| fictional applicants, test data | made-up applicants, people who live in the sandbox |
| production | the real Teal |
| returns, retrieves | brings back, comes back |
| request | ask for |
| fails, is unavailable, is rejected | doesn't work, is down, is refused |
| immediately, directly from | straight away, straight from |
| no action is needed | they don't have to do anything |
| review | have someone look at |
| "This example uses **Hannah Price**, who has two jobs." | "Meet Hannah. She has two jobs." |

- **Headings and labels:** name the topic: "Key decisions", "Period", "Fallback products", "Troubleshooting". Don't use a question or a chatty phrase, such as "How far back?" or "When something goes wrong".
- **The same section has the same heading on every page:** "How it works", "Key decisions", "Turn it on", "Try it in the sandbox", "Further details". Journeys use "Try it from the Console".
- **Say it exactly:** "This check didn't find a match", not "It didn't find them this time".
- **Applicants are people:** professional doesn't mean cold. Never imply that an applicant is at fault or suspected of something.

## Screenshots

- Use one only where someone has to do or decide something. Never show a loading screen.
- **Phone screens:** about 220 px wide, side by side in step order. Two fit on a row, so use one, two or four.
- **Reuse them:** keep phone screens in `images/screens/`, one file for each screen, so a change only has to be made once.
- **Console screens:** crop to the relevant panel. Highlight the control to use if there's more than one. Keep them in `images/console/`.
- Capture at double resolution, so text stays sharp.
- Show Northgate Loans as the lender, with test personas only.
- **Phone header:** show only the Northgate Loans logo, centred, without the name next to it. Use `images/northgate-loans-logo.png`. Don't show initials on their own, as applicants never see that.
- **Caption:** step number and action in bold, then one line on why it matters.

> **2. Find your employer**
> The applicant searches by company name. If it isn't listed, they can upload payslips instead.

## Test personas

- Lead with a few main examples. Put the full list below them, for people who need more.
- Give each one a realistic name and a short profile: "Nadia Holt, employed, one job". Never "Hmrc Persona01".
- Lead with the name. Show an ID only where the reader has to type it.
- Every name, date of birth, NI number, postcode and username must match the sandbox code. Check them again whenever you edit a persona.
- Say which details determine the result: "Use this NI number exactly. The name doesn't affect the result."

## When something changes

Update the page that already covers it. Don't add a section just because something shipped.

| What changed | Where it goes |
|---|---|
| Endpoint, field or error | API reference. Change a guide only if the reader must do something differently. |
| Webhook event | Webhooks and the API reference |
| Setting | The page for the product or add-on it controls, and the API reference |
| Recommended settings in the Console | The table on Teal Console |
| Applicant journey | Its page in Example journeys if it's one of the six. If not, the list of less common ones on the Example journeys page |
| Provider | The page for that product |
| Test persona | The index on Test personas. It stays out until it gives the same result twice in the sandbox and someone gives it a plain label in `snippets/personas/index.jsx`, and change the main examples only if a person agrees. |
| Main path for a source | "How it works" on that source's page |
| Edge case | "Further details" on that source's page, or When a check fails |
| Something removed | Every page that mentions it, plus a redirect if a page goes |
| Nothing the reader would notice | No change to the docs |

Scripts write to the API reference and the test persona index only. A person writes or edits every guide.

## Never publish

- Products, options or endpoints that aren't available to every client in production, even with a note. If it's only in the sandbox, leave it out, unless it's a setting that helps clients test their integration, such as `allow_loopback_embed`. Say that it's for the sandbox only.
- Draft notices, internal environment names, or links to private repositories.
- Real customer data, credentials or working API keys.
- How our checks detect fraud: what they look for, their names, or what sets a score.
- How a check decides: which details have to match, what gets compared or left out, what counts as enough, or when it stops looking. Tell the reader what to send and what to check instead.
- Anything the applicant could do to stop a client finding out about a change.
- Endpoints that only the Console uses, and where or how Teal stores things.
- How Teal connects to a payroll provider, or which ones it connects to directly.
- Percentages for coverage or match rates.
- Example keys, tokens, addresses or phone numbers that could be real. Use a placeholder, `example.com` or 07700 900000 to 900999.
- Anything that would help someone fake a check or attack Teal. If you're not sure, ask before it goes in a pull request.

This repository is public, so the same applies to pull requests and comments.

## Before you merge

**Must pass**
- [ ] The facts match the latest code, and the pull request says which commit you checked.
- [ ] The change is on the right page, a reader of that page needs it there, and it doesn't explain something another page already covers.
- [ ] Titles, length, words, tone, screenshots and test personas follow this standard.
- [ ] Every endpoint you changed has everything in "What every endpoint needs".
- [ ] Nothing from "Never publish" is included.
- [ ] `mint validate` and `mint broken-links` pass, and you've looked at the page in the preview.

**A person decides**
- [ ] A business reader would understand the nutshell on its own.
- [ ] The page got clearer, not just longer.
