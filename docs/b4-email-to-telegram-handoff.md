# B4. Email to Telegram handoff

Each warm lead gets one ChainBD contact with tags and a stage, and moves to Telegram only after a yes.

Add people from email replies, events and group intros, and log every touch.

## In this doc

- [Flow 1: email reply](#flow-1-positive-email-reply)
- [Dedup rules](#dedup-rules)
- [Flow 2: event](#flow-2-event-contact)
- [Flow 3: warm intro](#flow-3-warm-intro-in-a-shared-group)
- [Log every touch](#log-every-touch)

## The three entry flows

Many crypto, fintech and payments deals move from email to Telegram after the first reply.

| Flow | Trigger | First ChainBD stage | Permission to message comes from |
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

1. Turn on "stop on reply" for every campaign ([A5](a5-sequencer.md)).
2. The reply handler labels the reply ([A8](a8-reply-handling-and-attribution.md)). Only `positive`, `question` and `referral` replies go to ChainBD.
3. The rep answers by email first.
4. The handler creates or updates the contact with a `contacts` scope key.
5. It adds the tags `source:email`, `campaign:<campaign id>`, `segment:<segment>`.
6. It creates an opportunity at "Replied", or "Meeting booked" if the reply holds a booked time.
7. The rep offers Telegram in the email: "If Telegram is easier for you, my handle is @jordanlee."
8. When the prospect shares a handle or messages first, the rep sets the contact `username`. The first Telegram message names the email thread.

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

Leave `telegramId` empty. ChainBD fills it when the chat exists.

## Dedup rules

Match in this order and stop at the first match.

1. Email, exact, lower case.
2. Telegram username, exact, lower case, without `@`.
3. Full name plus company domain.

- Never assume that an X handle is the Telegram username. The same name on Telegram can belong to a different person. Ask, or check that the profile links to the person.
- If two records match only at step 3, flag both for a person. Do not merge by script.
- Search before every create.

## Flow 2: event contact

A person at a conference or side event gives you their Telegram handle or scans your QR code.

1. Within 24 hours, note who they are, what you talked about and one specific detail.
2. Create the contact with `source:event` and `event:<name>-<yyyy-mm>`, for example `event:token-summit-2026-11`.
3. Within 48 hours, send a hand-written first message that names the event and topic. [B5](b5-telegram-outreach-rules.md) has an example.
4. Create an opportunity at "Replied" only after they answer.
5. If there is no reply, send one follow-up after 4 to 7 days. Then stop.

For a list, use a ChainBD campaign with one message and one follow-up, and a hand-written first line per person. Leave out contacts who did not give you their handle.

## Flow 3: warm intro in a shared group

A mutual contact writes "Sam, meet Jordan from Acme, you two should talk about payouts" in a group, or in a new group.

1. Thank the introducer in the group within a few hours.
2. Reply in the group, or ask if they prefer a direct message.
3. Link the group to the company in ChainBD ("My Company Name" does this for "Acme <> Partner" titles).
4. Tag `source:intro` and put the introducer's name in `notes`.
5. Create the opportunity at "Replied" when the person answers.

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

Move a deal only on the evidence in the table.

## Log every touch

Add a campaign tag where one applies.

| Touch | Where it is logged |
|---|---|
| Email sent and replied | Sequencer (full thread) plus `campaign:<id>` tag in ChainBD |
| Telegram message sent | ChainBD message log (automatic) |
| Call held | Opportunity notes, stage move |
| Event conversation | Contact notes, `event:` tag |
| Removal request | `do-not-contact` tag the same day, plus the sequencer block list |

Before any send, check the live thread. If the person replied after your last check, do not send the queued message. For Telegram, `preSendCheck: "no_reply_since"` does this check.

## Handoff checklist

- [ ] Sequencer stops on reply; a person gets an alert within minutes
- [ ] One contact per person, with email as the key
- [ ] Tags `source:`, `campaign:`, `segment:` (plus `event:` or `owner:`)
- [ ] Opportunity at the right stage
- [ ] Telegram only after a yes or a shared handle
- [ ] Removal requests tagged `do-not-contact` in both systems the same day

Next: [B5. Telegram outreach rules](b5-telegram-outreach-rules.md)
