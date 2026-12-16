# B3. ChainBD API reference

This section covers the public endpoints a GTM stack needs. Every example uses placeholder data. Run read calls freely. Run write calls only after you read [B5](b5-telegram-outreach-rules.md).

## Basics

| Item | Value |
|---|---|
| Base URL | `https://app.trychainrm.com/api` |
| Auth header | `Authorization: Bearer $CHAINRM_API_KEY` |
| Key format | `crm_` followed by 48 hex characters, shown once at creation |
| Body format | JSON, `Content-Type: application/json` |
| Capability map | `GET /agent/manifest` (machine-readable list of tools) |
| MCP endpoint | `https://app.trychainrm.com/mcp` (same key as Bearer token) |

Set the env var once per shell:

```bash
set -a; . ~/.config/outbound-playbook/env; set +a
export API=https://app.trychainrm.com/api
```

### Status codes

| Code | Meaning | What to do |
|---|---|---|
| 200, 201 | OK | |
| 400 | Bad input (`TEXT_EMPTY`, `TEXT_TOO_LONG`, missing field) | Fix the body |
| 401 | Key missing, wrong or revoked; or Telegram session missing | Check the key; reconnect Telegram in the app |
| 403 | Scope missing, plan limit (`upgradeRequired: true`), or `HUMAN_APPROVAL_REQUIRED` | Use a key with the scope; upgrade; or let a human approve |
| 404 | Not found (`DIALOG_NOT_FOUND`) | Check the ID |
| 429 | Rate limited (`RATE_LIMITED`) | Wait the `Retry-After` seconds, then retry once |
| 500 | Server or Telegram error (`SEND_FAILED`) | Do not retry a send blindly; check the chat in Telegram first |

### Rate limits

| Limit | Value |
|---|---|
| All API requests | 200 a minute per IP |
| API key writes | 60 a minute |
| `POST /messages/send` | 30 a minute per user |
| Same dialog | 1 message per 30 seconds |
| Campaign pacing | 45 to 90 seconds between sends |
| Daily Telegram sends | 20 to 30 (new), 50 to 100 (1 to 3 months), 100 to 200 (3+ months), or your lower cap |

Handle 429 like this:

```python
import time, urllib.error

def call_with_retry(fn):
    try:
        return fn()
    except urllib.error.HTTPError as e:
        if e.code != 429:
            raise
        wait = int(e.headers.get("Retry-After", "60"))
        time.sleep(wait)
        return fn()   # one retry only; a second 429 stops the run
```

Never loop on 429 for sends. A second 429 means you are sending too fast. Stop and lower the pace.

## Preflight

### GET /agent/whoami
Returns the key's scopes, the plan and the limits. Run it before any job.

```bash
curl -s "$API/agent/whoami" -H "Authorization: Bearer $CHAINRM_API_KEY"
```

```json
{ "scopes": "contacts", "plan": "pro", "limits": { "dailyMessages": 20 } }
```

### GET /settings
Your settings and the live send budget for today. Scope: any.

```bash
curl -s "$API/settings" -H "Authorization: Bearer $CHAINRM_API_KEY"
```

```json
{
  "settings": { "myCompanyName": "Acme" },
  "rateLimit": {
    "canSend": true, "remaining": 12, "limit": 20, "category": "new",
    "limits": { "new": { "min": 20, "max": 30 }, "established": { "min": 50, "max": 100 }, "trusted": { "min": 100, "max": 200 } }
  }
}
```

Read `rateLimit.remaining` before any send job. If it is 0, stop.

## Dialogs and folders

### GET /dialogs
Recent Telegram chats. Query: `limit` (default 1000, max 5000). Scope: any.

```bash
curl -s "$API/dialogs?limit=200" -H "Authorization: Bearer $CHAINRM_API_KEY"
```

