# B2. ChainBD setup

This section takes you from no account to a first working API call. Plan about 30 minutes. You need your phone (for the Telegram login code) and a desktop browser.

## 1. Create the account

1. Open https://trychainrm.com and choose a plan. The Free plan works for a test. Pro has a 7-day free trial with no card (read 16 Dec 2026; check the vendor page). See [C3](c3-pricing.md) for plan limits.
2. Sign up with your work email.
3. Open the app at https://app.trychainrm.com.

Each person on the team uses their own account and their own Telegram login. Do not share one Telegram account between people.

## 2. Get your Telegram API ID and API hash

Telegram lets each user register an "application" that can log in to that user's account through Telegram's API. ChainBD uses this to read your dialogs and send messages that you approve.

1. Open https://my.telegram.org in a browser.
2. Log in with your phone number. Telegram sends a code to your Telegram app (not SMS).
3. Click **API development tools**.
4. Fill in the form. App title and short name can be anything descriptive, for example "CRM sync". Platform: Desktop. Leave the URL empty.
5. Click **Create application**.
6. Telegram shows two values:
   - **API ID**: a number.
   - **API hash**: a 32-character string.

What these values are: together they identify an application that acts for your Telegram account. Anyone who has them, plus a login code, can build a client for your account.

Treat both values as secrets:

- Type them only into the ChainBD connect screen.
- Never paste them into a chat, a ticket, a doc, a repo or a prompt.
- Never send them to a teammate. Each teammate creates their own.
- If you think they leaked, delete the application at my.telegram.org and create a new one.

Telegram's API Terms of Service apply to every application. An application that sends spam gets the account limited or banned. Read [B5](b5-telegram-outreach-rules.md) before your first campaign.

## 3. Connect Telegram in ChainBD

1. In ChainBD, start the Telegram connect step.
2. Enter your phone number in international format (+44..., +1...).
3. Enter the API ID and API hash from step 2.
4. Telegram sends a login code to your Telegram app. Enter it.
5. If your account has two-step verification (a cloud password), enter it when asked. Turn on two-step verification in Telegram (Settings > Privacy and Security > Two-Step Verification) before you connect, if you have not already.
6. ChainBD stores the session encrypted at rest (AES-256-GCM).

Check: Telegram shows a new active session under Settings > Devices. You can end that session there at any time. Ending it disconnects ChainBD.

## 4. First import

Do these in order. Each step builds on the one before.

### 4.1 Sort chats into Telegram folders first
ChainBD reads Telegram's own folders. Set them up in the Telegram app, then they appear in ChainBD.

| Folder | What goes in it |
|---|---|
| Partners | Live partner and customer deal groups |
| Prospects | Chats with people in an active sales process |
| Events | Chats started at or after events |
| Ecosystem | Industry groups you take part in |
| Internal | Team chats (exclude from imports) |

### 4.2 Set "My Company Name"
Open Settings and enter your company name exactly as it appears in chat titles. Many deal groups follow the shape "Acme <> Partner". With "Acme" set as your company, ChainBD reads "Partner" as the counterparty and links the chat and its members to that company.

### 4.3 Import contacts from chats you are in
Open a chat or folder and import its participants. ChainBD creates a contact for each member and records the source chat, so folder filters work later.

An import is a way to organize people you already share a chat with. It does not mean they agreed to receive messages from you. See [B5](b5-telegram-outreach-rules.md).

### 4.4 Link companies
Use auto-link to match companies to chats by name. ChainBD ignores generic words (labs, capital, protocol, finance, network and similar) when it matches, so "Acme Labs" does not match every chat with "Labs" in the title. Check the results by hand for your top 20 accounts.

## 5. Pipeline stages

Create stages that match how your deals really move. For a B2B payments or fintech sale:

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

Keep stage names stable. Reports and the API refer to stages by ID, but people read the names.

## 6. Tag scheme

Use `key:value` tags in lower case. A small, fixed set beats many free-form tags.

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
2. Give the key a name that says where it runs, for example "reply-sync on server".
3. Choose the smallest scope that does the job (table below).
4. Copy the key. ChainBD shows it once. It starts with `crm_` followed by 48 hex characters.
5. Store it in an env file (next step). Revoke it in the same screen when it is no longer used.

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

A key that lacks a scope gets 403 with a message that names the missing scope.

Choose a scope every time you create a key. A key created with no scope gets admin by default.

## 8. Store the key

Copy `reference/.env.example` to a file outside the repo and fill it in:

```bash
mkdir -p ~/.config/outbound-playbook
cp reference/.env.example ~/.config/outbound-playbook/env
chmod 600 ~/.config/outbound-playbook/env
# edit the file and set CHAINRM_API_KEY
```

Load it into a shell when you need it:

```bash
set -a; . ~/.config/outbound-playbook/env; set +a
```

The repo `.gitignore` ignores `.env`, but keep real values outside the repo anyway.

## 9. Daily limits and delays

ChainBD paces Telegram sends with these product defaults:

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

These are ceilings. Set your own lower daily cap in Settings. A good start for new conversations is 10 to 20 a day per person, all human-written (see [B5](b5-telegram-outreach-rules.md)). Replies to people who wrote to you do not need a cap beyond normal conversation.

## 10. First test call

Read your settings and limits. This call changes nothing.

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

If you get 401, the key is wrong or revoked. If you get a timeout, check the base URL. Then try the reference client in dry-run mode:

```bash
python3 reference/chainrm_client.py whoami
python3 reference/chainrm_client.py settings
```

## Setup checklist

- [ ] Account created, plan chosen
- [ ] Two-step verification on in Telegram
- [ ] API ID and hash created at my.telegram.org and kept private
- [ ] Telegram connected; session visible under Devices
- [ ] Folders set up in Telegram
- [ ] My Company Name set
- [ ] Contacts imported from deal chats; top 20 company links checked by hand
- [ ] Pipeline stages created
- [ ] Tags created, including `do-not-contact`
- [ ] API key with the smallest scope, stored in a 600 env file outside the repo
- [ ] Daily cap set below the product default
- [ ] `/settings` call returns 200

Next: [B3. API reference](b3-api.md)
