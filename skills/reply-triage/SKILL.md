---
name: reply-triage
description: Label every cold email reply, route hot replies to a person within minutes, draft answers for review, apply removal requests everywhere the same day, and sync positive replies into ChainBD with tags and a pipeline stage. Use for "triage replies", "new replies", "who replied", "positive reply", "unsubscribe request", "move this lead to the CRM", "reply inbox".
---

# Reply triage

Give every reply one label, one owner and one next action. Send hot replies to a person within minutes. Detail:
`docs/a8-reply-handling-and-attribution.md` and `docs/b4-email-to-telegram-handoff.md`.

## When to Use
- The reply webhook or the 5-minute poll finds new replies.
- A person asks "what came in today?"
- A removal request arrives on any channel.

## Quick Reference
| Label | Light | Action | Owner |
|---|---|---|---|
| positive | red | person answers now; offer times; create CRM contact and opportunity | sales lead |
| question | red | person answers with facts; draft offered | sales lead |
| referral | red | thank them; contact the referred person with the referral named | sales lead |
| not now | orange | note the timing; set a task for that date; no sequence | agent drafts, person checks |
| negative | green | stop the sequence; no answer needed | agent |
| removal request | green | block in the sequencer, tag `do-not-contact` in ChainBD, same day | agent, logged |
| out-of-office | green | note the return date; let the sequence continue or pause until then | agent |
| auto-reply or bounce | green | mark invalid; remove from all campaigns | agent |
| wrong person | orange | ask for the right person once; update the contact | agent drafts, person checks |
| fact dispute | red | person reads it; never auto-answer | sales lead |
| vendor pitch | green | archive | agent |
| unclear | orange | person reads it | sales lead |

Targets: a red reply reaches a person within 5 minutes of arrival; first human answer within 30 minutes in working hours.

## Procedure
1. Fetch new replies (webhook payload or sequencer API). Skip any reply already marked handled (store its ID).
2. Rules first: removal words ("unsubscribe", "remove me", "stop emailing", "not interested, remove") give
   "removal request" without a model. Bounce and auto-reply headers give "auto-reply or bounce".
3. Classify the rest into one label with a one-line summary. When unsure, use "unclear".
4. Red and orange: send an alert to the team channel with the light, name, company, label, summary and a link to the
   thread. Draft an answer for red replies but never send it; a person sends.
5. Removal requests: add the address and domain to the sequencer block list, tag the ChainBD contact
   `do-not-contact` (create the contact if needed, with a note), and cancel queued Telegram items. Log it.
6. Positive, question and referral: find or create the ChainBD contact
   (`chainrm_client.py contacts --search <email>`, then `add-contact ... --apply`), add tags `source:email`,
   `campaign:<id>`, `segment:<name>`, and create an opportunity at the first stage.
7. If the person offers Telegram or agrees to move there, record their username as they gave it and hand the
   thread to the `outreach-campaign` skill.
8. Write the day's summary: counts per label per campaign, open red items, and removals applied.

## Pitfalls
- A removal request must never get a sales answer, a sample or a follow-up. Rules run before the model for this reason.
- Out-of-office replies count as delivery signals, not as interest. Keep them out of reply-rate numbers.
- Polling and a webhook can both see one reply. Claim each reply ID once so it is handled once.
- Do not guess a Telegram username from an email address or an X handle.
- Draft answers must use only facts from approved sources; no invented clients, prices or results.

## Verification
- Every reply of the day has exactly one label and a handled ID.
- Every removal request appears in the sequencer block list and as a `do-not-contact` tag the same day.
- Every positive reply has a ChainBD contact with tags and an opportunity; the alert log shows its time to a person.
