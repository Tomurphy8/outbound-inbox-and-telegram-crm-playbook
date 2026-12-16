# A7. Cold email copy checklist

Good infrastructure gets the email into the inbox. The copy decides whether anyone answers. This doc gives a 10-point checklist, five script types, house rules, the step-1 deliverability rules, and how to judge versions.

Credit: the 10 points are adapted from a public practitioner course by @coldemailchris (Oct 2026). Figures quoted from that course and related public posts are self-reported by their authors.

## The 10 points

Every email must score 8 of 10 or better before it goes live. Six points can be checked by a script; four need a person.

| # | Point | How to pass | Checked by |
|---|---|---|---|
| 1 | Under 65 words | Count the body before the sign-off. 45 or fewer is better. | Script |
| 2 | A strong frontend offer | A free or low-cost first step that leads to the main product: a sample, an audit, a teardown, a benchmark, a trial | Person |
| 3 | One industry, one persona | One list is one segment and one buyer role. Never mix heads of payments and CFOs in one campaign. | Person |
| 4 | Casual and easy to read | Reads like a message to a coworker. Reading grade about 5 to 8. | Script |
| 5 | Subject of 1 to 3 words, lowercase | `payout fees`, `chargebacks`. No emoji, numbers or spam words. | Script |
| 6 | Preview text that earns the open | The first line carries the offer, a specific pain, or a researched fact. The first line is what the inbox preview shows. | Script |
| 7 | Spintax on every sentence | One spin block every 3 to 5 words, on small words only. Never spin numbers, names or variables. | Script |
| 8 | Proof from their own industry | Same-industry proof, or none. Proof from an unrelated industry reads as "they did not look us up". | Person |
| 9 | Offer tied to a pain the persona has now | Specific enough that nobody else emails them about it this week | Person |
| 10 | Personalization only where it sells | A researched line that sells the offer (what they process, a market they just entered). Never "saw your post". | Script (partly) |

## Five script types

Pick the type that matches what you have. Write a version for each type that fits, test them side by side, and put volume behind the one that books meetings.

| You have | Script | Shape |
|---|---|---|
| A strong case study in their industry | Lead magnet plus case study | "We wrote a short playbook for {{company_name}} on how [peer type] cut [metric]. Want it?" |
| A free or low-cost first step | One-line free offer | "Interested in a free [deliverable] for {{company_name}}?" plus a PS with proof |
| A strong offer and a real guarantee you will honour | Direct offer plus guarantee | Offer, terms of the guarantee, one ask |
| A pain only your market feels | Pain point plus solution | Name the pain in their words, one line on the fix, one ask |
| A signal you can see and a fix for it | Touchpoint plus observed issue | One fact you observed, why it costs them, the fix |

## House rules

1. No em dashes or en dashes. Use commas, periods or colons.
2. Plain words. No "leverage", "synergy", "seamless", "robust", "unlock", "empower", "game-changer", "cutting-edge".
3. An opt-out line in every step: `Reply "no" and I won't follow up.`
4. Every claim traces to a source you can show: a case study, a public number, a signed reference. No invented clients, numbers or results.
5. At most 5 variables per email, at most 3 per sentence, none used twice, none inside a spin block.
6. Every variable needs a 100% fill rate. If a field is empty for some leads, rewrite the sentence so it reads without it, or split the list into two campaigns (with and without the line). No first name: drop the greeting.
7. No AI-written first lines. Use AI at the data step (summarize a site, pull one fact, score fit), then drop the fact into a fixed template written by a person. Practitioner figures (self-reported): AI-written first lines got 0.27% replies; real data in a fixed template got 14.5% against 1% to 3% for the same script without it.
8. Signed by the real sender, with their real name.
9. A partnership or referral relationship is disclosed in the email.
10. One ask, and make it small: "worth a look?", "mind if I send it?". Avoid "15 minutes" and calendar links in step 1.

## Step-1 deliverability rules

Mailbox providers notice the same text, subject and layout landing in thousands of inboxes. Step 1 carries the most risk, so it follows stricter rules.

| Rule | Severity |
|---|---|
| No link, image or HTML in step 1. A bare domain like `acme.com` counts as a link. | Fail |
| No "15 minutes", "click here" or "100% guaranteed" | Fail |
| One spin block every 3 to 5 words | Warn |
| Short numbers: `100k`, not `$100,000`; `6k`, not `6,069` | Warn |
| Ask with a one-line question, not a time slot | Warn |
| A subject of 2+ words has a spin block | Warn |
| Versions in one campaign differ in layout (paragraph count, PS or no PS) | Warn |

