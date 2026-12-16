# A3. Inboxes

This doc covers where the mailboxes come from, who they belong to, how to create them in bulk, and how to connect them to a sequencer without handing out login passwords.

## Three ways to get mailboxes

| | Google Workspace (your own org) | Microsoft 365 (your own tenant) | Reseller (provider-managed) |
|---|---|---|---|
| Price per mailbox a month | $8.40 flexible, $7.00 annual (Business Starter, read 16 Nov 2026; check the vendor page) | about $4 (Exchange Online Plan 1) to about $6 (Business Basic) (read 2026; check the vendor page) | $3.25 to $3.50 for Google-based mailboxes (read 19 Nov 2026; check the vendor page) |
| Who controls the account | You (super-admin) | You (global admin) | The reseller; you get logins or an OAuth link |
| Setup time per domain | About 10 minutes of human clicks plus scripts | About 15 minutes plus scripts | 1 to 3 days, done by the reseller |
| API to create users | Admin SDK Directory API | Microsoft Graph | Reseller dashboard or reseller API |
| DNS | You set it | You set it | Reseller sets it, often by taking over the domain's nameservers |
| Placement into Gmail-hosted inboxes | Strongest | Weaker | Depends on the reseller's setup |
| Placement into Outlook-hosted inboxes | Good | Strongest | Depends |
| Exit | Export or delete users any time | Same | Tied to the reseller's terms |

One operator's measured result (Nov 2026, 7,670 contacted leads, sent from Google Workspace mailboxes): human reply rate was 1.29% at companies whose mail is hosted on Google, 0.33% at companies on Microsoft 365, and 0 of 139 at companies behind a security gateway (Mimecast, Proofpoint and similar). Part of that gap is placement and part is audience. Two practical uses:

1. Tag each lead with its mail host before upload (an MX lookup tells you: `dig +short MX example.org`).
2. Send Google-hosted leads first while new inboxes ramp, and judge copy within one host group at a time.

Pick:

- Google Workspace when most of your buyers use Google mail, or when you want full control and a clean audit trail. This is the reference route in this playbook.
- Microsoft 365 when your list is mostly Outlook-hosted (banks, larger enterprises, many payments and finance teams).
- A reseller when speed matters more than control, and you accept that someone else holds the admin account. Read the reseller's terms on who owns the domain and the data.

Avoid offers of "unlimited inboxes" on shared infrastructure with no tenant of your own. You cannot see or fix what other customers do on the same servers.

## Senders are real people

Each mailbox belongs to a real person on your team who can answer replies and take the meeting. Use their real first and last name as the display name.

Do not invent sender personas. A made-up sender misleads the reader, breaks trust the moment a prospect looks for that person on LinkedIn, and can breach consumer and marketing law in several countries. If one person sends from many mailboxes, every mailbox carries that person's name.

## Users per domain and localparts

- 2 to 3 mailboxes per domain (3 max).
- One mailbox per real sender per domain.
- Same person, different localparts on different domains is fine.

Localpart patterns for a sender named Jordan Lee:

| Pattern | Example |
|---|---|
| first | `jordan@getacme.com` |
| first.last | `jordan.lee@tryacme.com` |
| first + last initial | `jordanl@acmehq.com` |
| first initial + last | `jlee@meetacme.com` |

Avoid role addresses (`sales@`, `info@`, `outreach@`) as cold senders. They read as bulk mail and some filters score them lower.

Set a short, plain signature: name, title, company name, and the main site written as text if you need it at all (`acme.com`, no link in step 1). No images. No link to the sending domain.

## The Admin SDK route (Google Workspace)

Creating 30 users by hand in the Admin console takes an afternoon and invites typos. The Admin SDK Directory API does it in one command. The reference script `reference/provision_users.py` wraps it.

### One-time setup (about 30 minutes)

1. Have a Google Workspace org with a super-admin account. The cold sending domains join this org as secondary domains.
2. In Google Cloud Console, create a project owned by your Workspace org (not a personal Google account), so access survives staff changes.
3. Enable the Admin SDK API in that project.
4. Create a service account. Create a JSON key for it and store the file outside any repo with permissions set to owner-only:
   ```bash
   mkdir -p ~/.config/inbox-fleet && chmod 700 ~/.config/inbox-fleet
   mv ~/Downloads/<key-file>.json ~/.config/outbound-playbook/sa.json
   chmod 600 ~/.config/outbound-playbook/sa.json
   ```
5. In Google Admin: Security > Access and data control > API controls > Domain-wide delegation > Add new. Enter the service account's client ID and these two scopes:
   ```text
   https://www.googleapis.com/auth/admin.directory.user
   https://www.googleapis.com/auth/admin.directory.domain
   ```
6. Put the paths in your `.env` (see `reference/.env.example`):
   ```bash
   GOOGLE_SA_JSON=/path/outside/repo/sa.json
   GOOGLE_ADMIN_EMAIL=admin@acme.com
   ```
7. Install the client libraries:
   ```bash
   pip install google-api-python-client google-auth
   ```

