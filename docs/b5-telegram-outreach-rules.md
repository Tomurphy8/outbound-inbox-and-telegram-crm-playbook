# B5. Telegram outreach rules

Your Telegram account keeps working, and your messages go only to people who expect them.

Check who you may message, keep volume low, write each first message yourself, and act on every removal request.

## Who you may message

Message only the people in the "Yes" rows. People read Telegram on their phone, next to messages from family. They can report a stranger's sales message as spam with one tap, and Telegram limits reported accounts.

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

An import of chat members into ChainBD is not consent to a message.

## Volumes

Stay far below the ChainBD maximums. A new account can send 20 to 30 a day, and 100 to 200 a day after 3 months. Campaign sends wait 45 to 90 seconds.

| Message type | Suggested volume per person |
|---|---|
| New conversations (first message to someone who fits the table above) | 10 to 20 a day |
| Follow-ups | 1 per person, 4 to 7 days after the first message, then stop |
| Replies inside live conversations | No cap beyond normal conversation |
| Group posts | Only where the group rules allow, and never the same text in many groups |

Set your daily cap in ChainBD Settings. Start at 10. Raise it only if reply rates stay high and nobody reports you.

One operator's measured result (2025 to 2026): about 30% replied on Telegram, on a defined B2B list in a niche where people knew the sender.

## How to write

1. Write each first message yourself. Use a template only for structure.
2. In the first line, name how you know them: the event, the email thread, the introducer or the group.
3. Give one concrete reason for the message: their product, their market or their question.
4. Ask one small question. "Want the two-page overview?" gets more answers than "Can we book 30 minutes?"
5. Keep it to three or four lines on a phone screen.
6. Send no links, attachments, voice notes or stickers in a first message, unless they asked for the document.
7. Use your own account, with your real name, company and photo.

Example first message to an event contact:

> Hi Sam, Jordan from Acme. Good to meet you at the payments panel on Tuesday. You asked how we handle payouts in local currency. Want the two-page overview here?

## Groups

- Ask before you add anyone to a group: "Mind if I start a group with you and our integration lead?"
- Use bulk add only for people who agreed.
- Obey the rules of each group. Many groups ban promotion.
- Do not copy the same message into many groups.

## Removal requests

Act the same day on any message like "stop", "not interested" or "remove me".

1. Reply once, politely: "Understood, I won't message again."
2. Tag the contact `do-not-contact` in ChainBD.
3. Remove them from every active ChainBD campaign.
4. If you have their email, add it to the sequencer block list.
5. Never message them again from any account on your team.

The reference client refuses a send to a `do-not-contact` contact, and to anyone who is not a CRM contact. Check the tag before every campaign start.

## When messages fail

If messages stop arriving:

1. Send `/start` to @SpamBot in Telegram. It tells you if the account is limited, and until when.
2. If it is limited, stop all outreach. Reply only to people who write to you.
3. Review whom you messaged and what you wrote. A limit means that recipients reported you.
4. If the limit is a mistake, use the appeal in @SpamBot. Give accurate answers.
5. Start again at a lower volume, only with people from the "Yes" rows.

## What Telegram prohibits

The Telegram Terms of Service and the Telegram API Terms of Service (telegram.org/tos, core.telegram.org/api/terms) prohibit:

- Spam or scam messages to users.
- Flooding: many messages in a short time.
- Bulk unsolicited messages through the API, or apps that send them.
- API use that interferes with the service or hides the sender.

Telegram can limit or ban accounts and API applications with no notice. These terms bind the API ID and hash that you create at my.telegram.org.

## Data protection

Your CRM holds personal data: names, handles, phone numbers, messages.

- Have a lawful basis for each person. For B2B contacts in the UK and EU, this is usually legitimate interest. Write a short legitimate interest assessment once.
- Store only what you use. Do not import phone numbers that you never call.
- If people ask where you got their details, tell them.
- On a deletion request, remove the contact from ChainBD and the sequencer. Keep only a suppression entry (email or handle).
- Limit who can export data. A CSV export is outside the CRM access controls.

## Out of scope for this playbook

Ban evasion, proxy rotation, new phone numbers for limited accounts, and one message sent from many accounts. If an account is limited, send fewer messages, and only to people who expect them.

## Pre-send checklist

- [ ] Every recipient fits a "Yes" row and has no `do-not-contact` tag
- [ ] Each first message names how you know the person
- [ ] Daily cap at or below 20 new conversations
- [ ] One follow-up planned, then stop
- [ ] @SpamBot shows no limit
- [ ] A person approved the list and the copy

Next: [C1. Automation and agents](c1-automation-and-agents.md)