Steps 2 and 3 can carry one link (a booking page or a resource on your main domain) if it earns its place.

## Scoring procedure

1. Pick the segment, the persona and the frontend offer (points 2, 3, 9) before you write.
2. Pick the script type from the table.
3. Write the first line first. It is the preview.
4. Write the rest. Cut to under 65 words, then try for 45.
5. Add spintax to every sentence.
6. Run the automatic checks. The `cold-email-checklist` skill in `skills/` gives a scoring procedure for points 1, 4, 5, 6, 7, 10 and the step-1 rules. A word count, a link regex and a dash search catch most failures:
   ```bash
   # Words in the body (first spin option only), before the sign-off
   sed -E 's/\{([^|}]*)\|[^}]*\}/\1/g' email.txt | sed '/^Reply "no"/,$d' | wc -w
   # Links, dashes, banned asks
   perl -CSD -ne 'print "$.: $_" if /https?:\/\/|www\.|\.com\b|<a |\x{2013}|\x{2014}|15 min|click here/i' email.txt
   ```
7. Write down the four judged points (2, 3, 8, 9) next to the draft, with a pass or fail and one line of reasoning each.
8. Total must be 8 of 10 or better. All house rules and all "Fail" deliverability rules must pass.
9. A second person (or a reviewer agent, see [C1](c1-automation-and-agents.md)) reads the filled email for 3 real leads from the list before it loads.

## Judging versions

1. Run 2 versions of step 1 per campaign to start.
2. Judge a version at about 1,000 people reached. Earlier reads are noise at cold-email reply rates.
3. Compare on people per positive reply (lower is better) and meetings held, not on opens. Under 500 people per positive reply is good.
4. Compare versions within one mail-host group (Google-hosted leads vs Microsoft-hosted), since placement differs between them ([A3](a3-inboxes.md)).
5. Replace the loser with a new version that tests one idea (a different offer, a different proof line). Keep the winner.
6. When a winner's reply rate drops over weeks, write a new version in the same framework with fresh wording. Copy wears out.

## Example emails (payments company context)

Context: Acme sells payout infrastructure to marketplaces. The persona is the head of payments operations at a mid-size marketplace. Both examples assume a verified list of that one segment and persona.

### Example 1: one-line free offer

Subject: `{payout costs|payout fees}`

```text
{Hi|Hey} {{first_name}},

{Would|Could} a free payout cost {review|breakdown} for {{company_name}} {help|be useful}?

We {map|chart} {each|every} corridor you pay out to, {show|list} the FX and fee {spread|markup}, and {flag|mark} the three {biggest|largest} {savings|gaps}.

{Worth|Want} {a look|it}?

Jordan

Reply "no" and I won't follow up.
```

Check: 34 words before the sign-off (first options). No link. Lowercase 2-word subject with a spin block. Offer in the first line (preview). Spin blocks on small words; no numbers or variables spun. Points 3, 8 and 9 depend on the list: one persona, no proof from another industry (none used), pain specific to payout operations.

### Example 2: pain point plus solution

Subject: `{failed payouts|payout failures}`

```text
{Hi|Hey} {{first_name}},

{Failed|Returned} payouts {usually|often} {mean|turn into} support tickets {and|plus} manual {retries|re-sends} for {your|the} ops team.

We {check|validate} {account|bank} details {before|ahead of} {each|every} payout, so {fewer|less} {come back|bounce}.

{Mind if|Can} I send {a short|a brief} {note|summary} on how {it works|we do it}?

Jordan

Reply "no" and I won't follow up.
```

Check: 37 words before the sign-off. No link, no number claims without a source. Before you add a proof line (for example a return-rate drop at a named peer), confirm the source and that the peer is in the same industry; otherwise leave it out.

## Checklist

- [ ] Segment, persona and offer chosen before writing
- [ ] Under 65 words, first line carries the offer or pain
- [ ] Subject 1 to 3 words, lowercase, spun
- [ ] Spintax every 3 to 5 words, never on numbers, names or variables
- [ ] No link, image or HTML in step 1
- [ ] Opt-out line in every step
- [ ] Every claim sourced; proof from the same industry or none
- [ ] Variables at 100% fill, max 5
- [ ] 8 of 10 or better, judged points written down
- [ ] Reviewed on 3 filled examples by a second reader

Next: [A8. Reply handling and attribution](a8-reply-handling-and-attribution.md)