The service account can create and suspend every user in the org. Treat the key file like a password: owner-only file permissions, never in a repo, never pasted into chat, rotated if anyone leaves.

### Per domain

1. Dry run. The script prints what it would do and changes nothing:
   ```bash
   python3 reference/provision_users.py --domain getacme.com \
     --users jordan:lee,casey:morgan
   ```
2. Apply. The script adds `getacme.com` as a secondary domain if it is missing, then creates the users:
   ```bash
   python3 reference/provision_users.py --domain getacme.com \
     --users jordan:lee,casey:morgan --apply
   ```
3. On the first add of a domain, Google issues a verification TXT value. Publish it (see [A2](a2-dns-auth.md)), wait for it to resolve, then run step 2 again. Users can be created only on a verified domain.
4. Each user is created with a random temporary password and "change password at next login" switched on. The script writes the temporary passwords to an owner-only file outside the repo. Hand each one to its owner through your password manager, then delete the file.
5. List the users to confirm:
   ```bash
   python3 reference/provision_users.py --domain getacme.com --list
   ```
6. Generate DKIM in the Admin console and publish it (see [A2](a2-dns-auth.md)).

Users count as paid seats from the moment they exist. Create them when the domain has aged, not on the day you buy it.

## Connecting mailboxes to the sequencer

The sequencer needs to send and read mail for each mailbox. There are two ways in. Prefer OAuth.

| Method | How | When |
|---|---|---|
| OAuth (preferred) | Click "Connect Google" or "Connect Microsoft" in the sequencer, sign in as the mailbox user, grant access | Default for Google and Microsoft |
| SMTP/IMAP with an app password | Turn on 2-step verification for the user, create an app password, paste it in the sequencer | When OAuth is blocked by policy, or for bulk API connection |

Rules:

1. Never give the sequencer the user's login password. OAuth tokens and app passwords can be revoked one at a time without locking the user out.
2. App passwords need 2-step verification on that user first. Each app password belongs to one user and one app. Create it while signed in as that user at the Google Account security page (Security > 2-Step Verification > App passwords).
3. For Google OAuth at scale, an admin can allow the sequencer's OAuth app for the whole org (Admin console > Security > API controls > App access control), so each user's sign-in is one click.
4. Store app passwords only in the sequencer and your password manager. Do not put them in shell history: pass them to scripts through an environment variable or a hidden prompt (the reference script `reference/connect_smartlead.py` prompts for it).

### Microsoft 365 steps

1. Add the sending domain in Microsoft 365 admin center > Settings > Domains, and publish the records from [A2](a2-dns-auth.md).
2. Create users and assign licenses (admin center, or Microsoft Graph with an app registration that holds `User.ReadWrite.All`; give the app the smallest set of permissions it needs).
3. Keep tenant security defaults and MFA switched on.
4. Connect each mailbox to the sequencer through its Microsoft OAuth flow. OAuth works with MFA on, so you do not need SMTP AUTH or app passwords.
5. Turn on DKIM in the Defender portal (see [A2](a2-dns-auth.md)).

## Cost math

From the canonical fleet math (prices read Nov to Dec 2026; check each vendor page):

| Item | 10 inboxes, 4 domains | 30 inboxes, 12 domains (10 live + 2 spare) |
|---|---|---|
| Domains (`.com` at $11.81 a year) | $47.24 a year, $3.94 a month | $141.72 a year, $11.81 a month |
| Mailboxes, Google Workspace flexible ($8.40) | $84 a month | $252 a month |
| Mailboxes, reseller ($3.50) | [$35 a month] | [$105 a month] |
| Sequencer | Smartlead Base $39 | Smartlead Pro $94 |
| Verifier | about $6 (1,500 new contacts) | about $17 (4,400 new contacts) |
| Placement tests | optional, GlockApps Essential $59 | GlockApps Essential $59 |
| Total a month (Workspace route) | about $133 (+$59 with GlockApps) | about $434 |
| Total a month (reseller route) | about $84 | about $287 |
| Cold sends a month (20 a day x 22 working days) | 4,400 | 13,200 |
| Cost per 1,000 sends | about $30 [$19] | about $33 [$22] |

Notes:

- Month 1 costs the full amount with no cold sends, because of the 21-day warmup.
- Annual Workspace billing ($7.00) cuts seat cost by about 17% but commits you for 12 months on seats you may want to retire.
- Full pricing with sources is in [C3](c3-pricing.md).

## Checklist

- [ ] Mailbox route chosen from your list's mail-host mix
- [ ] Every mailbox belongs to a real, named team member
- [ ] 2 to 3 mailboxes per domain
- [ ] Plain-text signature, no images, no link to the sending domain
- [ ] Service account key outside the repo, mode 600
- [ ] Users created with change-password-at-next-login on
- [ ] Mailboxes connected by OAuth, or by app password with 2-step verification on
- [ ] Microsoft tenants keep security defaults and MFA on

Next: [A4. Warmup](a4-warmup.md)
