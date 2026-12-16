# B1. What ChainBD is

Your Telegram deals get a CRM record, a pipeline stage and a history, and you keep working in Telegram.

Connect your Telegram account, and ChainBD turns your chats, groups and folders into contacts, companies and deals.

## In this doc

- [What it does](#what-it-does)
- [Data model](#data-model)
- [The community FAQ bot pattern](#the-community-faq-bot-pattern)
- [Limits of ChainBD](#limits-of-chainbd)

## What it is for

ChainBD (formerly ChainRM) is a CRM that runs on your own Telegram account. Site: https://trychainrm.com. App and API: https://app.trychainrm.com.

Many crypto, fintech and payments deals run in Telegram:

- A partner manager adds you to a shared group named "Acme <> Partner".
- A founder from an event messages you on Telegram.
- A deal moves from intro to call to legal in one chat thread.

Reps often copy these chats into a CRM by hand, or skip them. ChainBD reads your Telegram dialogs with your login and turns them into CRM records.

## Who uses it

| Team | Why Telegram matters |
|---|---|
| Crypto BD desks | Counterparties, protocols, funds and market makers answer on Telegram first |
| Fintech and payments partnerships | Banking partners, PSPs, on-ramp and off-ramp providers often run deal groups on Telegram |
| Ecosystem and developer relations | Hundreds of project groups, each one a relationship to track |
| Founders doing their own sales | Many deals run in DMs |

If your buyers never use Telegram, use Part A (email) and any CRM.

## What it does

### Dialogs and folders
ChainBD lists your DMs, groups and channels with the last message, unread count and type. It also reads your Telegram folders (saved chat lists such as "Partners" or "Events") and uses them to filter contacts and companies.

### Contacts
A contact is a person record: display name, Telegram ID and username, phone, email, X handle, LinkedIn URL, job title, website, company link and notes. ChainBD records the source chat (`sourceChatId`), so you can filter contacts by folder. Add contacts from chat members, a CSV, by hand or by API.

### Tags
Tags are labels on contacts: `source:email`, `event:token-summit-2026-11`, `do-not-contact`. Filters, campaigns and reports use them. Set up the tag scheme on day one ([B2](b2-setup.md)).

### Companies linked to chats
A company record links to one or more Telegram chats. Set "My Company Name" in Settings, and ChainBD links the group "Acme <> Partner" to the company "Partner".

### Pipeline with activity history
The pipeline is a kanban board of stages that you define. Each opportunity has a name, value, stage, company, Telegram user, expected close date and notes. ChainBD logs every change: created, stage changed, value changed, closed, reopened.

### Campaigns with follow-ups
A campaign is a sequence of up to 5 steps, each with a delay in days, sent from your Telegram account. You can pause, resume and schedule it. ChainBD paces sends and applies a daily cap ([B2](b2-setup.md)). Use campaigns only for people who know you, under the rules in [B5](b5-telegram-outreach-rules.md).

### Tasks detected from chats
The AI Task Manager scans recent and unreplied chats for four patterns:

| Pattern | Example phrases |
|---|---|
| meeting | meet, call, zoom, schedule, sync, catch up |
| follow_up | follow up, get back, check in, touch base |
| deadline | deadline, due, by tomorrow, urgent, asap |
| action_item | send, share, provide, prepare, review |

Each detection becomes a task. For example, "can you send the deck by Friday" becomes a deadline task.

### Wallet and on-chain enrichment
Attach an EVM wallet to a contact, and ChainBD adds on-chain activity and treasury signals.

### MCP server and agent API
ChainBD is a remote MCP server at `https://app.trychainrm.com/mcp`. Add it to Claude as a connector with your API key as the Bearer token. The REST API has the same features ([B3](b3-api.md)).

Agents can read data and queue outreach. A person approves every queued send in the app. The approve endpoint returns 403 `HUMAN_APPROVAL_REQUIRED` for any API key.

## Data model

| Object | Key fields | Notes |
|---|---|---|
| Contact | id, displayName, telegramId, username, phone, email, twitterHandle, linkedinUrl, jobTitle, website, companyId, sourceChatId, notes | `telegramId` is the numeric Telegram user ID, not the @username |
| Tag | id, name, color | Linked to contacts by `telegramId` |
| Company | id, name, telegramChatIds | One company can link to many chats |
| Folder | id, title, includePeers, emoticon | Read from Telegram; `includePeers` lists chat IDs |
| PipelineStage | id, name, order | Names are unique per account |
| Opportunity | id, name, value, stageId, companyId, telegramUserId, expectedCloseDate, closedAt, notes | Every change writes an activity row |
| Campaign | id, name, status, messages (orderIndex, message, delayDays), recipients | Status: draft, scheduled, running, paused, completed |
| CampaignRecipient | sent, replied, currentMessageIndex | Response rate = replied / sent |
| Task | type, text, source chat, status | Created by detection or by hand |
| MessageLog | direction, dialogId, text (first 500 chars), source | Audit trail of sends (manual or API) |
| OutreachItem | channel, recipient, body, subject, status | The approval queue for agent-drafted messages |

## The community FAQ bot pattern

A small FAQ bot answers the ten questions that repeat every week in a public or partner Telegram group. It works with or without ChainBD.

### Parts

1. A separate bot. Create it with @BotFather (`/newbot`). Store the token in the server env file, never in a repo or a chat.
2. Privacy mode off. In @BotFather, run `/setprivacy` and choose Disabled. With privacy mode on, the bot sees only commands and cannot find questions.
3. Admin in the group, with rights to read and post only.
4. A knowledge base as the system prompt: product facts, fees, limits, how-to steps, and each common misunderstanding with its answer. Keep it under about 3,000 tokens. Send it with every call to a small, fast model.
5. Triggers.
   - Answer every message that @mentions the bot.
   - Answer questions that end in "?" and contain a product keyword.
   - Answer known misunderstandings, written as keyword pairs, for example "fee" near "hidden".

### Guards

| Guard | Value used by one operator |
|---|---|
| Cooldown per chat per topic | 2 minutes |
| Max AI answers per hour, all chats | 30 |
| Ignore | other bots, forwarded messages, messages under 10 characters, media with no text |
| Unknown answer | Say so and tag a person; never guess a number |

### Upkeep

- Read the answers every week. Correct the knowledge base where an answer was wrong.
- Add each new repeated question to the knowledge base.
- Log question themes to find gaps in your docs and onboarding.

## Limits of ChainBD

- ChainBD does not send cold email. The sequencer does (Part A).
- ChainBD paces sends, but Telegram still limits accounts that send unwanted messages. You choose whom to message ([B5](b5-telegram-outreach-rules.md)).
- An import of group members is not consent to receive messages.
- An agent can queue a message. Only a person can approve it.
- You remain the controller of the personal data that you store.

Next: [B2. Setup](b2-setup.md)
