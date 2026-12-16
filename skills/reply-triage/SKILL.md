---
name: reply-triage
description: Label every cold email reply, send hot replies to a person within minutes, apply removal requests the same day, and sync positive replies into ChainBD.
---

# Reply triage

No interested reader waits, and no one who asked to stop gets another email.

Give every reply one label, one owner and one next action, and send hot replies to a person within minutes.

Detail: `docs/a8-reply-handling-and-attribution.md` and `docs/b4-email-to-telegram-handoff.md`.

## When to Use
- The reply webhook or the 5-minute poll finds new replies.
- A person asks "what came in today?"
- A removal request arrives on any channel.
- Trigger phrases: "triage replies", "new replies", "who replied", "positive reply", "unsubscribe request", "move this lead to the CRM", "reply inbox".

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

Targets: a red reply reaches a person within 5 minutes. A person answers within 30 minutes in working hours.

## Procedure
1. Get the new replies (webhook or sequencer API). Skip reply IDs already marked handled.
2. Apply the rules before the model. Removal words ("unsubscribe", "remove me", "stop emailing", "not interested, remove")
   give "removal request". Bounce and auto-reply headers give "auto-reply or bounce".
3. Give each other reply one label and a one-line summary. If unsure, use "unclear".
4. For red and orange replies, alert the team channel: light, name, company, label, summary, thread link.
5. Draft an answer for each red reply. Do not send it; a person sends.
6. For a removal request, add the address and domain to the sequencer block list.
7. Tag the ChainBD contact `do-not-contact` (create it with a note if needed). Cancel queued Telegram items. Log it.
8. For positive, question and referral replies, find or create the ChainBD contact
   (`chainrm_client.py contacts --search <email>`, then `add-contact ... --apply`).
9. Add the tags `source:email`, `campaign:<id>` and `segment:<name>`. Create an opportunity at the first stage.
10. If the person agrees to move to Telegram, record their username as given. Pass the thread to `outreach-campaign`.
11. Write the daily summary: counts per label per campaign, open red items, removals applied.

## Pitfalls
- A removal request never gets a sales answer, sample or follow-up. That is why the rules run first.
- An out-of-office reply shows delivery and no interest. Keep it out of reply-rate numbers.
- Polling and a webhook can both see one reply. Claim each reply ID once.
- Never guess a Telegram username from an email address or X handle.
- Draft answers use only facts from approved sources: no invented clients, prices or results.

## Verification
- Each reply today has one label and a handled ID.
- Each removal request is blocked in the sequencer and tagged `do-not-contact` the same day.
- Every positive reply has a ChainBD contact, tags and an opportunity. The alert log shows its time to a person.
