---
name: outreach-campaign
description: Run a Telegram outreach campaign through ChainBD (formerly ChainRM) for people who know you or asked to hear from you: build the list from tags, drop do-not-contact, check each live thread, draft a personal first line per person, queue drafts for human approval, one follow-up, log every touch. Use for "Telegram campaign", "DM follow-ups", "message event contacts", "ChainBD campaign", "partner outreach on Telegram".
---

# Outreach campaign (ChainBD and Telegram)

Queue personal Telegram messages for people with a real relationship to the team, and let a person approve each send
in the ChainBD app. Rules: `docs/b5-telegram-outreach-rules.md`. API: `docs/b3-api.md`.

## When to Use
- Follow-ups to event contacts who gave you their handle.
- Moving an email reply to Telegram after the person agreed.
- Updates to existing customers, partners or a warm list built from shared groups where the topic fits.
Do not use it for cold lists of strangers, scraped group members or bought lists.

## Quick Reference
| Item | Value |
|---|---|
| API base | `https://app.trychainrm.com/api`, header `Authorization: Bearer $CHAINRM_API_KEY` |
| Key scope for this skill | the smallest scope that can queue (create a dedicated key; never admin) |
| Client | `python3 reference/chainrm_client.py` (writes need `--apply`) |
| Agent send path | `queue` only (`POST /outreach/queue`); a person approves in the app |
| Volume | about 10 to 20 new conversations a day per person, far under the product caps |
| Cadence | message on day 0, one follow-up on day 4 to 7, then stop |
| Tags | `campaign:<name>-<yyyy-mm>`, `source:<email|event|intro>`, `do-not-contact` |
| Product limits | 45 to 90 s between campaign sends; 30 sends a minute; 1 message per chat per 30 s; 60 API writes a minute |

## Procedure
1. Load the env and confirm the key: `python3 reference/chainrm_client.py whoami`. Expected: the scopes you chose.
2. Read today's budget: `python3 reference/chainrm_client.py settings`. Note `rateLimit.remaining`.
3. Build the list: `python3 reference/chainrm_client.py contacts --all --json`, keep contacts with the campaign's
   source tag, drop every contact tagged `do-not-contact`, and drop anyone messaged by the team in the last 14 days.
4. For each person, read the live thread in the app (or `GET /messages/<peerId>`). Skip anyone who already replied,
   asked to stop, or is in a conversation with a teammate.
5. Draft one message per person: a first line that refers to the real context (the event, the email reply, the
   shared project), one concrete fact or number, one short question. Under 4096 characters; aim for 3 lines.
6. Show the owner the list and every draft. Stop and ask. Remove anyone the owner removes.
7. Queue the approved drafts: `python3 reference/chainrm_client.py queue --recipient <username> --body "<text>" --apply`.
   Telegram items carry the `no_reply_since` check, so a send is cancelled if the person replies first.
8. A person approves the queue in the ChainBD app. The agent never approves (the approve endpoint returns 403 for any API key).
9. Tag every contact with the campaign tag: `chainrm_client.py tag --telegram-id <id> --tag-id <tag> --apply`.
10. Day 4 to 7: one follow-up only to people with no reply, through the same queue. Then stop.
11. On any "stop", "remove me" or similar: add `do-not-contact` the same day and cancel their queued items.

## Pitfalls
- An X or GitHub handle is not proof of a Telegram username. Confirm it from the person or a shared chat.
- Check the live thread, not a saved log: a teammate may have replied by hand an hour ago.
- Messages to group chats need their own draft and the owner's approval per chat.
- `PUT /contacts/<telegramId>/tags` replaces the whole tag set. The client sends existing tags plus the new one.
- Contacts pages use `page=`, not offset. Email is not a server-side search field; the client filters locally.
- If sends start failing, check the account with @SpamBot and stop new outreach until it is clear.

## Verification
- Every queued item maps to one approved draft; `GET /outreach/pending` count matches the approved list.
- Every contact in the campaign carries the campaign tag; nobody tagged `do-not-contact` was queued.
- Replies are counted per campaign in `chainrm_client.py campaigns` and recorded in the weekly report.
