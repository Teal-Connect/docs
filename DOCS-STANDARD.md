# Docs standard

Our docs are for people. Follow this page whether you're a person, an agent or a script.

## Who we write for

- **Business:** wants to know what Teal does and what they'd need to do.
- **PM and operations:** choose a setup and try it out.
- **Developers:** integrate, test and go live.

A business reader should be able to stop after the first few lines. A developer should be able to jump straight to the detail.

## Where things go

| Section | Question it answers |
|---|---|
| Overview | What is Teal, what are the sources, what do I get back? |
| Choose your setup | Console, hosted webapp or API? Which sources? |
| Try it | How do I see it work quickly? |
| Build | How do I integrate and go live? |
| Reference | Endpoints, personas, providers, errors |

There are five journey pages: Direct Connections, User Connections, Doc Scan, Gov Connect, and When something goes wrong.

## How every guide is built

1. **In a nutshell.** What it is and when to use it, in about three sentences. No code or IDs.
2. **How it works.** The main path in about five steps, and what the reader needs to decide.
3. **Try it and go deeper.** Persona, API calls and edge cases, in tabs or collapsed.

Endpoint pages in Reference don't need the three layers.

## Limits

- **Titles:** six words or fewer, no colon.
- **Length:** about 600 words before tabs or collapsed content.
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
- **Phone screens:** about 220 px wide, side by side in step order. They open larger when clicked.
- **Console screens:** crop to the relevant panel and highlight the control to use.
- Capture at double resolution, so text stays sharp.
- Show Northgate Loans as the lender, with test personas only.
- **Caption:** step number and action in bold, then one line on why it matters.

> **2. Find your employer**
> The applicant searches by company name. If it isn't listed, they can upload payslips instead.

## Test personas

- Give each one a realistic name and a short story: "Nadia Holt, employed, one job". Never "Hmrc Persona01".
- Lead with the name. Show an ID only where the reader has to type it.
- Say which details decide the result: "Use this NI number exactly. The name doesn't affect the result."

## When something changes

Update the page that already covers it. Don't add a section just because something shipped.

| What changed | Where it goes |
|---|---|
| Endpoint, field or error | API Reference. Change a guide only if the reader must do something differently. |
| Webhook event | The webhooks guide and API Reference |
| Setting | Choose your setup and API Reference |
| Provider or persona | The list in Reference |
| Main path for a source | "How it works" on that source's page |
| Edge case | "Go deeper" on that source's page, or When something goes wrong |
| Something removed | Every page that mentions it, plus a redirect if a page goes |
| Nothing the reader would notice | No change to the docs |

Scripts write to Reference only. A person writes or edits every guide.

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
