# B4. Email to Telegram handoff

Email finds people. Telegram is where many crypto, fintech and payments deals then move fast. This section covers how a person moves from the email sequencer, an event, or a group intro into ChainBD, with the right tags and pipeline stage, and with their permission.

## The three entry flows

| Flow | Trigger | First ChainBD stage | Permission to DM comes from |
|---|---|---|---|
| 1. Email reply | Positive reply in the sequencer | Replied (or Meeting booked) | The prospect shares a handle or agrees to move chat |
| 2. Event contact | You met in person and they gave you their handle | Replied | The conversation and the handle exchange |
| 3. Warm intro in a group | A mutual contact introduces you in a shared group | Replied | The introduction |

## Flow 1: positive email reply

```mermaid
sequenceDiagram
    participant P as Prospect
    participant S as Sequencer (Smartlead)
    participant H as Reply handler (webhook or poll)
    participant R as Rep
    participant C as ChainBD
    P->>S: Replies "interested, send details"
    S->>H: EMAIL_REPLY webhook
    H->>H: Label reply (positive)
    H->>R: Alert within minutes (Telegram or Slack)
    H->>C: Search contact by email
    alt not found
        H->>C: POST /contacts/crm (name, email, title, company)
    end
    H->>C: Add tags source:email, campaign:<id>, segment:<name>
    H->>C: POST /pipeline/opportunities (stage Replied)
    R->>P: Human reply by email within the hour
    R->>P: Offers a call, and Telegram if they prefer
    P->>R: Shares Telegram handle
    R->>C: Update contact username, move stage to Meeting booked
    R->>P: First Telegram message, referencing the email thread
```

### Steps

1. The sequencer stops the sequence on reply. Check that "stop on reply" is on for every campaign ([A5](a5-sequencer.md)).
2. The reply handler labels the reply ([A8](a8-reply-handling-and-attribution.md)). Only `positive`, `question` and `referral` move on to ChainBD.
3. The rep answers by email first. The prospect chose email, so the first answer goes there.
4. The handler creates or updates the ChainBD contact. Use a key with the `contacts` scope.
5. The handler adds three tags: `source:email`, `campaign:<campaign id>`, `segment:<segment>`.
6. The handler creates an opportunity at stage "Replied". If the reply already holds a booked time, use "Meeting booked".
7. In the email answer, the rep offers Telegram as an option: "If Telegram is easier for you, my handle is @jordanlee." Do not move the thread without the prospect's yes.
8. When the prospect shares a handle or messages first, the rep updates the contact's `username` and sends the first Telegram message. That message names the email thread so the prospect knows who you are.

### Reference code

```bash
# 1. search for the contact by email
python3 reference/chainrm_client.py contacts --search "sam@example.org"

# 2. create if missing (dry run prints the body)
python3 reference/chainrm_client.py add-contact \
  --name "Sam Rivera" --email "sam@example.org" \
  --title "Head of Partnerships" --website "example.org" \
  --notes "Email reply, campaign 2026-12-psp-q1, asked for pricing"

# 3. same call, for real
python3 reference/chainrm_client.py add-contact \
  --name "Sam Rivera" --email "sam@example.org" \
  --title "Head of Partnerships" --website "example.org" \
  --notes "Email reply, campaign 2026-12-psp-q1, asked for pricing" --apply
```

## Field mapping: sequencer lead to ChainBD contact

| Sequencer field (Smartlead lead) | ChainBD contact field | Notes |
|---|---|---|
| `first_name` + `last_name` | `displayName` | Required |
| `email` | `email` | Main dedup key |
| `company_name` | company record (`companyId`) | Find or create the company first |
| `website` / company domain | `website` | Use the bare domain |
| `title` (custom field) | `jobTitle` | |
| `linkedin_profile` | `linkedinUrl` | |
| custom field `telegram` | `username` | Only if the prospect gave it; strip the `@` |
| custom field `x_handle` | `twitterHandle` | Do not copy it into `username` |
| campaign ID | tag `campaign:<id>` | |
| segment | tag `segment:<name>` | |
| reply text (first 300 chars) and date | `notes` | Keep it short; the full thread stays in the sequencer |

