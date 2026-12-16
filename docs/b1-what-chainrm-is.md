# B1. What ChainBD is

ChainRM (now ChainBD) is a CRM that runs on top of your own Telegram account. This guide calls it ChainBD from here on. The public site is https://trychainrm.com and the app and API live at https://app.trychainrm.com.

Disclosure: ChainBD is built by the author of this playbook. Part A of this guide works with any CRM. Part B shows how to plug the email stack into ChainBD.

## The problem it solves

Many crypto, fintech and payments deals do not live in email. They live in Telegram:

- A partner manager adds you to a shared group named "Acme <> Partner".
- A founder you met at an event sends you a DM instead of an email.
- A deal moves from intro, to call, to legal, all inside one chat thread.

A standard CRM sees none of this. Reps copy notes by hand, or the notes never arrive. ChainBD reads your Telegram dialogs (with your login), and turns chats, groups and folders into CRM records. You keep working in Telegram. The CRM follows the chats.

## Who it fits

| Team | Why it fits |
|---|---|
| Crypto BD desks | Counterparties, protocols, funds and market makers answer on Telegram first |
| Fintech and payments partnerships | Banking partners, PSPs, on-ramp and off-ramp providers often run deal groups on Telegram |
| Ecosystem and developer relations | Hundreds of project groups, each one a relationship to track |
| Founders doing their own sales | One place for the deals that live in DMs |

It fits less well when your buyers never use Telegram. For those buyers, use Part A (email) and any CRM.

## What it does

### Dialogs and folders
ChainBD lists your Telegram dialogs: DMs, groups and channels, with the last message, unread count and type. It also reads your Telegram folders. A folder in Telegram is a saved list of chats (for example "Partners", "Prospects", "Events"). ChainBD uses each folder's list of chats to filter contacts and companies. If you already sort chats into folders in Telegram, that structure carries over without extra work.

### Contacts
A contact is a person record. It holds a display name, Telegram ID and username, phone, email, X handle, LinkedIn URL, job title, website, company link and notes. ChainBD records the chat a contact came from (`sourceChatId`), so you can filter contacts by folder later. You can import contacts from the members of chats you are in, from CSV, or create them by hand or by API.

### Tags
Tags are labels on contacts: `source:email`, `event:token-summit-2026-11`, `do-not-contact`. Tags drive filters, campaigns and reports. A clear tag scheme is the most useful thing you can set up on day one (see [B2](b2-setup.md)).

### Companies linked to chats
A company record links to one or more Telegram chats. A deal group called "Acme <> Partner" can link to the company "Partner". ChainBD can parse chat titles in that shape if you set "My Company Name" in Settings, so it knows which side of the "<>" is you.

### Pipeline with activity history
The pipeline is a kanban board of stages you define. Each opportunity has a name, value, stage, company, the Telegram user it belongs to, an expected close date and notes. ChainBD logs every change as an activity: created, stage changed, value changed, closed, reopened. You can read the history of any deal.

### Campaigns with follow-ups
A campaign is a short message sequence (up to 5 steps) sent from your Telegram account to recipients you choose. Each step has a delay in days. Campaigns can pause, resume and run on a schedule. ChainBD paces sends and keeps a daily cap (see [B2](b2-setup.md) and [B5](b5-telegram-outreach-rules.md)). Use campaigns for people who know you or asked to hear from you. Section B5 sets the rules.

### Tasks detected from chats
The AI Task Manager scans recent and unreplied chats and finds messages that need action. It looks for four patterns:

| Pattern | Example phrases |
|---|---|
| meeting | meet, call, zoom, schedule, sync, catch up |
| follow_up | follow up, get back, check in, touch base |
| deadline | deadline, due, by tomorrow, urgent, asap |
| action_item | send, share, provide, prepare, review |

Each detection becomes a task you can complete or dismiss. This catches the "can you send the deck by Friday" line that gets buried under 40 other chats.

### Wallet and on-chain enrichment
You can attach an EVM wallet to a contact, and ChainBD adds on-chain activity and treasury signals to the record.

### MCP server and agent API
ChainBD is a remote MCP server at `https://app.trychainrm.com/mcp`. You can add it as a connector in Claude with your API key as the Bearer token. The same features are available as a REST API (see [B3](b3-api.md)). Agents can read data and queue outreach. A human approves every queued send in the app. An API key cannot approve a send: the approve endpoint returns 403 `HUMAN_APPROVAL_REQUIRED` for any key.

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

Many teams run a public or partner Telegram group where the same ten questions come up every week. A small FAQ bot answers them, so the team answers only the hard ones. The pattern below works with ChainBD or on its own.

### Parts

1. A separate bot. Create it with @BotFather (`/newbot`). The bot token is a secret. Store it in the server env file, never in a repo or a chat. Keep it separate from any other bot you run.
2. Privacy mode off. In @BotFather, run `/setprivacy` and choose Disabled. Without this, the bot sees only commands and replies to itself, and it cannot detect questions.
3. Admin in the group. Add the bot to the group as an admin with no extra rights beyond reading and posting.
4. A knowledge base as the system prompt. Write your product facts as a plain document: what the product does, fees, limits, how-to steps, the common misunderstandings and the correct answer to each. Keep it under about 3,000 tokens. Send it as the system prompt on every call to a small, fast model.
5. Triggers.
   - Answer every message that @mentions the bot.
   - Answer questions that end in "?" and contain a product keyword.
   - Answer known misunderstanding patterns with the correct fact. Write each pattern as a keyword pair, for example "fee" near "hidden", or "withdraw" near "how long".

### Guards

| Guard | Value used by one operator |
|---|---|
| Cooldown per chat per topic | 2 minutes |
| Max AI answers per hour, all chats | 30 |
| Ignore | other bots, forwarded messages, messages under 10 characters, media with no text |
| Unknown answer | Say so and tag a human; never guess a number |

### Upkeep

- Read the bot's answers every week. Fix the knowledge base where an answer was wrong.
- Add each new repeated question to the knowledge base.
- Log question themes. The log tells you what to fix in docs and onboarding.

## What ChainBD does not do

- It does not send cold email. Part A covers email; the sequencer sends it.
- It does not make Telegram outreach safe at high volume. Telegram limits accounts that send unwanted messages. ChainBD paces sends, and you still choose whom to message. See [B5](b5-telegram-outreach-rules.md).
- It does not give you permission to message people. Importing group members organizes your network. It is not consent.
- It does not let an agent send on its own. Agents queue; humans approve.
- It does not replace your data protection duties. You remain the controller of the personal data you store.

Next: [B2. Setup](b2-setup.md)
