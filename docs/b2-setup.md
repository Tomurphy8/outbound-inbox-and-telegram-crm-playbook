# B2. ChainBD setup

Your team gets a working ChainBD account in about 30 minutes, with API keys that can do only their own job.

Connect Telegram, import your chats, set stages and tags, then create and test an API key.

## In this doc

- [Create the account](#1-create-the-account)
- [Connect Telegram](#3-connect-telegram-in-chainbd)
- [First import](#4-first-import)
- [Create an API key](#7-create-an-api-key)
- [Daily limits and delays](#9-daily-limits-and-delays)
- [First test call](#10-first-test-call)

## 1. Create the account

You need your phone (for the login code) and a desktop browser.

1. Open https://trychainrm.com and choose a plan. Free works for a test. Pro has a 7-day free trial with no card (read 16 Dec 2026; check the vendor page). Plan limits: [C3](c3-pricing.md).
2. Sign up with your work email.
3. Open the app at https://app.trychainrm.com.

Give each person their own account and Telegram login. Never share a Telegram account.

## 2. Get your Telegram API ID and API hash

ChainBD needs a Telegram "application" on your account to read dialogs and send the messages that you approve.

1. Open https://my.telegram.org in a browser.
2. Log in with your phone number. Telegram sends a code to your Telegram app (not SMS).
3. Click **API development tools**.
4. Fill in the form: any title and short name (for example "CRM sync"), Platform Desktop, URL empty.
5. Click **Create application**.
6. Telegram shows two values:
   - **API ID**: a number.
   - **API hash**: a 32-character string.

Keep both values secret. With them and a login code, anyone can build a client for your account.

- Type them only into the ChainBD connect screen.
- Never paste them into a chat, ticket, doc, repo or prompt, or send them to a teammate.
- If they leak, delete the application at my.telegram.org and create a new one.

The Telegram API Terms of Service apply. Telegram limits or bans accounts that send spam. Read [B5](b5-telegram-outreach-rules.md) before your first campaign.

## 3. Connect Telegram in ChainBD

First turn on two-step verification in Telegram (Settings > Privacy and Security > Two-Step Verification).

1. In ChainBD, start the Telegram connect step.
2. Enter your phone number in international format (+44..., +1...).
3. Enter the API ID and API hash from step 2.
4. Enter the login code that Telegram sends to your Telegram app.
5. Enter your two-step verification password (the cloud password) when asked.
6. ChainBD stores the session encrypted at rest (AES-256-GCM).

Check: a new session shows under Settings > Devices. End it there to disconnect ChainBD.

## 4. First import

Do these steps in order.

### 4.1 Sort chats into Telegram folders first
Make the folders in the Telegram app. ChainBD reads them.

| Folder | What goes in it |
|---|---|
| Partners | Live partner and customer deal groups |
| Prospects | Chats with people in an active sales process |
| Events | Chats started at or after events |
| Ecosystem | Industry groups you take part in |
| Internal | Team chats (exclude from imports) |

### 4.2 Set "My Company Name"
In Settings, enter your company name exactly as it appears in chat titles. For a group named "Acme <> Partner", ChainBD then links the chat and its members to the company "Partner".

### 4.3 Import contacts from chats you are in
Open a chat or folder and import its participants. ChainBD creates a contact for each member and records the source chat for folder filters. An import is not consent to receive messages ([B5](b5-telegram-outreach-rules.md)).

### 4.4 Link companies
Use auto-link to match companies to chats by name. It ignores generic words (labs, capital, protocol, finance, network and similar). Check the results by hand for your top 20 accounts.

## 5. Pipeline stages

Stages for a B2B payments or fintech sale:

| Order | Stage | Exit rule |
|---|---|---|
| 1 | Replied | A real person answered with interest |
| 2 | Meeting booked | A call is on the calendar |
| 3 | Discovery done | Use case, volume and decision maker known |
| 4 | Technical review | Integration, compliance or security review started |
| 5 | Commercials | Pricing or terms sent |
| 6 | Legal | Contract or DPA in review |
| 7 | Live | Contract signed, first transaction or go-live |
| 8 | Closed lost | Note the reason in the opportunity |

Keep stage names stable. People read them in reports.

## 6. Tag scheme

Use a small, fixed set of `key:value` tags in lower case.

| Tag | Example | Use |
|---|---|---|
| `source:<channel>` | `source:email`, `source:event`, `source:intro` | Where the relationship started |
| `campaign:<id>` | `campaign:2026-12-psp-q1` | Which campaign touched the contact |
| `segment:<name>` | `segment:psp`, `segment:exchange` | ICP segment |
| `event:<name>-<yyyy-mm>` | `event:token-summit-2026-11` | Event contacts |
| `owner:<first-name>` | `owner:jordan` | Who owns the relationship |
| `do-not-contact` | | Never message again; checked before every send |

Create `do-not-contact` on day one, even if it is empty.

## 7. Create an API key

1. Open Settings > API Keys > Generate.
2. Name the key after where it runs, for example "reply-sync on server".
3. Choose the smallest scope that does the job (table below).
4. Copy the key. ChainBD shows it once: `crm_` followed by 48 hex characters.
5. Store it in an env file (next step). Revoke it in the same screen when you stop using it.

You can have 5 active keys at most.

### Scopes

All scopes can read (GET). Write rights differ:

| Scope | Write rights |
|---|---|
| read | None |
| contacts | POST, PUT, PATCH on contacts, tags and capture |
| campaigns | POST, PUT, PATCH on campaigns and messages |
| messages | POST on messages and dialogs |
| write | All non-DELETE writes, except creating API keys |
| admin | Everything, including deletes and keys |

### Least-privilege choice per use case

| Use case | Scope | Why |
|---|---|---|
| Analytics or reporting agent | read | Reads dialogs, contacts, campaigns; cannot change anything |
| Email-to-CRM sync (B4) | contacts | Creates contacts and sets tags; cannot message anyone |
| Campaign tooling you run by hand | campaigns | Builds drafts and recipients; you start them in the app |
| Agent that drafts DMs for approval | write | Needed to POST to the outreach queue; a human still approves each item |
| Your own manual scripts | messages | Only if you send by script; prefer the queue |
| Any agent | never admin | Admin can delete data and mint keys |

A key without the needed scope gets 403 with the name of the missing scope.

Choose a scope every time you create a key. A key created with no scope can only read.

## 8. Store the key

Copy `reference/.env.example` outside the repo and fill it in:

```bash
mkdir -p ~/.config/outbound-playbook
cp reference/.env.example ~/.config/outbound-playbook/env
chmod 600 ~/.config/outbound-playbook/env
# edit the file and set CHAINRM_API_KEY
```

Load it into a shell:

```bash
set -a; . ~/.config/outbound-playbook/env; set +a
```

The repo `.gitignore` also ignores `.env`.

## 9. Daily limits and delays

ChainBD product defaults for Telegram sends:

| Account age (in ChainBD) | Daily send limit |
|---|---|
| New, under 1 month | 20 to 30 |
| Established, 1 to 3 months | 50 to 100 |
| Trusted, 3+ months | 100 to 200 |

| Limit | Value |
|---|---|
| Delay between campaign sends | 45 to 90 seconds |
| POST /messages/send | 30 a minute per user |
| Same dialog | 1 message per 30 seconds |
| API key writes | 60 a minute |

These values are maximums. Set a lower daily cap in Settings: start with 10 to 20 new, hand-written conversations a day per person ([B5](b5-telegram-outreach-rules.md)). Replies to people who wrote to you need no cap.

## 10. First test call

This call reads your settings and limits and changes nothing.

```bash
curl -s https://app.trychainrm.com/api/settings \
  -H "Authorization: Bearer $CHAINRM_API_KEY" | python3 -m json.tool
```

Expected shape:

```json
{
  "settings": { "myCompanyName": "Acme", "darkMode": false },
  "rateLimit": {
    "canSend": true,
    "remaining": 18,
    "limit": 20,
    "category": "new",
    "limits": {
      "new": { "min": 20, "max": 30 },
      "established": { "min": 50, "max": 100 },
      "trusted": { "min": 100, "max": 200 }
    }
  }
}
```

A 401 means a wrong or revoked key. On a timeout, check the base URL. Then try the reference client in dry-run mode:

```bash
python3 reference/chainrm_client.py whoami
python3 reference/chainrm_client.py settings
```

## Setup checklist

- [ ] Two-step verification on; Telegram connected
- [ ] API ID and hash kept private
- [ ] Folders and My Company Name set
- [ ] Contacts imported; top 20 company links checked
- [ ] Stages and tags created, including `do-not-contact`
- [ ] Smallest-scope API key in a 600 env file outside the repo
- [ ] Daily cap below the product default
- [ ] `/settings` call returns 200

Next: [B3. API reference](b3-api.md)
