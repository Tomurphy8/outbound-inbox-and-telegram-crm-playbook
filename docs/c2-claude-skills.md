# C2. Claude Code skills

Claude Code follows your team's own procedures for domains, checks, copy, Telegram campaigns and replies.

Edit the five skill templates in `skills/`, install them, and run each one by name or by task.

## The five skills

### inbox-fleet-provisioning
Sets up sending domains and inboxes:

- DNS records (MX, SPF, DKIM, DMARC).
- Google Workspace users (Admin SDK), 2-step verification, app passwords or OAuth.
- The sequencer connection, warmup and the first health check.

It runs `reference/dns_records.sh`, `reference/provision_users.py` and `reference/connect_smartlead.py` as dry runs until a person adds `--apply`. It stops before any purchase with an itemised cost table. Use it to add a domain or inboxes, or replace a burned domain. Detail: [A1](a1-domains.md) to [A4](a4-warmup.md).

### deliverability-health-check
Runs the daily and weekly checks:

- Auth records present and correct, and the DKIM key unchanged.
- Spamhaus DBL and SURBL status.
- Bounce and unsubscribe rates against the kill-switch limits, and reply rate per domain against the fleet.
- Seed placement and Google Postmaster status.

It writes one table per domain and proposed actions with evidence. A person changes caps and pauses campaigns. Detail: [A6](a6-deliverability-monitoring.md).

### cold-email-checklist
Scores copy against the 10-point checklist: word count, offer, one persona, reading level, subject line, preview line, spintax, same-industry proof, persona-level pain, useful personalisation. It adds the step-1 rules (plain text, no links, no images) and house style. Copy must score 8 of 10 and pass every hard rule before it loads. Detail: [A7](a7-copy-checklist.md).

### outreach-campaign
Runs a Telegram campaign through ChainBD for people who know you or asked to hear from you:

1. Build the list from tags.
2. Remove everyone tagged `do-not-contact`.
3. Check the live thread for each person.
4. Draft a personal first line for each person.
5. Queue the drafts through `POST /outreach/queue` for a person to approve in the app.

It sends one message and one follow-up after 4 to 7 days, then stops. It logs every touch with a `campaign:` tag. Detail: [B3](b3-api.md) to [B5](b5-telegram-outreach-rules.md).

### reply-triage
Gives every reply one label: positive, question, referral, not now, negative, removal request, out of office, wrong person or unclear. Then it:

- Sends hot replies to a person within minutes.
- Drafts answers for review.
- Applies each removal request to the sequencer block list and the ChainBD `do-not-contact` tag the same day.
- Creates or updates the ChainBD contact and opportunity for each positive reply.

Detail: [A8](a8-reply-handling-and-attribution.md) and [B4](b4-email-to-telegram-handoff.md).

## Install

1. Open a terminal in the repo folder.
2. Copy the skills to your skills folder:

```bash
mkdir -p ~/.claude/skills && cp -R skills/* ~/.claude/skills/
ls ~/.claude/skills
```

3. Restart Claude Code.
4. Run a skill by name ("run the deliverability-health-check skill") or describe the task ("check our sending domains").

To share the skills with everyone who opens the project, copy them to its `.claude/skills/` folder.

```bash
mkdir -p .claude/skills && cp -R skills/* .claude/skills/
```

To check, ask Claude Code "which skills do you have for cold email?"

## The SKILL.md format

A skill is a folder with one `SKILL.md` file that teaches Claude Code a repeatable procedure. When a task matches the skill's description, Claude Code loads the file and follows the steps.

```text
~/.claude/skills/
  deliverability-health-check/
    SKILL.md
```

The file has YAML frontmatter, then the body:

```markdown
---
name: deliverability-health-check
description: Daily and weekly sending-domain checks (auth records, DKIM key,
  Spamhaus DBL, SURBL, bounce, unsubscribe and reply rates, seed placement,
  Postmaster). Use for "check our domains", "deliverability", "are we on a
  blocklist", "bounce rate is up", or the weekly health review.
---

# Deliverability health check

## When to Use
...

## Quick Reference
...

## Procedure
...

## Pitfalls
...

## Verification
...
```

| Part | What to put in it |
|---|---|
| `name` | Lower case, hyphens, same as the folder name |
| `description` | What the skill does, and the words people say that should load it |
| When to Use | A short list of situations |
| Quick Reference | Numbers, paths, commands and thresholds on one screen |
| Procedure | Numbered steps, exact commands, expected output |
| Pitfalls | Past mistakes and how to avoid them |
| Verification | Commands that prove the work is done, and the result each must show |

## Edit the skills for your team

Change these first:

| Item | Where | Example change |
|---|---|---|
| Domains and inbox names | inbox-fleet-provisioning, Quick Reference | Your sending domains and real sender names |
| Caps and kill-switch limits | deliverability-health-check, Quick Reference | Your bounce and complaint limits |
| Banned words and house style | cold-email-checklist, House rules | Your brand voice rules |
| Pipeline stage names and tags | outreach-campaign, reply-triage | Your stage IDs and tag scheme |
| Alert channel | all | Your Telegram chat or Slack channel |
| Who approves | all | A role ("the sales lead"), with no private contact details |

Rules for writing skills:

1. Test every command as written.
2. Put real outputs in the Procedure ("expected: `DKIM ok`") so a smaller model can tell success from failure.
3. Add a pitfall after each failed run.
4. Name env vars (`$SMARTLEAD_API_KEY`), never secret values.
5. Make every step that sends or spends say "stop and ask".
6. Keep each skill on one job. Link to other skills instead of copying their steps.

## Keep skills current

- Review each skill after an incident (a listing, a bounce spike, a wrong send).
- Check vendor numbers (plan limits, prices) each quarter and update the dates.
- Keep this repo as the source copy. Copy the skills to `~/.claude/skills/` after each change.

```bash
cp -R skills/* ~/.claude/skills/
```

Next: [C3. Pricing](c3-pricing.md)
