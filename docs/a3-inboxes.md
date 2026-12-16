# A3. Inboxes

Every cold email comes from a real person on your team, and you keep admin control of each inbox.

Choose a route, create 2 to 3 inboxes per sending domain by script, then connect each inbox to the sequencer by OAuth.

In this doc:

- [Three ways to get inboxes](#three-ways-to-get-inboxes)
- [Senders are real people](#senders-are-real-people)
- [The Admin SDK route (Google Workspace)](#the-admin-sdk-route-google-workspace)
- [Connecting inboxes to the sequencer](#connecting-inboxes-to-the-sequencer)
- [Cost math](#cost-math)

## Three ways to get inboxes

| | Google Workspace (your own org) | Microsoft 365 (your own tenant) | Reseller (provider-managed) |
|---|---|---|---|
| Price per inbox a month | $8.40 flexible, $7.00 annual (Business Starter, 16 Nov 2026) | $4 (Exchange Online Plan 1) to $6 (Business Basic) (2026) | $3.25 to $3.50, Google-based (19 Nov 2026) |
| Admin | You (super-admin) | You (global admin) | The reseller; you get logins or an OAuth link |
| Setup time per domain | About 10 minutes plus scripts | About 15 minutes plus scripts | 1 to 3 days |
| API to create users | Admin SDK Directory API | Microsoft Graph | Reseller dashboard or API |
| DNS | You | You | Reseller, often through your nameservers |
| Placement into Gmail-hosted inboxes | Strongest | Weaker | Depends |
| Placement into Outlook-hosted inboxes | Good | Strongest | Depends |
| Exit | Export or delete users any time | Same | Reseller's terms |

Prices show the date read. Check each vendor page before you buy.

Pick the route from your buyers' mail host:

- Google Workspace, when most buyers use Google mail, or when you want full control. This playbook uses this route.
- Microsoft 365, when your list is mostly Outlook-hosted (banks, larger enterprises, many payments and finance teams).
- A reseller, when speed matters more than control. Read its terms on who owns the domain and the data.

Refuse "unlimited inboxes" on shared servers with no tenant of your own. You cannot see what other customers do there.

The buyer's mail host changes reply rates. One operator's measured result (Nov 2026, 7,670 leads, Google Workspace inboxes): 1.29% human replies at Google-hosted companies. Microsoft 365 companies gave 0.33%, and security-gateway companies (Mimecast, Proofpoint) gave 0 of 139 replies. Placement and audience both cause the gap.

1. Tag each lead with its mail host before upload: `dig +short MX example.org`.
2. Send Google-hosted leads first while new inboxes ramp. Judge copy within one host group.

## Senders are real people

Give each inbox to a real team member who answers replies and takes the meeting. Use that person's real name as the display name. If one person sends from many inboxes, every inbox carries that name.

Do not invent sender personas. A made-up sender misleads the reader, fails a LinkedIn search, and in several countries breaks consumer and marketing law.

## Users per domain and localparts

Use 2 to 3 inboxes per domain (3 max) and one inbox per sender per domain. Localpart patterns for Jordan Lee:

| Pattern | Example |
|---|---|
| first | `jordan@getacme.com` |
| first.last | `jordan.lee@tryacme.com` |
| first + last initial | `jordanl@acmehq.com` |
| first initial + last | `jlee@meetacme.com` |

Do not send from role addresses (`sales@`, `info@`, `outreach@`). Filters score them as bulk mail.

Use a plain signature: name, title and company. Add the main site as text only if needed (`acme.com`, no link in step 1). Use no images and no link to the sending domain.

## The Admin SDK route (Google Workspace)

Create users with the Admin SDK Directory API. One command creates 30 users with no typos. The reference script is `reference/provision_users.py`.

### One-time setup (about 30 minutes)

1. Get a Google Workspace org with a super-admin. The sending domains join it as secondary domains.
2. In Google Cloud Console, create a project that the Workspace org owns, so access stays when staff change.
3. Enable the Admin SDK API in that project.
4. Create a service account and a JSON key. Store the key outside every repo, owner-only:
   ```bash
   mkdir -p ~/.config/inbox-fleet && chmod 700 ~/.config/inbox-fleet
   mv ~/Downloads/<key-file>.json ~/.config/outbound-playbook/sa.json
   chmod 600 ~/.config/outbound-playbook/sa.json
   ```
5. In Google Admin, open Security > Access and data control > API controls > Domain-wide delegation > Add new. Enter the client ID and two scopes:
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

The service account can create and suspend every user. Protect the key like a password. Never put it in a repo or a chat. Rotate it when anyone leaves.

### Per domain

1. Do a dry run. The script prints its plan only:
   ```bash
   python3 reference/provision_users.py --domain getacme.com \
     --users jordan:lee,casey:morgan
   ```
2. Apply. The script adds `getacme.com` as a secondary domain if needed, then creates the users:
   ```bash
   python3 reference/provision_users.py --domain getacme.com \
     --users jordan:lee,casey:morgan --apply
   ```
3. On a new domain, publish Google's verification TXT (see [A2](a2-dns-auth.md)). When it resolves, run step 2 again.
4. Each user gets a random temporary password and "change password at next login". The script writes the passwords to an owner-only file outside the repo. Send each through your password manager, then delete the file.
5. List the users to confirm:
   ```bash
   python3 reference/provision_users.py --domain getacme.com --list
   ```
6. Generate DKIM in the Admin console and publish it (see [A2](a2-dns-auth.md)).

Each user is a paid seat from the moment it exists, so create users after the domain has aged.

## Connecting inboxes to the sequencer

Connect each inbox by OAuth, the safer of the two methods.

| Method | How | When |
|---|---|---|
| OAuth (preferred) | "Connect Google" or "Connect Microsoft" in the sequencer; sign in as the user | Default |
| SMTP/IMAP with an app password | Turn on 2-step verification, then paste an app password in the sequencer | OAuth blocked, or bulk API connection |

1. Never give the sequencer the login password. You can revoke one OAuth token or app password and the user keeps access.
2. Create each app password as that user, after 2-step verification is on (Google Account > Security > 2-Step Verification > App passwords). It serves one user and one app.
3. For Google OAuth at scale, allow the sequencer's app for the whole org (Admin console > Security > API controls > App access control).
4. Keep app passwords in the sequencer and your password manager only. Pass them to scripts through an environment variable or a hidden prompt, as `reference/connect_smartlead.py` does.

### Microsoft 365 steps

1. Add the sending domain in Microsoft 365 admin center > Settings > Domains. Publish the records from [A2](a2-dns-auth.md).
2. Create users and assign licenses in the admin center, or through Microsoft Graph with an app that holds only `User.ReadWrite.All`.
3. Keep tenant security defaults and MFA on.
4. Connect each inbox through Microsoft OAuth. It works with MFA, so you need no SMTP AUTH or app passwords.
5. Turn on DKIM in the Defender portal (see [A2](a2-dns-auth.md)).

## Cost math

Prices read Nov to Dec 2026:

| Item | 10 inboxes, 4 domains | 30 inboxes, 12 domains (10 live + 2 spare) |
|---|---|---|
| Domains (`.com` at $11.81 a year) | $47.24 a year, $3.94 a month | $141.72 a year, $11.81 a month |
| Inboxes, Google Workspace flexible ($8.40) | $84 a month | $252 a month |
| Inboxes, reseller ($3.50) | [$35 a month] | [$105 a month] |
| Sequencer | Smartlead Base $39 | Smartlead Pro $94 |
| Verifier | about $6 (1,500 new contacts) | about $17 (4,400 new contacts) |
| Placement tests | optional, GlockApps Essential $59 | GlockApps Essential $59 |
| Total a month (Workspace route) | about $133 (+$59 with GlockApps) | about $434 |
| Total a month (reseller route) | about $84 | about $287 |
| Cold sends a month (20 a day x 22 working days) | 4,400 | 13,200 |
| Cost per 1,000 sends | about $30 [$19] | about $33 [$22] |

Notes:

- Month 1 costs the full amount with no cold sends, because of the 21-day warmup.
- Annual Workspace billing ($7.00) cuts seat cost by about 17%, but locks seats for 12 months.
- [C3](c3-pricing.md) gives full pricing with sources.

## Checklist

- [ ] Route chosen from your list's mail-host mix
- [ ] Every inbox belongs to a real team member; 2 to 3 per domain
- [ ] Plain signature, no images, no link to the sending domain
- [ ] Service account key outside the repo, mode 600
- [ ] Users must change password at next login
- [ ] Inboxes connected by OAuth, or app password with 2-step verification
- [ ] Microsoft tenants keep security defaults and MFA on

Next: [A4. Warmup](a4-warmup.md)
