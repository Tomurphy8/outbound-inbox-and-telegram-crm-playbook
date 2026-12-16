# A5. Sequencer

The sequencer holds your mailboxes, your leads and your copy, and sends each lead its steps on schedule from a rotating set of mailboxes. It also runs warmup and collects replies in one master inbox.

This playbook uses Smartlead as the reference sequencer. Instantly works the same way; see the end of this doc.

## Why Smartlead

| Feature | Detail |
|---|---|
| Unlimited mailboxes and warmup on every plan | You pay for contacts and sends, not seats |
| API for everything | Add mailboxes, set warmup, create campaigns, load leads, read stats, receive reply webhooks |
| Master inbox | All replies from all mailboxes in one view |
| Plans | Base $39 a month (2,000 contacts, 6,000 sends), Pro $94 (30,000 contacts, 90,000 sends), Smart $174 (unlimited contacts, 150,000 sends), Prime $379 (500,000 sends); annual billing Base $32, Pro $78 (read 16 Dec 2026; check the vendor page) |

The contact limit counts every lead stored in the account, including finished ones. Plan for it: archive finished leads to your own storage before you delete them from the sequencer, so reports and dedupe lists keep the history.

## Connect mailboxes

### By OAuth (preferred)

Email Accounts > Add Account > Google OAuth or Microsoft OAuth. Sign in as the mailbox user and approve. Repeat per mailbox. No password is stored in the sequencer.

### By SMTP and IMAP

Use this for Google mailboxes with an app password (2-step verification on, see [A3](a3-inboxes.md)) or for bulk connection through the API.

| Provider | SMTP host | SMTP port | IMAP host | IMAP port |
|---|---|---|---|---|
| Google Workspace | `smtp.gmail.com` | 465 (SSL) | `imap.gmail.com` | 993 |
| Microsoft 365 | `smtp.office365.com` | 587 (STARTTLS) | `outlook.office365.com` | 993 |

Username is the full email address. Password is the app password, never the login password.

### Through the API

Base URL: `https://server.smartlead.ai/api/v1`. Authentication is an `api_key` query parameter on every request.

Because the key travels in the URL, it can end up in proxy logs, shell history and error traces. So:

1. Keep the key in `.env`, not in commands.
2. Never print or log full request URLs.
3. Catch HTTP errors and print the status and path only.
4. Rotate the key if a log with a URL ever leaves your machine.

Endpoints used in this playbook:

| Method and path | Use |
|---|---|
| `GET /email-accounts/?offset=0&limit=100` | List mailboxes (page with offset) |
| `POST /email-accounts/save` | Add a mailbox by SMTP/IMAP |
| `POST /email-accounts/{id}/warmup` | Set warmup: `warmup_enabled`, `total_warmup_per_day`, `daily_rampup`, `reply_rate_percentage` |
| `GET /email-accounts/{id}/warmup-stats` | Warmup stats for one mailbox |
| `GET /campaigns` | List campaigns |
| `POST /campaigns/{id}/leads` | Load leads into a campaign |

The reference script wraps the mailbox calls. It defaults to a dry run and prompts for the app password, so the password never lands in shell history:

```bash
# List mailboxes
python3 reference/connect_smartlead.py list

# Add a Google mailbox (prompts for the app password); dry run first.
# Cold cap 0 while it warms; raise it with the cap command after the gate.
python3 reference/connect_smartlead.py add --email jordan@getacme.com \
  --name "Jordan Lee" --max-per-day 0
python3 reference/connect_smartlead.py add --email jordan@getacme.com \
  --name "Jordan Lee" --max-per-day 0 --apply

# After the warmup gate: week 1 of the cold ramp
python3 reference/connect_smartlead.py cap --email jordan@getacme.com --max-per-day 5 --apply

# Turn on warmup
python3 reference/connect_smartlead.py warmup --email jordan@getacme.com \
  --per-day 30 --rampup 2 --reply-rate 35 --apply
```

Check the vendor's API reference for request bodies before you build on other endpoints; field names change.

## Campaign settings checklist

Create each campaign in a paused or draft state and set every item before you attach mailboxes.

| Setting | Value |
|---|---|
| Status | Draft until the before-start checklist passes |
| Name | `<segment> <persona> <yyyy-mm>`, for example `payments-ops heads 2027-01` |
| Steps | 3: day 0 (with subject), day 3 or 4, day 7 to 10 (same thread, empty subject) |
| Stop on reply | On (any reply, including out-of-office, stops the sequence for that lead) |
| Plain text | On. No HTML, no images, no links in step 1 |
| Open tracking | Off |
| Click tracking | Off |
| Time zone | The recipients' time zone; split campaigns by region if needed |
| Sending days and hours | Monday to Friday, 08:00 to 17:00 |
| Minimum gap between emails | 10 minutes or more per mailbox |
| New leads a day | 20 per campaign as a start; the mailbox caps set the real pace |
| Mailboxes | Only mailboxes that passed the warmup gate ([A4](a4-warmup.md)) |
| Daily cap per mailbox | 20 cold emails (5, 10, 15 in the ramp weeks) |
| A/B versions | 2 versions of step 1 to start; add more only with enough volume (about 1,000 people per version) |
| Footer | Opt-out line and postal address (below) |

