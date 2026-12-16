---
name: outreach-campaign
description: Run a Telegram outreach campaign through ChainBD (formerly ChainRM) for people who know you or asked to hear from you, with a person approving every message.
---

# Outreach campaign (ChainBD and Telegram)

People who know you get a personal message at the right time, and your Telegram account stays in good standing.

Queue the messages through the ChainBD API, and let a person approve each send in the ChainBD app.

Rules: `docs/b5-telegram-outreach-rules.md`. API: `docs/b3-api.md`.

## When to Use
- Follow-ups to event contacts who gave you their handle.
- Moving an email reply to Telegram after the person agreed.
- Updates to customers, partners, or a warm list from shared groups where the topic fits.
- Trigger phrases: "Telegram campaign", "DM follow-ups", "message event contacts", "ChainBD campaign", "partner outreach on Telegram".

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
1. Load the env and check the key: `python3 reference/chainrm_client.py whoami`. Expected: the scopes you chose.
2. Read today's budget: `python3 reference/chainrm_client.py settings`. Note `rateLimit.remaining`.
3. Get the contacts: `python3 reference/chainrm_client.py contacts --all --json`.
4. Keep the campaign's source tag. Drop `do-not-contact` and anyone the team messaged in the last 14 days.
5. Read each live thread in the app (or `GET /messages/<peerId>`). Skip people who replied, asked to stop, or talk with a teammate.
6. Draft one message per person: a first line on the real context (event, email reply, shared project), one fact, one short question.
7. Keep each draft under 4096 characters. Aim for 3 lines.
8. Show the owner the list and every draft. Stop and ask. Remove each person the owner removes.
9. Queue the approved drafts: `python3 reference/chainrm_client.py queue --recipient <username> --body "<text>" --apply`.
   The `no_reply_since` check cancels a send if the person replies first.
10. A person approves the queue in the ChainBD app. The approve endpoint returns 403 for any API key.
11. Tag every contact with the campaign tag: `chainrm_client.py tag --telegram-id <id> --tag-id <tag> --apply`.
12. On day 4 to 7 after the first message, queue one follow-up to people with no reply. Then stop.
13. On "stop", "remove me" or any removal request, add `do-not-contact` the same day and cancel their queued items.

## Pitfalls
- An X or GitHub handle does not prove a Telegram username. Get it from the person or a shared chat.
- Check the live thread. A teammate may have replied by hand an hour ago.
- A message to a group chat needs its own draft and the owner's approval.
- `PUT /contacts/<telegramId>/tags` replaces the whole tag set. The client sends the existing tags plus the new one.
- Contacts pages use `page=`, not offset. The server cannot search by email, so the client filters locally.
- If sends fail, check the account with @SpamBot. Stop new outreach until it is clear.

## Verification
- The `GET /outreach/pending` count matches the approved drafts.
- Every campaign contact has the campaign tag. The queue holds nobody tagged `do-not-contact`.
- The weekly report records the replies per campaign from `chainrm_client.py campaigns`.