```json
{
  "dialogs": [
    {
      "id": "100200300",
      "title": "Acme <> Partner",
      "unreadCount": 2,
      "lastMessage": { "text": "Can you send the pricing sheet?", "date": 1765880000 },
      "isUser": false, "isGroup": true, "isChannel": false
    }
  ]
}
```

Use: find unreplied chats (`unreadCount > 0`), find the dialog ID to reply in, build a daily "chats waiting on you" list.

### GET /dialogs/folders
Your Telegram folders and the chat IDs in each. Scope: any.

```bash
curl -s "$API/dialogs/folders" -H "Authorization: Bearer $CHAINRM_API_KEY"
```

```json
{ "folders": [ { "id": 2, "title": "Partners", "includePeers": ["100200300", "100200301"], "emoticon": null } ] }
```

Note: group and channel IDs can appear with or without a `-100` prefix in different tools. Normalize IDs (strip a leading `-100` or `-`) before you compare them.

## Contacts and tags

### GET /contacts/crm
CRM contacts with their tags. Query: `page` (from 1), `limit` (default 50, max 10000), `search` (name, username, phone), `tagIds` (comma-separated). Scope: any.

Pagination uses `page`. An `offset` parameter is ignored.

```bash
curl -s "$API/contacts/crm?page=1&limit=100&search=rivera" \
  -H "Authorization: Bearer $CHAINRM_API_KEY"
```

```json
{
  "contacts": [
    {
      "id": "c_123",
      "displayName": "Sam Rivera",
      "telegramId": "555000111",
      "username": "samrivera",
      "email": "sam@example.org",
      "twitterHandle": null,
      "linkedinUrl": null,
      "jobTitle": "Head of Partnerships",
      "website": "example.org",
      "companyId": "co_456",
      "sourceChatId": "100200300",
      "tags": [ { "id": "t_1", "name": "source:email" } ]
    }
  ],
  "pagination": { "page": 1, "limit": 100, "total": 1, "totalPages": 1, "hasMore": false }
}
```

Loop over pages until `hasMore` is false.

### POST /contacts/crm
Create a contact. Scope: contacts or write. Only `displayName` is required.

```bash
curl -s -X POST "$API/contacts/crm" \
  -H "Authorization: Bearer $CHAINRM_API_KEY" -H "Content-Type: application/json" \
  -d '{
    "displayName": "Sam Rivera",
    "email": "sam@example.org",
    "jobTitle": "Head of Partnerships",
    "website": "example.org",
    "username": "samrivera",
    "notes": "Replied to email campaign 2026-12-psp-q1, asked for pricing."
  }'
```

```json
{ "contact": { "id": "c_123", "displayName": "Sam Rivera", "email": "sam@example.org" } }
```

Search first (`GET /contacts/crm?search=`) to avoid duplicates. See the dedup rules in [B4](b4-email-to-telegram-handoff.md).

### GET /tags and POST /tags

```bash
curl -s "$API/tags" -H "Authorization: Bearer $CHAINRM_API_KEY"

curl -s -X POST "$API/tags" \
  -H "Authorization: Bearer $CHAINRM_API_KEY" -H "Content-Type: application/json" \
  -d '{ "name": "source:email", "color": "#2563eb" }'
```

```json
{ "tags": [ { "id": "t_1", "name": "source:email", "color": "#2563eb" } ] }
```

### PUT /contacts/:telegramId/tags
Set a contact's tags. The path parameter is the contact's Telegram ID. Scope: contacts or write.

This call replaces the whole tag set. Send the full list, old tags included, or the old tags are lost.

```bash
curl -s -X PUT "$API/contacts/555000111/tags" \
  -H "Authorization: Bearer $CHAINRM_API_KEY" -H "Content-Type: application/json" \
  -d '{ "tagIds": ["t_1", "t_7", "t_9"] }'
```

Safe pattern: read the contact's current tags, add the new ID, then PUT the merged list.

## Messages

### POST /messages/send
Send one Telegram message from your account. Scope: messages, campaigns or write.

