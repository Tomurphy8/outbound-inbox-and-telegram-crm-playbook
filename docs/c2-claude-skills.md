# C2. Claude Code skills

A skill is a folder with a `SKILL.md` file that teaches Claude Code a repeatable procedure. When a task matches the skill's description, Claude Code loads the file and follows the steps, instead of improvising. Skills turn this playbook into something an agent can run the same way every time.

This repo ships five skills in `skills/`. They are templates: read them, change the numbers and names to your team's, then install them.

## The five skills

### inbox-fleet-provisioning
Sets up sending domains and mailboxes end to end: DNS records (MX, SPF, DKIM, DMARC), Google Workspace users through the Admin SDK, 2-step verification and app passwords or OAuth, the sequencer connection, warmup settings and the first health check. It uses `reference/dns_records.sh`, `reference/provision_users.py` and `reference/connect_smartlead.py`, all in dry-run mode until a person adds `--apply`. It stops before any purchase and hands the person an itemised cost table. Use it when you add a domain, add inboxes, or replace a burned domain. Detail: [A1](a1-domains.md) to [A4](a4-warmup.md).

### deliverability-health-check
Runs the daily and weekly checks: auth records present and correct, DKIM key unchanged, Spamhaus DBL and SURBL status, bounce and unsubscribe rates against the kill-switch limits, reply rate per domain against the fleet, seed placement, and Google Postmaster status. It outputs one table per domain and a list of proposed actions with the evidence for each. It never changes caps or pauses campaigns on its own. Detail: [A6](a6-deliverability-monitoring.md).

### cold-email-checklist
Scores cold email copy against the 10-point checklist: word count, offer, one persona, reading level, subject line, preview line, spintax, same-industry proof, persona-level pain, and useful personalisation. It adds the step-1 deliverability rules (plain text, no links, no images) and the house style rules. Copy must score 8 of 10 and pass every hard rule before it loads. Detail: [A7](a7-copy-checklist.md).

### outreach-campaign
Runs a Telegram campaign through ChainBD for people who know you or asked to hear from you: build the list from tags, filter out `do-not-contact`, check the live thread for each person, draft a personal first line per person, queue the drafts through `POST /outreach/queue`, and leave approval to a person in the app. Cadence: one message, one follow-up after 4 to 7 days, then stop. It logs every touch with a `campaign:` tag. Detail: [B3](b3-api.md) to [B5](b5-telegram-outreach-rules.md).

### reply-triage
Labels every reply (positive, question, referral, not now, negative, removal request, out of office, wrong person, unclear), routes hot replies to a person within minutes, drafts answers for review, applies removal requests to the sequencer block list and the ChainBD `do-not-contact` tag the same day, and creates or updates the ChainBD contact and opportunity for positive replies. Detail: [A8](a8-reply-handling-and-attribution.md) and [B4](b4-email-to-telegram-handoff.md).

## Install

1. Open a terminal in the repo folder.
2. Copy the skills into your personal skills folder:

```bash
mkdir -p ~/.claude/skills && cp -R skills/* ~/.claude/skills/
ls ~/.claude/skills
```

3. Restart Claude Code so it reads the new skills.
4. Run a skill by name ("run the deliverability-health-check skill") or describe the task ("check our sending domains"). Claude Code matches the request to the skill's description.

To share skills with a whole team through one repo, put them in the project's `.claude/skills/` folder instead. Everyone who opens the project in Claude Code gets them.

```bash
mkdir -p .claude/skills && cp -R skills/* .claude/skills/
```

Check: ask Claude Code "which skills do you have for cold email?" It should name the skills you installed.

## The SKILL.md format

Each skill is a folder named after the skill, with one `SKILL.md` file:

```text
~/.claude/skills/
  deliverability-health-check/
    SKILL.md
```

The file starts with YAML frontmatter, then the body:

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
| `description` | What the skill does and the phrases that should trigger it. Claude Code reads this to decide when to load the skill, so include the words people actually say |
| When to Use | The situations, in a short list |
| Quick Reference | The numbers, paths, commands and thresholds on one screen |
| Procedure | Numbered steps with exact commands and the output to expect |
| Pitfalls | Mistakes that happened before, and how to avoid them |
| Verification | How to prove the work is done: commands and the result each must show |

## Edit the skills for your team

Change these before first use:

| Item | Where | Example change |
|---|---|---|
| Domains and inbox names | inbox-fleet-provisioning, Quick Reference | Your sending domains and real sender names |
| Caps and kill-switch limits | deliverability-health-check, Quick Reference | Your bounce and complaint limits |
| Banned words and house style | cold-email-checklist, House rules | Your brand voice rules |
| Pipeline stage names and tags | outreach-campaign, reply-triage | Your stage IDs and tag scheme |
| Alert channel | all | Your Telegram chat or Slack channel |
| Who approves | all | Name the role ("the sales lead"), not a person's private contact |

Rules for good skills:

1. Write commands that run as written. Test each one.
2. Put real outputs in the Procedure ("expected: `DKIM ok`"), so a smaller model can tell success from failure.
3. Add a pitfall each time a run goes wrong. That is how the skill improves.
4. Keep secrets out. Skills name env vars (`$SMARTLEAD_API_KEY`), never values.
5. Keep approvals explicit: every step that sends or spends says "stop and ask".
6. Keep each skill on one job. Link to the other skills rather than copying their steps.

## Keep skills current

- Review each skill after any incident (a listing, a bounce spike, a wrong send).
- Re-read vendor numbers (plan limits, prices) every quarter, and update the dates in the skill.
- Keep the skills in this repo as the source copy, and copy them to `~/.claude/skills/` after each change.

```bash
cp -R skills/* ~/.claude/skills/
```

Next: [C3. Pricing](c3-pricing.md)
