# A5. Sequencer

Each lead gets every step on time, from a rotating set of warmed inboxes, under a safe daily cap.

Connect the inboxes, set each campaign, and check it before it starts.

In this doc:

- [Connect inboxes](#connect-inboxes)
- [Campaign settings checklist](#campaign-settings-checklist)
- [Daily caps and capacity](#daily-caps-and-capacity)
- [Removal requests, unsubscribe and the law](#removal-requests-unsubscribe-and-the-law)
- [Before-start checklist](#before-start-checklist)
- [Instantly as the alternative](#instantly-as-the-alternative)

## Why Smartlead

This playbook uses Smartlead. Instantly works the same way ([see below](#instantly-as-the-alternative)).

| Feature | Detail |
|---|---|
| Unlimited inboxes and warmup on every plan | You pay for contacts and sends, not seats |
| API | Add inboxes, set warmup, create campaigns, load leads, read stats, receive reply webhooks |
| Master inbox | All replies from all inboxes in one view |
| Plans | Base $39 a month (2,000 contacts, 6,000 sends). Pro $94 (30,000 contacts, 90,000 sends). Smart $174 (unlimited contacts, 150,000 sends). Prime $379 (500,000 sends). Annual billing: Base $32, Pro $78 (read 16 Dec 2026; check the vendor page). |

The contact limit counts finished leads too. Archive them to your own storage before you delete them, so reports and dedupe lists keep the history.

## Connect inboxes

### By OAuth (preferred)

1. Open Email Accounts > Add Account > Google OAuth or Microsoft OAuth.
2. Sign in as the inbox user and approve.
3. Repeat for each inbox. The sequencer stores no password.

### By SMTP and IMAP

Use SMTP for Google inboxes with an app password ([A3](a3-inboxes.md)), or to connect many inboxes through the API.

| Provider | SMTP host | SMTP port | IMAP host | IMAP port |
|---|---|---|---|---|
| Google Workspace | `smtp.gmail.com` | 465 (SSL) | `imap.gmail.com` | 993 |
| Microsoft 365 | `smtp.office365.com` | 587 (STARTTLS) | `outlook.office365.com` | 993 |

Log in with the full email address and the app password, never the login password.

### Through the API

Base URL: `https://server.smartlead.ai/api/v1`. The key travels as an `api_key` query parameter, so logs and error traces can hold it:

1. Keep the key in `.env`, not in commands.
2. Never print or log full request URLs.
3. Catch HTTP errors and print the status and path only.
4. Rotate the key if a log with a URL ever leaves your machine.

Endpoints:

| Method and path | Use |
|---|---|
| `GET /email-accounts/?offset=0&limit=100` | List inboxes (page with offset) |
| `POST /email-accounts/save` | Add an inbox by SMTP/IMAP |
| `POST /email-accounts/{id}/warmup` | Set warmup: `warmup_enabled`, `total_warmup_per_day`, `daily_rampup`, `reply_rate_percentage` |
| `GET /email-accounts/{id}/warmup-stats` | Warmup stats for one inbox |
| `GET /campaigns` | List campaigns |
| `POST /campaigns/{id}/leads` | Load leads into a campaign |

The reference script runs dry by default and prompts for the app password, which keeps it out of shell history:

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

Field names change. Check the vendor's API reference before you use other endpoints.

## Campaign settings checklist

Create each campaign as a draft and set every item before you attach inboxes.

| Setting | Value |
|---|---|
| Status | Draft until the before-start checklist passes |
| Name | `<segment> <persona> <yyyy-mm>`, for example `payments-ops heads 2027-01` |
| Steps | 3: day 0 (with subject), day 3 or 4, day 7 to 10 (same thread, empty subject) |
| Stop on reply | On (any reply, out-of-office too, stops the lead) |
| Plain text | On. No HTML, no images, no links in step 1 |
| Open tracking | Off |
| Click tracking | Off |
| Time zone | The recipients' time zone; split campaigns by region if needed |
| Sending days and hours | Monday to Friday, 08:00 to 17:00 |
| Minimum gap between emails | 10 minutes or more per inbox |
| New leads a day | 20 per campaign as a start; the daily caps set the real pace |
| Inboxes | Only inboxes that passed the warmup gate ([A4](a4-warmup.md)) |
| Daily cap per inbox | 20 cold emails (5, 10, 15 in the ramp weeks) |
| A/B versions | 2 versions of step 1; more only at about 1,000 people per version |
| Footer | Removal line and postal address (below) |

Tracking adds an invisible image or rewritten links, so a plain note gets HTML and outside domains. Apple Mail Privacy Protection also inflates opens. Measure replies and meetings.

## Daily caps and capacity

```text
emails a day          = live mailboxes x cold cap (20)
first touches a day   = emails a day / steps per lead (3), once the sequence is running
days to finish a list = leads x steps / emails a day   (+ the ramp weeks)
```

| Live inboxes | Emails a day | Emails a month (22 working days) | Leads fully sequenced a month (3 steps) |
|---|---|---|---|
| 10 | 200 | 4,400 | about 1,470 |
| 30 | 600 | 13,200 | about 4,400 |

## Sending windows

- Send in the recipient's working hours. An email at 03:00 looks automated.
- Spread sends across the day. Tuesday to Thursday mornings get slightly more replies.
- Pause over regional holidays (late December to early January in most markets).

## Spintax

Spintax writes alternatives into the copy: `{Hi|Hey} {{first_name}}`. The sequencer picks one option per email, so no two emails are word-for-word copies.

1. Spin small words: greetings, verbs (`{grow|expand}`), connectors (`{for|that fit}`), time words (`{a month|each month}`).
2. Aim for one spin block every 3 to 5 words.
3. Never spin numbers, names, company names, offers or claims.
4. Never put a variable inside a block. `{hi|{{first_name}} hi}` breaks in most sequencers.
5. Make the first option of each block the "plain" version, so the email reads straight through.
6. Vary layout across versions (a PS in one, two short paragraphs in another), not inside a block.

Spintax does not fix a weak list or weak copy.

## Plain text and stop on reply

- Step 1: under 65 words, no link, no image, no attachment ([A7](a7-copy-checklist.md)).
- Steps 2 and 3: same thread. One link is fine if the reader needs it, on your main domain or a known booking domain.
- Stop on reply: on.

## Removal requests, unsubscribe and the law

Apply each removal request at once, in every tool.

1. Put a removal line in every step: `Reply "no" and I won't follow up.`
2. Block the address in the global block list, every campaign and your CRM. Block the domain if they ask for the company.
3. Support one-click unsubscribe (the `List-Unsubscribe` and `List-Unsubscribe-Post` headers). Gmail and Yahoo require it, with SPF, DKIM, DMARC and a spam rate under 0.3%, from senders of 5,000+ messages a day. At lower volume it still saves a spam click. Test it on a seed inbox.
4. Add your postal address to the footer. CAN-SPAM (United States) requires it.
5. Check local law before you email a country:
   - EU and UK (GDPR, and PECR in the UK): B2B email to work addresses usually rests on legitimate interest. You need a documented assessment, a privacy notice and fast erasure. Sole traders and some partnerships count as individuals under PECR.
   - Canada (CASL): stricter. Cold email needs implied consent, for example a published address with no "no solicitation" notice and a message relevant to the role.
   - This playbook is not legal advice. Ask counsel for your markets.

## Before-start checklist

A person signs off on this list before every campaign starts.

1. The copy scores 8 of 10 or better ([A7](a7-copy-checklist.md)) and a second reviewer read it.
2. Every variable has a 100% fill rate, or the sentence reads correctly without it.
3. Every lead was verified in the last 14 days: "ok" only, plus catch-all where the pattern delivered before.
4. Leads are deduped against other campaigns, the CRM, customers and the global block list.
5. Every step and version has the removal line and postal address.
6. Every inbox passed the gate, with the daily cap of its ramp week.
7. Tracking is off, plain text on, stop on reply on, time zone and hours set.
8. Your own seed address got step 1, with SPF, DKIM and DMARC pass in the header.
9. The reply alert reaches a person within minutes ([A8](a8-reply-handling-and-attribution.md)).

## Instantly as the alternative

Instantly has A/B versions, a unified inbox, an API and webhooks. Outreach Growth costs $47 a month (read 16 Dec 2026; check the vendor page). It includes unlimited email accounts and warmup, 1,000 uploaded contacts and 5,000 emails a month.

| | Smartlead | Instantly |
|---|---|---|
| Pricing unit | Contacts stored and sends | Uploaded contacts and emails a month, plus credit bundles |
| API key | Query parameter | Bearer header (v2 API) |
| Built-in lead database | Add-on | Included in bundles |

The rest of this playbook applies to Instantly unchanged.

Next: [A6. Deliverability monitoring](a6-deliverability-monitoring.md)
