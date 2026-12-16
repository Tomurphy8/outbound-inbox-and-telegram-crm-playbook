# A8. Reply handling and attribution

A positive reply that waits a day often goes cold. A removal request that gets a follow-up becomes a spam complaint. This doc sets how replies are labelled, who acts on each label, how a hot reply reaches a person within minutes, and how every meeting traces back to the campaign and version that produced it.

## Reply labels

Every reply gets exactly one label. A classifier proposes it; a person can change it.

| Label | Example | Action | Owner | Speed |
|---|---|---|---|---|
| Positive | "Yes, send it over" / "Let's talk next week" | Answer, deliver the offer, propose times; create the CRM contact and deal | Sender (a person) | Under 30 minutes in working hours |
| Referral | "Talk to Casey, she runs payouts" | Thank them; email the referred person by hand, naming the referrer; log both | Sender | Same day |
| Question | "What does it cost?" / "Do you support SEPA?" | Answer the question in 2 to 4 lines, then one ask | Sender, or an agent draft a person approves | Same day |
| Not now | "Try me in Q2" | Thank them; set a dated follow-up task; remove from the sequence | Sender | Same day |
| Negative | "Not interested" | No reply needed, or one line of thanks; stop all sequences for the person | Automation | At once |
| Removal request | "Remove me", "unsubscribe", "stop emailing" | Add to the global block list (address, and domain if they ask for the company); no further mail from any campaign | Automation, checked by a person | At once |
| Out-of-office | Auto-reply with a return date | Keep in the sequence or resume after the return date; never counts as a reply in metrics | Automation | At once |
| Auto-reply or bounce | "This mailbox is not monitored", delivery failure | Mark invalid; remove; count toward bounce rate | Automation | At once |
| Wrong person | "I don't handle this" | Ask once who does; if they name someone, treat as referral | Sender | Same day |
| Unclear | One word, a question mark, a forwarded thread | A person reads and relabels | Sender | Same day |
| Fact dispute | "We don't operate in that market" | Thank them; correct the data source; check the segment for the same error | Campaign owner | Same day |
| Vendor pitch | They pitch you back | Archive; no meeting unless you want it | Sender | When convenient |

Rules:

1. Run a rules-first pass before any model: any reply matching removal words (`remove`, `unsubscribe`, `stop`, `opt out`, `take me off`, `do not contact`) is a removal request, whatever else it says. A model never gets the chance to call it "positive".
2. Removal requests go global. Block the address in every campaign, in the sequencer's global block list, and tag the contact `do-not-contact` in the CRM. Never start a new sequence or a Telegram message to that person.
3. Out-of-office and auto-replies never count as replies in reply-rate metrics. They do count in the placement gauge ([A6](a6-deliverability-monitoring.md)).
4. A human answers every positive reply and every question. An agent may draft; a person sends.

## Routing hot replies within minutes

Target (a recommendation, not a measured result): first human response to a positive reply in under 30 minutes during working hours.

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

Build it like this:

1. Webhook. In the sequencer, register a reply webhook (Smartlead: Settings > Webhooks, event `EMAIL_REPLY`) pointing to an HTTPS endpoint on a small server. Verify a shared secret on every call.
2. Fallback poll. A job every 30 seconds to 5 minutes reads recent replies from the sequencer API. A "claim" record per reply (reply ID plus a timestamp in a small database or file) makes sure only one of the two paths acts on a reply.
3. Rules pass. Removal words first, then out-of-office patterns (`out of office`, `on leave`, `back on`), then bounce patterns.
4. Classifier. A small, cheap model labels the rest and writes a one-line summary (12 words max). Give it the label list above and ask for JSON only. If the model fails or times out, label "unclear" and notify a person.
5. Ping. Send a message to the sender's Telegram (through your own bot to your own chat) or a Slack channel:

   | Light | Meaning | Labels |
   |---|---|---|
   | Green | An agent can draft; a person approves | Question with a known answer, out-of-office follow-up |
   | Orange | A person checks the label | Unclear, wrong person, fact dispute |
   | Red | A person answers now | Positive, referral |

   Example ping text: `RED Positive reply: Sam Rivera, Head of Payments Ops at Example Org. "Yes, send the review." Campaign payments-ops heads 2027-01, version B, step 1.`
6. Quiet hours. Outside working hours, queue pings and send a digest at the start of the day, except red pings, which go out at once if the sender wants them.
7. Log. Write every reply, label, summary and action to the CRM timeline.