Body: `userId` (or `dialogId`), `message` (or `text`), optional `replyToMessageId`. Max 4,096 characters.

```bash
curl -s -X POST "$API/messages/send" \
  -H "Authorization: Bearer $CHAINRM_API_KEY" -H "Content-Type: application/json" \
  -d '{ "userId": "555000111", "message": "Hi Sam, thanks for the reply on email. Happy to send the pricing sheet here." }'
```

```json
{ "success": true, "messageId": 4242, "dialogTitle": "Sam Rivera" }
```

| Error | Code | Cause |
|---|---|---|
| 400 | `TEXT_EMPTY` / `TEXT_TOO_LONG` | Empty text or over 4,096 characters |
| 404 | `DIALOG_NOT_FOUND` | No dialog with that ID in your account |
| 429 | `RATE_LIMITED` | Over 30 a minute, or a second message to the same dialog within 30 seconds |
| 500 | `SEND_FAILED` | Telegram refused the send; check the account with @SpamBot |

Every send writes a row to the message log with source `api` or `manual`. Use this endpoint for replies to people who wrote to you. For new outreach from an agent, use the queue below.

## Campaigns

### GET /campaigns
All campaigns with steps, recipients and stats. Scope: any.

```bash
curl -s "$API/campaigns" -H "Authorization: Bearer $CHAINRM_API_KEY"
```

```json
{
  "campaigns": [
    {
      "id": "cmp_1",
      "name": "event follow-up 2026-11",
      "status": "draft",
      "messages": [
        { "orderIndex": 0, "message": "Hi {{name}}, good to meet you at the summit...", "delayDays": 0 },
        { "orderIndex": 1, "message": "Quick follow-up on the settlement question...", "delayDays": 4 }
      ],
      "recipients": [],
      "repliedCount": 0,
      "responseRate": 0,
      "sequenceProgress": 0,
      "completedSequence": 0,
      "totalMessages": 2
    }
  ]
}
```

`responseRate` is replied recipients divided by sent recipients, as a whole percent.

### POST /campaigns
Create a campaign as a draft. Scope: campaigns or write. Up to 5 steps. The Free plan allows 1 step and 2 active campaigns; over the limit you get 403 with `upgradeRequired: true`.

```bash
curl -s -X POST "$API/campaigns" \
  -H "Authorization: Bearer $CHAINRM_API_KEY" -H "Content-Type: application/json" \
  -d '{
    "name": "event follow-up 2026-11",
    "messages": [
      { "message": "Hi {{name}}, good to meet you at the summit. You asked how we handle payouts in local currency. Want the two-page overview here?", "delayDays": 0 },
      { "message": "Following up once on the overview. If now is not the time, no problem.", "delayDays": 4 }
    ]
  }'
```

```json
{ "campaign": { "id": "cmp_1", "status": "draft", "messages": [ { "orderIndex": 0, "delayDays": 0 }, { "orderIndex": 1, "delayDays": 4 } ] } }
```

Leave `scheduledAt` out to keep the campaign as a draft. Then:

| Step | Endpoint | Who |
|---|---|---|
| Add recipients | `POST /campaigns/:id/recipients` | Script or app |
| Review copy and list | App | Human |
| Start | `POST /campaigns/:id/send` | Human, in the app |
| Pause or resume | `POST /campaigns/:id/pause`, `/resume` | Anyone with campaigns scope |

Keep the start in human hands. Before start, filter out every contact tagged `do-not-contact`.

## Pipeline

```bash
# list stages
curl -s "$API/pipeline/stages" -H "Authorization: Bearer $CHAINRM_API_KEY"

# create an opportunity
curl -s -X POST "$API/pipeline/opportunities" \
  -H "Authorization: Bearer $CHAINRM_API_KEY" -H "Content-Type: application/json" \
  -d '{ "name": "Partner: payouts pilot", "stageId": "st_1", "value": 24000, "companyId": "co_456", "telegramUserId": "555000111", "notes": "From email reply, campaign 2026-12-psp-q1" }'
```

