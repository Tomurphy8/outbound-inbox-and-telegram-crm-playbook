# A8. Reply handling and attribution

Positive replies get a person's answer within 30 minutes, and removal requests stop all mail at once.

Label each reply, send hot replies to a person's phone, and tag every booking link with its campaign.

In this doc:

- [Reply labels](#reply-labels)
- [Routing hot replies within minutes](#routing-hot-replies-within-minutes)
- [Channel upgrade](#channel-upgrade)
- [Attribution: which campaign produced the meeting](#attribution-which-campaign-produced-the-meeting)
- [Metrics](#metrics)

## Reply labels

Every reply gets one label. A classifier proposes it and a person can change it.

| Label | Example | Action | Owner | Speed |
|---|---|---|---|---|
| Positive | "Yes, send it over" | Answer, deliver the offer, propose times. Create the CRM contact and deal. | Sender (a person) | Under 30 minutes in working hours |
| Referral | "Talk to Casey, she runs payouts" | Thank them; email Casey by hand and name the referrer | Sender | Same day |
| Question | "Do you support SEPA?" | Answer in 2 to 4 lines, then one ask | Sender, or an agent draft a person approves | Same day |
| Not now | "Try me in Q2" | Thank them; set a dated task; remove from the sequence | Sender | Same day |
| Negative | "Not interested" | Stop all sequences for the person | Automation | At once |
| Removal request | "Remove me", "unsubscribe", "stop emailing" | Add the address to the global block list. Add the domain if they ask for the company. | Automation, checked by a person | At once |
| Out-of-office | Auto-reply with a return date | Keep in the sequence or resume after the return date | Automation | At once |
| Auto-reply or bounce | "This mailbox is not monitored", delivery failure | Mark invalid; remove; count toward bounce rate | Automation | At once |
| Wrong person | "I don't handle this" | Ask once who does; treat a name as a referral | Sender | Same day |
| Unclear | One word, a question mark, a forwarded thread | A person reads and relabels | Sender | Same day |
| Fact dispute | "We don't operate in that market" | Thank them; fix the data source and the segment | Campaign owner | Same day |
| Vendor pitch | They pitch you back | Archive | Sender | When convenient |

Rules:

1. Run a rules pass before any model. A reply with a removal word is a removal request, whatever else it says: `remove`, `unsubscribe`, `stop`, `opt out`, `take me off`, `do not contact`.
2. Block a removal request in every campaign and the global block list, and tag the contact `do-not-contact` in the CRM. Never message that person again, on email or Telegram. A follow-up after a removal request often turns into a spam complaint.
3. Out-of-office and auto-replies do not count in reply rates. They count in the placement gauge ([A6](a6-deliverability-monitoring.md)).
4. A person sends every answer to a positive reply or question. An agent can draft it.

## Routing hot replies within minutes

A positive reply that waits a day often goes cold. The 30-minute target is a recommendation with no measured result behind it.

```mermaid
flowchart LR
  A[Prospect replies] --> B[Sequencer master inbox]
  B -- reply webhook --> C[Small server: reply handler]
  B -. 30-second poll as fallback .-> C
  C --> D{Rules pass:<br/>removal words?}
  D -- yes --> E[Global block list + CRM do-not-contact]
  D -- no --> F[Classifier: label + one-line summary]
  F --> G[Ping to Telegram or Slack<br/>green / orange / red]
  G --> H[Person answers from the master inbox]
  F --> I[CRM: contact, tag, deal]
```

1. Webhook. Point a reply webhook (Smartlead: Settings > Webhooks, event `EMAIL_REPLY`) to an HTTPS endpoint on a small server. Verify a shared secret on every call.
2. Fallback poll. Read recent replies from the API every 30 seconds to 5 minutes. A "claim" record per reply (reply ID plus timestamp) lets only one path act on it.
3. Rules pass. Removal words first, then out-of-office patterns (`out of office`, `on leave`, `back on`), then bounce patterns.
4. Classifier. A small, cheap model returns the label and a summary of 12 words max, as JSON. On a failure or timeout, label the reply "unclear" and alert a person.
5. Ping. Alert the sender through your own Telegram bot or a Slack channel:

   | Light | Meaning | Labels |
   |---|---|---|
   | Green | An agent can draft; a person approves | Question with a known answer, out-of-office follow-up |
   | Orange | A person checks the label | Unclear, wrong person, fact dispute |
   | Red | A person answers now | Positive, referral |

   Example ping text: `RED Positive reply: Sam Rivera, Head of Payments Ops at Example Org. "Yes, send the review." Campaign payments-ops heads 2027-01, version B, step 1.`
6. Quiet hours. Queue pings for a morning digest, and send red pings at once if the sender wants them.
7. Log every reply, label and action to the CRM timeline.

## Channel upgrade

1. Offer two specific times for a call, or a tagged booking link.
2. Offer Telegram where it is the default work chat, as in crypto and fintech. Example: "Happy to move this to Telegram if that's easier, I'm @jordanlee." Move only when they agree ([B4](b4-email-to-telegram-handoff.md)).
3. Create the contact, the company and a deal in the CRM within 24 hours of the booking.

## Attribution: which campaign produced the meeting

### UTM tags on booking links

Tag every booking link:

```text
https://cal.example.com/jordan/intro?utm_source=email&utm_medium=cold&utm_campaign=<campaign id>&utm_content=<version>
```

| Tag | Value | Example |
|---|---|---|
| `utm_source` | `email` or `telegram` | `email` |
| `utm_medium` | `cold` (sequenced) or `reply` (sent by hand in a thread) | `cold` |
| `utm_campaign` | The sequencer's campaign ID | `1234567` |
| `utm_content` | The version label | `B` |
| `utm_term` | Packed click IDs, when they exist (below) | |

Rules for values: letters, digits, `.`, `_`, `~`, `-`; no `@`, no spaces, no personal data, 100 characters or less.

### Click IDs from paid ads

If the funnel also gets paid traffic, keep ad click IDs with the record, so the ad network learns from real meetings:

| Key | Network |
|---|---|
| `gclid` | Google Ads |
| `gbraid`, `wbraid` | Google Ads (iOS app and web-to-app traffic) |
| `msclkid` | Microsoft Advertising |

1. On your site, copy the keys from the landing URL to every same-site link and the booking link. Keep them in page memory only, with no cookies or local storage, so no consent banner is needed.
2. Calendly keeps only the five `utm_` fields (`utm_campaign`, `utm_source`, `utm_medium`, `utm_content`, `utm_term`), so a raw `gclid` is lost. Pack the click IDs into `utm_term`: `gclid:XXXX|msclkid:YYYY|src:google|cmp:123`. Put click IDs first, use whole pairs only, 250 characters max.
3. On the booking webhook, unpack `utm_term` and store the click IDs on the CRM record. Never put them next to email addresses in files you send.
4. Upload only qualified outcomes (meeting held, deal created) to the ad network as offline conversions, keyed on the click ID. Never upload page views or form starts.

### CRM sync

For a positive or referral reply:

1. Create or update the ChainBD contact: name, email, company, title and any Telegram username.
2. Tag it `src:email`, `campaign:<id>`, `version:<label>` and the segment.
3. Create a deal at the first pipeline stage ("Discovery" or your equivalent), with the expected value if known.
4. Attach the reply summary as a note.

[B4](b4-email-to-telegram-handoff.md) has the full flow and tag scheme. The reference client runs dry by default:

```bash
python3 reference/chainrm_client.py add-contact --name "Sam Rivera" \
  --email sam@example.org --title "Head of Payments Ops"
```

## Metrics

Report weekly per campaign, version and segment. Use people (unique leads) as the base, not emails.

| Metric | Definition | Use |
|---|---|---|
| People reached | Leads who received step 1 and did not bounce | Base for every rate |
| Human replies | Replies minus out-of-office, auto-replies and bounces | Engagement |
| Human reply rate | Human replies / people reached | Compare segments and domains |
| Positive replies | Labels positive and referral | Interest |
| People per positive reply | People reached / positive replies | Main copy metric; under 500 is good |
| Meetings held | Calls that happened (not booked) | Outcome |
| People per meeting held | People reached / meetings held | Cost math |
| Removal rate | Removal requests / people reached | Kill switch at 0.5% |
| Bounce rate | Hard bounces / emails sent | Kill switch at 2% to 3% |
| Cost per meeting held | Month's infrastructure and data cost / meetings held | Budget |

Rules:

1. Judge a version at about 1,000 people reached.
2. Split results by recipient mail host: Google, Microsoft, security gateway ([A3](a3-inboxes.md)).
3. Count no-shows as a separate number.
4. Archive finished leads before you delete them from the sequencer, or the numbers lose their history.

## Checklist

- [ ] Removal words caught by rules before the classifier
- [ ] Reply webhook plus fallback poll, with a claim record
- [ ] Red, orange and green pings reach a person's phone
- [ ] Removal requests block the person everywhere, CRM and Telegram too
- [ ] Booking links tagged; click IDs in `utm_term`, no cookies
- [ ] Positive replies in ChainBD within 24 hours
- [ ] Weekly metrics on people reached

Next: [B1. What ChainBD is](b1-what-chainrm-is.md)
