# B5. Telegram outreach rules

Telegram is a personal messenger. People read it on their phone, next to messages from family. A message from a stranger who wants to sell something feels like an intrusion, and Telegram treats it that way: users can report it as spam with one tap, and reported accounts get limited.

This section sets the rules for using ChainBD on Telegram inside Telegram's Terms of Service.

## Who you may message

| Person | OK to message? | Why |
|---|---|---|
| Someone who gave you their handle (event, call, email) | Yes | They asked to stay in touch |
| Someone who messaged you first | Yes | They started the conversation |
| An email prospect who agreed to move to Telegram | Yes | Explicit yes |
| An existing customer or partner | Yes, about the relationship | Existing relationship |
| Someone introduced to you by a mutual contact | Yes | The intro is the permission |
| A member of an active group you take part in, where your topic fits the group and you have talked before | Yes, with care | Shared context; write one personal message |
| A member of a large group you joined only to collect members | No | No relationship |
| Someone whose handle you found on X, a website or a list | No (use email or their stated channel) | No consent to Telegram contact |
| Anyone tagged `do-not-contact` | Never | They asked you to stop |

An import is not permission. ChainBD can import members of chats you are in. That builds your map of the network. It does not mean those people agreed to a message from you.

## Volumes

ChainBD's product limits (20 to 30 a day for a new account, up to 100 to 200 for an account older than 3 months, 45 to 90 seconds between campaign sends) are ceilings. Do not plan to reach them with new conversations.

| Message type | Suggested volume per person |
|---|---|
| New conversations (first message to someone who fits the table above) | 10 to 20 a day |
| Follow-ups | 1 per person, 4 to 7 days after the first message, then stop |
| Replies inside live conversations | No cap beyond normal conversation |
| Group posts | Only where the group rules allow, and never the same text in many groups |

Set your own daily cap in ChainBD Settings below the product default. Start at 10 and raise it only if reply rates stay high and nobody reports you.

One operator's measured result: about 30% of people replied on Telegram when the list was a defined B2B group in a niche where the sender was already known (2025 to 2026).

## How to write

1. Write each first message yourself. Use a template only for structure.
2. Name how you know them in the first line: the event, the email thread, the person who introduced you, the group.
3. Give one concrete reason the message is for them: their product, their market, the question they asked.
4. Ask one small question. "Want the two-page overview?" works better than "Can we book 30 minutes?"
5. Keep it short. Three or four lines on a phone screen.
6. No links in the first message unless they asked for the document.
7. No attachments, voice notes or stickers in a first message.
8. Sign with your real name and company. Use your own account, with your real name and photo.

Example first message to an event contact:

> Hi Sam, Jordan from Acme. Good to meet you at the payments panel on Tuesday. You asked how we handle payouts in local currency. Want the two-page overview here?

## Groups

- Never add people to a group without their consent. Ask first: "Mind if I start a group with you and our integration lead?"
- ChainBD can add members to groups in bulk. Use it only for people who agreed, for example a customer's team joining a support group.
- Read each group's rules. Many groups ban promotion. Respect it.
- Do not copy the same message into many groups.

## Removal requests

When someone says stop, not interested, remove me, or anything close:

1. Reply once, politely: "Understood, I won't message again."
2. Tag the contact `do-not-contact` in ChainBD the same day.
3. Remove them from every active ChainBD campaign.
4. Add their email to the sequencer's block list too, if you have it.
5. Never message them again from any account on your team.

Check the `do-not-contact` tag before every campaign start and every scripted send. The reference client refuses a send to a tagged contact, and it refuses a send to anyone who is not yet a CRM contact, so the check cannot be skipped.

## When messages fail

If messages stop arriving, or people say they did not get them:

1. Open a chat with @SpamBot in Telegram and send `/start`. It tells you if your account is limited and until when.
2. If limited: stop all outreach from that account. Keep only replies to people who write to you.
3. Read the limit as feedback. Some recipients reported your messages. Review who you messaged and what you wrote.
4. If you think the limit is a mistake, @SpamBot offers an appeal. Answer honestly.
5. Restart at a lower volume, only with people from the "Yes" rows above.

## What Telegram prohibits

From Telegram's Terms of Service and the Telegram API Terms of Service (read them in full at telegram.org/tos and core.telegram.org/api/terms):

- Sending spam or scam messages to users.
- Flooding: sending many messages in a short time.
- Using the API to send bulk unsolicited messages, or to build apps that do.
- Using the API in ways that interfere with the service or hide the identity of the sender.

Accounts and API applications that break these rules can be limited or banned without notice. The API ID and hash you create at my.telegram.org are bound to these terms.

## Data protection

Your CRM holds personal data: names, handles, phone numbers, messages.

- Have a lawful basis to store each person. For B2B contacts in the UK and EU, this is usually legitimate interest. Write a short legitimate interest assessment once and keep it.
- Store only what you use. Do not import phone numbers you never call.
- Tell people where you got their details if they ask.
- Delete a person on request: remove the contact in ChainBD, remove them from the sequencer, and keep only a suppression entry (email or handle) so you never contact them again.
- Limit who can export data. CSV exports leave the CRM's access controls.

## Out of scope for this playbook

This playbook does not cover ban evasion, proxy rotation, replacement phone numbers for limited accounts, or sending the same message from many accounts. If an account is limited, the answer is fewer messages to people who expect them.

## Pre-send checklist

- [ ] Every recipient fits a "Yes" row in the table above
- [ ] Nobody on the list has the `do-not-contact` tag
- [ ] Each first message names how you know the person
- [ ] Daily cap set at or below 20 new conversations
- [ ] One follow-up planned, then stop
- [ ] @SpamBot shows no limit on the account
- [ ] A human approved the list and the copy

Next: [C1. Automation and agents](c1-automation-and-agents.md)
