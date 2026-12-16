# C1. Automation and agents

The stack in this playbook runs a few small jobs every day: checks on DNS, blocklists and caps, a reply watcher, reports, and a CRM sync. A small server runs them on a schedule. Claude Code agents do the drafting, checking and reporting, with people approving every send and every purchase.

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

- Keep every secret in `~/.config/outbound-playbook/env`, mode 600, outside the repo.
- Use a separate API key per job where the vendor allows it, named for the job.
- Use the smallest scope: the CRM export job needs a `read` key only.
- Never print keys in logs. Smartlead takes its key as a URL parameter, so never log full request URLs.
- Rotate a key when someone leaves, or when a key may have been exposed.

### Alerts

Send alerts to a channel your team reads:

| Option | Env vars | Setup |
|---|---|---|
| Your own Telegram bot to your own chat | `TELEGRAM_BOT_TOKEN`, `ALERT_CHAT_ID` | Create a bot with @BotFather, send it one message, read your chat ID from `getUpdates` |
| Slack incoming webhook | `SLACK_WEBHOOK_URL` | Slack app > Incoming Webhooks > add to a channel |

Use a separate bot for alerts. Do not reuse a public FAQ bot.

```bash
# test a Telegram alert (token and chat ID come from the env file)
set -a; . ~/.config/outbound-playbook/env; set +a
curl -s "https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/sendMessage" \
  -d chat_id="$ALERT_CHAT_ID" -d text="alert test from outbound server"
```

## The schedule

All times UTC. The order matters: checks run before the caps change, and reports run after the checks.

| Time (UTC) | Job | Script | What it does | Alerts on |
|---|---|---|---|---|
| 06:30 daily | DKIM watch | `reference/dkim_watch.py run --apply` | Checks each domain's DKIM record, compares it with the last known key | Missing or changed key |
| 06:45 daily | Domain health | `reference/health_check.sh` | MX, SPF, DMARC, DKIM present; Spamhaus DBL and SURBL lookups | Any failed check |
| Every 5 min | Reply poll | your own script (webhook preferred) | Pulls new replies, labels them, alerts on hot ones | Positive, question, referral |
| 12:40 daily | Blocklist check | `reference/health_check.sh --blocklists-only` | Second DBL and SURBL pass after the morning sends | New listing |
| 13:00 daily | Campaign report | your own script | Sends, bounces, replies per campaign and per domain | Bounce over 3% on 200+ sends |
| Mon 07:00 | Weekly domain report | your own script | Reply rate per domain vs fleet, placement, listings | Domain 40%+ under fleet on 300+ sends |
| Every 6 h | CRM export | `reference/chainrm_client.py contacts --all` | Read-only export of ChainBD contacts for reports | Export fails or count drops sharply |

The same block lives in `reference/crontab.example`:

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

`jobs/` is where your team's own scripts go (reply poll, reports). The `reference/` scripts are starting points.

Install it:

```bash
crontab -l > /tmp/cron.bak 2>/dev/null || true
crontab reference/crontab.example
crontab -l
```

### Replies: webhook first, poll as backup

A webhook is faster than polling. Smartlead can call your URL on each `EMAIL_REPLY` event. Host a small HTTPS endpoint on the server, check a shared secret on every call, label the reply and alert. Keep the 5-minute poll as a safety net, and make sure only one of the two acts on each reply (store a "handled" ID).

### Job rules

1. Every job has a `--dry-run` or default dry-run mode. Run it dry first after any change.
2. Every job writes a log line per run with the time and the result.
3. A job that fails sends one alert, not one per minute. Keep state of the last alert.
4. A job that changes live settings (caps, pauses) writes what it changed and how to undo it.
5. Jobs that could spend money or send messages do not exist on the server. Those stay with people.

## How Claude Code agents run the work

Claude Code can do most of the routine work in this stack: draft copy, score it, build lists, check DNS, read reports, triage replies, and keep the CRM tidy. The skills in `skills/` ([C2](c2-claude-skills.md)) give it the procedures. The rules below keep people in charge of what leaves the building.

### Division of work

| Work | Agent | Person |
|---|---|---|
| Draft cold email copy and Telegram first lines | Yes | Approves before load |
| Score copy against the checklist ([A7](a7-copy-checklist.md)) | Yes | Reads the score table |
| Build and verify lead lists | Yes | Approves list source and size |
| DNS record plan for a new domain | Yes (dry run) | Applies at the registrar, or approves `--apply` |
| Buy domains, mailboxes, plans, credits | No | Always |
| Create accounts with vendors | No | Always |
| Start a campaign | No | Always |
| Send a Telegram message | Queues a draft | Approves in ChainBD |
| Reply triage | Labels and drafts answers | Sends answers to hot replies |
| Weekly health review | Runs checks, writes the summary | Decides on rests and rotations |

### The gates

1. **Dry run first.** Every script and every agent action that writes starts as a dry run. The agent shows the plan: which records, which leads, which settings. A person reads it.
2. **Reviewer gate on copy.** No copy loads into a sequencer until it passes two checks: the scorer (automatic points, banned patterns, links in step 1) and a second agent that reads the copy cold, with only the checklist and the list description. The second agent does not see the first agent's reasoning, so it does not inherit its blind spots.
3. **Approval for every send.** Email campaigns start only when a person clicks start. Telegram messages from agents go to the ChainBD outreach queue, and a person approves them in the app. API keys cannot approve a ChainBD send; the endpoint returns 403.
4. **Approval for every spend.** Domains, mailboxes, plan upgrades, data credits, placement tests: the agent prepares an itemised cost table, and a person places the order.
5. **Read-only keys for analysis.** An agent that reads reports gets a `read` key in ChainBD and the narrowest key the sequencer allows. Keys with write rights stay with the jobs that need them.

### Example: agent prompt for a weekly review

```text
Run the deliverability-health-check skill for all domains in state/domains.txt.
Dry run only. Do not change caps or pause anything.
Output: one table per domain (auth records, DBL, SURBL, bounce rate 7d,
reply rate 28d vs fleet, seed placement 14d) and a list of proposed actions
with the evidence for each. I will approve actions one by one.
```

### Logging

- The agent writes what it did to a dated log file in the repo's `logs/` (ignored by git) or your team's ops notes.
- Every change to a live system has a line: what, when, before, after, who approved.
- Sends and spends are logged by the vendor (sequencer, ChainBD message log, billing). Check those logs match your notes weekly.

### Session-end routine

At the end of each agent session:

1. List every change made to live systems, with the approval for each.
2. List anything left half done and the exact next step.
3. Confirm no secret was written to the repo: run `gitleaks detect --no-git --source .`.
4. Update the skill if a step was wrong or missing, so the next run starts from the fix.
5. Note any new pitfall in the skill's Pitfalls section.

## Failure modes to plan for

| Failure | Effect | Guard |
|---|---|---|
| Server down | No alerts, no checks | An external uptime ping on a heartbeat URL, or a daily "all jobs ran" message |
| Vendor API down | Jobs fail | Keep the last good state; alert once; do not act on missing data |
| Key revoked or expired | 401s | Alert names the job and the key name |
| Webhook and poll both act on one reply | Double alert or double CRM entry | Store handled reply IDs |
| Agent misreads a report | Wrong action proposed | Evidence required next to every proposed action; person approves |

Next: [C2. Claude Code skills](c2-claude-skills.md)