```json
{ "opportunity": { "id": "op_9", "name": "Partner: payouts pilot", "stageId": "st_1", "value": 24000 } }
```

`name` and `stageId` are required. Free plans cap the number of deals.

## Agent-safe path: the outreach queue

Agents should not send. They queue drafts, and a person approves each one in the app.

### POST /outreach/queue
Scope: write. Channels: `telegram` or `email` (email needs a `subject`). `vars` fill `{{name}}` style fields; a missing var rejects the item. A built-in copy check rejects some patterns (for example em-dashes). `preSendCheck: "no_reply_since"` holds the item if the person has replied since it was queued.

```bash
curl -s -X POST "$API/outreach/queue" \
  -H "Authorization: Bearer $CHAINRM_API_KEY" -H "Content-Type: application/json" \
  -d '{
    "items": [
      {
        "channel": "telegram",
        "recipient": "samrivera",
        "body": "Hi {{name}}, thanks for the reply on email. Happy to continue here if that is easier.",
        "vars": { "name": "Sam" },
        "preSendCheck": "no_reply_since"
      }
    ]
  }'
```

```json
{ "accepted": 1, "rejected": 0, "results": [ { "index": 0, "accepted": true } ] }
```

| Endpoint | Purpose | API key allowed |
|---|---|---|
| `POST /outreach/queue` | Add drafts | Yes |
| `GET /outreach/pending` | List drafts waiting for approval | Yes |
| `POST /outreach/cancel` | Cancel drafts | Yes |
| `POST /outreach/approve` | Approve and dispatch | No: 403 `HUMAN_APPROVAL_REQUIRED` |
| `GET /outreach/log` | Audit trail | Yes |

## The reference client

`reference/chainrm_client.py` wraps these calls with stdlib Python. It reads `CHAINRM_API_KEY` and `CHAINRM_API_BASE` from the environment.

| Command | What it does | Writes? |
|---|---|---|
| `whoami` | Scopes, plan, limits | No |
| `settings` | Settings and today's budget | No |
| `dialogs [--limit N]` | Recent chats | No |
| `folders` | Telegram folders | No |
| `contacts [--search S] [--all]` | Contacts, all pages | No |
| `add-contact --name ... [--email ...]` | Create a contact | Dry run unless `--apply` |
| `tag --telegram-id ... --tag-id ...` | Add a tag, keeping existing tags | Dry run unless `--apply` |
| `campaigns` | Campaigns and stats | No |
| `create-campaign --name ... --step "text" --step "text" --delay-days 4` | Draft campaign | Dry run unless `--apply` |
| `queue --recipient ... --body ...` | Queue a draft for approval | Dry run unless `--apply` |
| `send --user-id ... --message ...` | Send now | Dry run unless `--send`, then typed confirmation |

The `send` command waits at least 60 seconds between sends, checks `rateLimit.remaining` first, and keeps its own daily cap (`CHAINRM_DAILY_CAP`, default 15). It stops on the first 429 it cannot clear.

```bash
python3 reference/chainrm_client.py whoami
python3 reference/chainrm_client.py contacts --search rivera
python3 reference/chainrm_client.py queue --recipient samrivera --body "Hi Sam, thanks for the reply on email."
python3 reference/chainrm_client.py queue --recipient samrivera --body "Hi Sam, thanks for the reply on email." --apply
```

Use it from Python:

```python
import json
import subprocess

def chainbd(*args):
    out = subprocess.run(
        ["python3", "reference/chainrm_client.py", *args, "--json"],
        capture_output=True, text=True, check=True,
    )
    return json.loads(out.stdout)

budget = chainbd("settings")["rateLimit"]["remaining"]
contacts = chainbd("contacts", "--search", "rivera")
print(budget, len(contacts["contacts"]))
```

Next: [B4. Email to Telegram handoff](b4-email-to-telegram-handoff.md)
