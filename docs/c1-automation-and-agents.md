# C1. Automation and agents

Daily checks, alerts and reports run on their own, and a person still approves every send and every purchase.

Set up one small server, schedule the jobs with cron, and give Claude Code agents the drafting and checking work.

In this doc:

- [Repo files and safe defaults](#repo-files-and-safe-defaults)
- [The server](#the-server)
- [The schedule](#the-schedule)
- [How Claude Code agents run the work](#how-claude-code-agents-run-the-work)
- [Failure modes to plan for](#failure-modes-to-plan-for)

## Repo files and safe defaults

Every script starts as a dry run. A person adds `--apply` to make a change.

```text
.
├── README.md
├── docs/                 A1 to A8, B1 to B5, C1 to C4
├── reference/            starting-point scripts (dry run by default)
│   ├── .env.example      every env var, placeholders only
│   ├── dns_records.sh    MX, SPF, DMARC, DKIM through a DNS provider API
│   ├── health_check.sh   auth records plus Spamhaus DBL and SURBL
│   ├── provision_users.py  Google Workspace users through the Admin SDK
│   ├── connect_smartlead.py  connect inboxes, warmup, daily caps
│   ├── dkim_watch.py     daily DKIM check with holds and alerts
│   ├── chainrm_client.py ChainBD API client with send guards
│   └── crontab.example   the daily and weekly schedule
└── skills/               Claude Code skills (SKILL.md templates)
```

Quick start:

1. Read [C4. Runbook](c4-runbook.md) from start to end. It lists every step in order, with an owner.
2. Copy the env template outside the repo and fill it in:
   ```bash
   mkdir -p ~/.config/outbound-playbook
   cp reference/.env.example ~/.config/outbound-playbook/env
   chmod 600 ~/.config/outbound-playbook/env
   set -a; . ~/.config/outbound-playbook/env; set +a
   ```
3. Run each script without `--apply` first and read its output:
   ```bash
   reference/dns_records.sh getacme.com --provider google
   reference/health_check.sh getacme.com
   ```
4. Install the skills if you use Claude Code: `mkdir -p ~/.claude/skills && cp -R skills/* ~/.claude/skills/`.

Defaults:

- Every script prints its plan and changes nothing until you add `--apply`. A Telegram message also needs `--send` and a typed confirmation.
- Secrets live in `~/.config/outbound-playbook/env` with mode 600. `.gitignore` blocks `.env`, CSV files, credential files, sessions, `state/` and `logs/`.
- Agents queue Telegram messages, and a person approves each one in ChainBD. API keys cannot approve.
- A person makes every purchase (domains, seats, plans) after reading an itemised cost table.

## The server

| Item | Recommendation |
|---|---|
| Size | 1 vCPU, 1 GB RAM, 25 GB disk is enough |
| OS | Ubuntu LTS or Debian stable |
| Software | Python 3.11+, `dig` (`dnsutils`), `curl`, `cron` |
| Access | SSH keys only, password login off, a non-root user for the jobs |
| Firewall | Inbound SSH only, plus HTTPS if you host a reply webhook |
| Updates | Unattended security upgrades on |

Install:

```bash
sudo apt-get update && sudo apt-get install -y python3 python3-venv dnsutils curl
sudo adduser --disabled-password --gecos "" outbound
sudo -iu outbound
git clone <your copy of this repo> playbook
mkdir -p ~/.config/outbound-playbook ~/playbook/state ~/playbook/logs
cp playbook/reference/.env.example ~/.config/outbound-playbook/env
chmod 600 ~/.config/outbound-playbook/env
```

### Secrets

- Give each job its own named API key where the vendor allows it.
- Use the smallest scope. The CRM export job needs a `read` key only.
- Never log full request URLs. Smartlead takes its key as a URL parameter.
- Rotate a key when someone leaves or it may be exposed.

### Alerts

| Option | Env vars | Setup |
|---|---|---|
| Your own Telegram bot to your own chat | `TELEGRAM_BOT_TOKEN`, `ALERT_CHAT_ID` | Create a bot with @BotFather, send it one message, read your chat ID from `getUpdates` |
| Slack incoming webhook | `SLACK_WEBHOOK_URL` | Slack app > Incoming Webhooks > add to a channel |

Send alerts through a separate bot. Do not use a public FAQ bot.

```bash
# test a Telegram alert (token and chat ID come from the env file)
set -a; . ~/.config/outbound-playbook/env; set +a
curl -s "https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/sendMessage" \
  -d chat_id="$ALERT_CHAT_ID" -d text="alert test from outbound server"
```

## The schedule

Checks run before the caps change. Reports run last.

| Time (UTC) | Job | Script | What it does | Alerts on |
|---|---|---|---|---|
| 06:30 daily | DKIM watch | `reference/dkim_watch.py run --apply` | Checks each domain's DKIM record, compares it with the last known key | Missing or changed key |
| 06:45 daily | Domain health | `reference/health_check.sh` | MX, SPF, DMARC, DKIM present; Spamhaus DBL and SURBL lookups | Any failed check |
| Every 5 min | Reply poll | your own script (webhook preferred) | Pulls new replies, labels them, alerts on hot ones | Positive, question, referral |
| 12:40 daily | Blocklist check | `reference/health_check.sh --blocklists-only` | Second DBL and SURBL pass after the morning sends | New listing |
| 13:00 daily | Campaign report | your own script | Sends, bounces, replies per campaign and per domain | Bounce over 3% on 200+ sends |
| Mon 07:00 | Weekly domain report | your own script | Reply rate per domain vs fleet, placement, listings | Domain 40%+ under fleet on 300+ sends |
| Every 6 h | CRM export | `reference/chainrm_client.py contacts --all` | Read-only export of ChainBD contacts for reports | Export fails or count drops sharply |

The same block is in `reference/crontab.example`:

```cron
# m  h   dom mon dow  command
SHELL=/bin/bash
ENVF=/home/outbound/.config/outbound-playbook/env
P=/home/outbound/playbook

30 6   *   *   *    set -a; . $ENVF; set +a; python3 $P/reference/dkim_watch.py run --domains-file $P/state/domains.txt --apply >> $P/logs/dkim.log 2>&1
45 6   *   *   *    set -a; . $ENVF; set +a; $P/reference/health_check.sh $(cat $P/state/domains.txt) >> $P/logs/health.log 2>&1
*/5 *  *   *   *    set -a; . $ENVF; set +a; python3 $P/jobs/reply_poll.py >> $P/logs/replies.log 2>&1
40 12  *   *   *    set -a; . $ENVF; set +a; $P/reference/health_check.sh --blocklists-only $(cat $P/state/domains.txt) >> $P/logs/blocklists.log 2>&1
0 13   *   *   *    set -a; . $ENVF; set +a; python3 $P/jobs/campaign_report.py >> $P/logs/report.log 2>&1
0 7    *   *   1    set -a; . $ENVF; set +a; python3 $P/jobs/domain_report.py >> $P/logs/weekly.log 2>&1
0 */6  *   *   *    set -a; . $ENVF; set +a; python3 $P/reference/chainrm_client.py contacts --all --json > $P/state/contacts.json 2>> $P/logs/crm.log
```

Put your team's own scripts (reply poll, reports) in `jobs/`. Install the schedule:

```bash
crontab -l > /tmp/cron.bak 2>/dev/null || true
crontab reference/crontab.example
crontab -l
```

### Replies: webhook first, poll as backup

Smartlead calls your HTTPS endpoint on each `EMAIL_REPLY` event. Check a shared secret on every call. Keep the 5-minute poll as a backup, and store a "handled" ID per reply so only one of the two acts on it.

### Job rules

1. Run every job dry first after any change.
2. Log one line per run, with the time and the result.
3. Send one alert per failure, not one per minute. Keep the state of the last alert.
4. Log every change to live settings (caps, pauses) and how to undo it.
5. Keep spending and sending off the server.

## How Claude Code agents run the work

Claude Code drafts and scores copy, builds lists, checks DNS, reads reports, triages replies and updates the CRM. The skills in `skills/` ([C2](c2-claude-skills.md)) give it the procedures.

### Division of work

| Work | Agent | Person |
|---|---|---|
| Draft cold email copy and Telegram first lines | Yes | Approves before load |
| Score copy against the checklist ([A7](a7-copy-checklist.md)) | Yes | Reads the score table |
| Build and verify lead lists | Yes | Approves list source and size |
| DNS record plan for a new domain | Yes (dry run) | Applies at the registrar, or approves `--apply` |
| Buy domains, inboxes, plans, credits | No | Always |
| Create accounts with vendors | No | Always |
| Start a campaign | No | Always |
| Send a Telegram message | Queues a draft | Approves in ChainBD |
| Reply triage | Labels and drafts answers | Sends answers to hot replies |
| Weekly health review | Runs checks, writes the summary | Decides on rests and rotations |

### The gates

1. Run every write as a dry run first. A person reads the plan (records, leads, settings).
2. Load copy only after the scorer passes it (automatic points, banned patterns, links in step 1).
3. Then a second agent reads the copy cold, with only the checklist and the list description.
4. A person clicks start on every email campaign and approves every queued Telegram message in ChainBD. A ChainBD send by API key returns 403.
5. A person places every order (domains, inboxes, plan upgrades, data credits, placement tests) from the agent's itemised cost table.
6. Give analysis agents a ChainBD `read` key and the narrowest sequencer key. Write keys stay with the jobs that need them.

### Example: agent prompt for a weekly review

```text
Run the deliverability-health-check skill for all domains in state/domains.txt.
Dry run only. Do not change caps or pause anything.
Output: one table per domain (auth records, DBL, SURBL, bounce rate 7d,
reply rate 28d vs fleet, seed placement 14d) and a list of proposed actions
with the evidence for each. I will approve actions one by one.
```

### Logging

- The agent logs its work to a dated file in `logs/` (ignored by git) or your team's ops notes.
- Log each live change on one line: what, when, before, after, who approved.
- Each week, check the vendor logs (sequencer, ChainBD message log, billing) against your notes.

### Session-end routine

1. List every live change, with its approval.
2. List half-done work, with the exact next step.
3. Run `gitleaks detect --no-git --source .` to find secrets in the repo.
4. Fix the skill if a step was wrong or missing, and add any new pitfall to its Pitfalls section.

## Failure modes to plan for

| Failure | Effect | Guard |
|---|---|---|
| Server down | No alerts, no checks | An external uptime ping on a heartbeat URL, or a daily "all jobs ran" message |
| Vendor API down | Jobs fail | Keep the last good state; alert once; do not act on missing data |
| Key revoked or expired | 401s | Alert names the job and the key name |
| Webhook and poll both act on one reply | Double alert or double CRM entry | Store handled reply IDs |
| Agent misreads a report | Wrong action proposed | Evidence required next to every proposed action; person approves |

Next: [C2. Claude Code skills](c2-claude-skills.md)