Leave `telegramId` empty until the person exists in your Telegram dialogs. ChainBD fills the numeric ID when the chat exists.

## Dedup rules

Match in this order. Stop at the first match.

1. Email, exact, lower case.
2. Telegram username, exact, lower case, without `@`.
3. Full name plus company domain.

Rules:

- Never assume an X handle equals a Telegram username. People pick different names on each network, and the same name on Telegram can belong to someone else. Ask, or check that the profile links to the person.
- If two records match at step 3 only, flag both for a human. Do not merge by script.
- Search before every create. One person, one contact.

## Flow 2: event contact

You met someone at a conference or side event and they gave you their Telegram handle or scanned your QR code.

1. Within 24 hours, write down who they are, what you talked about, and one detail only they would know you heard.
2. Create the contact with `source:event` and `event:<name>-<yyyy-mm>`, for example `event:token-summit-2026-11`.
3. Send the first DM within 48 hours. Name the event and the topic. Write it yourself.

Example:

> Hi Sam, Jordan from Acme. Good to meet you at the payments panel on Tuesday. You asked how we settle in local currency for marketplaces. Here is the two-page overview. Happy to walk through it on a call next week if useful.

4. Create an opportunity at "Replied" only after they answer. Before that, the tag is enough.
5. One follow-up after 4 to 7 days if there is no reply. Then stop.

For a list of event contacts, a ChainBD campaign with one message and one follow-up can save time. Write the first line per person by hand. Contacts who did not give you their handle are not in this flow.

## Flow 3: warm intro in a shared group

A mutual contact writes "Sam, meet Jordan from Acme, you two should talk about payouts" in a group, or creates a new group for the intro.

1. Thank the introducer in the group within a few hours.
2. Reply to the person in the group or ask if they prefer a DM. Follow their choice.
3. Link the group to the company in ChainBD. If the group title follows "Acme <> Partner", the "My Company Name" setting links it for you.
4. Tag `source:intro` and add the introducer's name in `notes`.
5. Create the opportunity at "Replied" once the person answers.

## Pipeline stages for a B2B payments sale

| Stage | Entry | Typical evidence |
|---|---|---|
| Replied | A real person answered with interest | Reply text in notes |
| Meeting booked | Call on the calendar | Booking link with UTM tags ([A8](a8-reply-handling-and-attribution.md)) |
| Discovery done | Use case, volumes, corridors and decision maker known | Call notes |
| Technical review | API docs shared, sandbox keys issued, security questionnaire started | Shared group with their engineers |
| Commercials | Pricing sent: rates, minimums, settlement terms | Proposal |
| Legal | MSA, DPA, or partner agreement in review | Redlines |
| Live | Signed and first transaction processed | Go-live date |
| Closed lost | Reason recorded | Notes |

Move a deal forward only on evidence. "They seemed keen" is not evidence.

## Log every touch

Every touch gets a campaign tag, so the CRM is the call sheet:

| Touch | Where it is logged |
|---|---|
| Email sent and replied | Sequencer (full thread) plus `campaign:<id>` tag in ChainBD |
| Telegram message sent | ChainBD message log (automatic) |
| Call held | Opportunity notes, stage move |
| Event conversation | Contact notes, `event:` tag |
| Removal request | `do-not-contact` tag the same day, plus the sequencer block list |

Before any send, on any channel, check the live thread for that person. If they replied since your last check, do not send the queued message. The ChainBD queue's `preSendCheck: "no_reply_since"` does this for queued Telegram items.

## Handoff checklist

- [ ] Sequencer stops on reply
- [ ] Reply handler labels replies and alerts a person within minutes
- [ ] Contact created once, with email as the key
- [ ] Tags: `source:`, `campaign:`, `segment:` (and `event:` or `owner:` where relevant)
- [ ] Opportunity created at the right stage
- [ ] Telegram used only after the prospect agrees or shares a handle
- [ ] First Telegram message references the earlier conversation
- [ ] Removal requests tagged `do-not-contact` on both systems the same day

Next: [B5. Telegram outreach rules](b5-telegram-outreach-rules.md)