## Channel upgrade

Email starts the conversation. Close it on the channel the buyer prefers.

1. Positive reply: offer two specific times for a call, or a booking link (tagged, see below) in the reply.
2. If the buyer works in crypto, fintech or a market where Telegram is the default work chat, offer Telegram: "Happy to move this to Telegram if that's easier, I'm @jordanlee." Only move when they agree. See [B4](b4-email-to-telegram-handoff.md).
3. Within 24 hours of the meeting being booked, the contact, the company and a deal exist in the CRM.

## Attribution: which campaign produced the meeting

### UTM tags on booking links

Every booking link in a reply or in step 2 or 3 carries tags:

```text
https://cal.example.com/jordan/intro?utm_source=email&utm_medium=cold&utm_campaign=<campaign id>&utm_content=<version>
```

| Tag | Value | Example |
|---|---|---|
| `utm_source` | `email` (or `telegram` for the Telegram channel) | `email` |
| `utm_medium` | `cold` (sequenced) or `reply` (sent by hand in a thread) | `cold` |
| `utm_campaign` | The sequencer's campaign ID | `1234567` |
| `utm_content` | The version label | `B` |
| `utm_term` | Packed click IDs, when they exist (below) | |

Rules for values: letters, digits, `.`, `_`, `~`, `-`; no `@`, no spaces, no personal data, 100 characters or less.

### Click IDs from paid ads

If the same funnel also gets paid traffic, keep ad click IDs with the record so the ad network can learn from real meetings:

| Key | Network |
|---|---|
| `gclid` | Google Ads |
| `gbraid`, `wbraid` | Google Ads (iOS app and web-to-app traffic) |
| `msclkid` | Microsoft Advertising |

How:

1. On your site, read the keys from the landing URL and add them to every same-site link and the booking link. Keep them in memory for the page only. Write no cookies and no local storage, so no consent banner is needed for this step.
2. Calendly stores only `utm_campaign`, `utm_source`, `utm_medium`, `utm_content` and `utm_term` on a booking. A raw `gclid` parameter does not reach its API. Pack the click IDs into `utm_term`: `gclid:XXXX|msclkid:YYYY|src:google|cmp:123` (click IDs first, whole pairs only, 250 characters max).
3. On the server, unpack `utm_term` when the booking webhook arrives and store the click IDs on the CRM record. Never store them next to email addresses in files you send anywhere.
4. Upload only qualified outcomes (meeting held, deal created) to the ad network as offline conversions, keyed on the click ID. Never upload page views or form starts.

### CRM sync

When a reply is labelled positive or referral:

1. Create or update the contact in ChainBD: name, email, company, title, and the Telegram username if they gave one.
2. Tag it with the source: `src:email`, `campaign:<id>`, `version:<label>`, and the segment.
3. Create a deal (opportunity) at the first pipeline stage ("Discovery" or your equivalent) with the expected value if known.
4. Attach the reply summary as a note.

The full flow, the tag scheme and the stage list are in [B4](b4-email-to-telegram-handoff.md). The reference client does the API calls with a dry run by default:

```bash
python3 reference/chainrm_client.py add-contact --name "Sam Rivera" \
  --email sam@example.org --title "Head of Payments Ops"
```

## Metrics

Report per campaign, per version and per segment, weekly. Use people (unique leads), not emails, as the base.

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
2. Split results by recipient mail host (Google, Microsoft, security gateway), because placement differs ([A3](a3-inboxes.md)).
3. Count meetings held, not booked. No-shows are a separate number.
4. Keep finished leads in your own archive before you delete them from the sequencer, or these numbers lose their history.

## Checklist

- [ ] Label list set in the classifier, with removal words caught by rules first
- [ ] Reply webhook plus a fallback poll, with a claim record so each reply is handled once
- [ ] Red, orange and green pings reach a person's phone
- [ ] Removal requests block the person everywhere, including the CRM and Telegram
- [ ] Booking links carry `utm_source`, `utm_medium`, `utm_campaign`, `utm_content`
- [ ] Click IDs packed into `utm_term` and stored server side; no cookies
- [ ] Positive replies create a contact, tags and a deal in ChainBD within 24 hours
- [ ] Weekly metrics per campaign, version and segment, on people reached

Next: [B1. What ChainBD is](b1-what-chainrm-is.md)