Why tracking stays off: open tracking adds an invisible image and click tracking rewrites links through a tracking domain. Both add HTML and outside domains to a message that should look like a plain note from one person. Apple Mail Privacy Protection also inflates open rates, so the number misleads. Replies and meetings are the metrics that matter.

## Daily caps and capacity

Formulas:

```text
emails a day          = live mailboxes x cold cap (20)
first touches a day   = emails a day / steps per lead (3), once the sequence is running
days to finish a list = leads x steps / emails a day   (+ the ramp weeks)
```

Examples:

| Live mailboxes | Emails a day | Emails a month (22 working days) | Leads fully sequenced a month (3 steps) |
|---|---|---|---|
| 10 | 200 | 4,400 | about 1,470 |
| 30 | 600 | 13,200 | about 4,400 |

In the first three weeks after the gate, use 5, 10 and 15 a day per mailbox instead of 20.

## Sending windows

- Send in the recipient's working hours. A 03:00 email from a "person" looks automated.
- Tuesday to Thursday mornings tend to get the most replies, but the difference is small. Do not compress all sends into one window; it creates bursts.
- Pause campaigns over regional holidays (late December to early January in most markets). Out-of-office replies spike and real replies drop.

## Spintax

Spintax writes alternatives into the copy: `{Hi|Hey} {{first_name}}`. The sequencer picks one option per email. Use it to keep a thousand emails from being word-for-word copies of each other and to give every version natural variety.

Rules:

1. Spin small words: greetings, verbs (`{grow|expand}`), connectors (`{for|that fit}`), time words (`{a month|each month}`).
2. Aim for one spin block every 3 to 5 words.
3. Never spin numbers, names, company names, offers or claims. Every option must say the same thing.
4. Never put a variable inside a block. `{hi|{{first_name}} hi}` breaks in most sequencers.
5. Keep the first option of each block as the "plain" version, so you can read the email straight through.
6. Vary layout (a PS in one version, two short paragraphs in another) across versions, not inside a block.

Spintax does not fix a weak list or weak copy. Providers judge engagement and complaints; a relevant offer to the right person matters far more than variation.

## Plain text and stop on reply

- Step 1: plain text, under 65 words, no link, no image, no attachment. See [A7](a7-copy-checklist.md).
- Steps 2 and 3: plain text, same thread. A link to a booking page or a resource is fine in step 2 or 3 if it earns its place; use your main domain or a known booking domain, never the sending domain.
- Stop on reply: on. A person who answered must never get the next automated step.

## Opt-out, unsubscribe and the law

Every email offers a way out, and you honour it at once, everywhere.

1. Put an opt-out line in every step: `Reply "no" and I won't follow up.`
2. When someone opts out, block the address (and the whole domain, if they ask for the company) in the sequencer's global block list, in every campaign, and in your CRM.
3. Support one-click unsubscribe (the `List-Unsubscribe` and `List-Unsubscribe-Post` headers). Gmail and Yahoo require it for senders of 5,000+ messages a day to their users, along with SPF, DKIM, DMARC and a spam complaint rate under 0.3%. Below that volume it still helps: a reader who can unsubscribe in one click does not need the spam button. Check the sequencer's unsubscribe setting and test it on a seed inbox.
4. Add your company's physical postal address to the footer. CAN-SPAM (United States) requires it on commercial email.
5. Check local law before you email a country:
   - EU and UK (GDPR, and PECR in the UK): B2B email to corporate addresses usually rests on legitimate interest; you need a documented assessment, a privacy notice, and a fast erasure process. Sole traders and some partnerships count as individuals under PECR.
   - Canada (CASL): stricter. Cold commercial email needs implied consent, such as an address the person published with no "no solicitation" notice and a message relevant to their role.
   - This playbook is not legal advice. Ask counsel for your markets.

## Before-start checklist

Run this for every campaign, every time. A person signs off before the campaign starts.

1. Copy scored 8 of 10 or better on the checklist ([A7](a7-copy-checklist.md)) and reviewed by a second person or a reviewer agent.
2. Every variable has a 100% fill rate in the lead file, or the sentence reads correctly without it.
3. Leads verified within the last 14 days; only "ok" results (and catch-all on a proven pattern).
4. Leads deduplicated against every other campaign, the CRM, current customers and the global block list.
5. Opt-out line and postal address in every step and every version.
6. Mailboxes attached have all passed the gate; caps set to the ramp week.
7. Tracking off, plain text on, stop on reply on, time zone and hours set.
8. One test lead (your own seed address) receives step 1; the header shows SPF, DKIM, DMARC pass.
9. The reply route is live: someone gets notified within minutes ([A8](a8-reply-handling-and-attribution.md)).

## Instantly as the alternative

Instantly offers the same core: unlimited mailboxes and warmup, campaigns with A/B versions, a unified inbox, an API and webhooks. Outreach Growth costs $47 a month for unlimited email accounts and warmup, 1,000 uploaded contacts and 5,000 emails a month (read 16 Dec 2026; check the vendor page for higher tiers).

Differences that matter in practice:

| | Smartlead | Instantly |
|---|---|---|
| Pricing unit | Contacts stored and sends | Uploaded contacts and emails a month, plus credit bundles |
| API key | Query parameter | Bearer header (v2 API) |
| Built-in lead database | Add-on | Included in bundles |

Everything else in this playbook (domains, DNS, warmup gate, caps, copy rules, kill switches) applies unchanged.

Next: [A6. Deliverability monitoring](a6-deliverability-monitoring.md)
