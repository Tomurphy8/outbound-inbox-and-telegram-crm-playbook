# A7. Cold email copy checklist

Every email that loads scores 8 of 10 or better and passes the step-1 rules that protect your domains.

Score each draft on 10 points, apply the house rules, and judge versions on replies and meetings.

In this doc:

- [The 10 points](#the-10-points)
- [Five script types](#five-script-types)
- [House rules](#house-rules)
- [Step-1 deliverability rules](#step-1-deliverability-rules)
- [Scoring procedure](#scoring-procedure)
- [Example emails (payments company context)](#example-emails-payments-company-context)

## The 10 points

An email goes live at 8 of 10 or better. A script checks six points and a person checks four.

| # | Point | How to pass | Checked by |
|---|---|---|---|
| 1 | Under 65 words | Count the body before the sign-off. 45 or fewer is better. | Script |
| 2 | A strong frontend offer | A free or low-cost first step to the main product. Examples: a sample, an audit, a teardown, a benchmark, a trial. | Person |
| 3 | One industry, one persona | One segment and one buyer role per list. Never mix heads of payments and CFOs. | Person |
| 4 | Casual and easy to read | Like a note to a coworker, reading grade about 5 to 8 | Script |
| 5 | Subject of 1 to 3 words, lowercase | `payout fees`, `chargebacks`. No emoji, numbers or spam words. | Script |
| 6 | Preview text that earns the open | The first line (the preview) carries the offer, a specific pain or a researched fact | Script |
| 7 | Spintax on every sentence | One spin block every 3 to 5 words, on small words only. Never spin numbers, names or variables. | Script |
| 8 | Proof from their own industry | Same-industry proof, or none. Other-industry proof reads as "they did not look us up". | Person |
| 9 | Offer tied to a pain the persona has now | So specific that nobody else emails them about it this week | Person |
| 10 | Personalization only where it sells | A researched line that sells the offer (what they process, a new market). Never "saw your post". | Script (partly) |

## Five script types

Write a version for each type that fits what you have. Test them side by side and put volume behind the one that books meetings.

| You have | Script | Shape |
|---|---|---|
| A strong case study in their industry | Lead magnet plus case study | "We wrote a short playbook for {{company_name}} on how [peer type] cut [metric]. Want it?" |
| A free or low-cost first step | One-line free offer | "Interested in a free [deliverable] for {{company_name}}?" plus a PS with proof |
| A strong offer and a guarantee you will honour | Direct offer plus guarantee | Offer, terms of the guarantee, one ask |
| A pain only your market feels | Pain point plus solution | Name the pain in their words, one line on the fix, one ask |
| A signal you can see and a fix for it | Touchpoint plus observed issue | One fact you observed, why it costs them, the fix |

## House rules

1. No em dashes or en dashes.
2. Plain words. No "leverage", "synergy", "seamless", "robust", "unlock", "empower", "game-changer", "cutting-edge".
3. A removal line in every step: `Reply "no" and I won't follow up.`
4. Every claim traces to a source you can show: a case study, a public number, a signed reference. No invented clients, numbers or results.
5. At most 5 variables per email, at most 3 per sentence, none used twice, none inside a spin block.
6. Every variable needs a 100% fill rate. Where a field is empty, write the sentence to read without it, or split the list into two campaigns. With no first name, drop the greeting.
7. No AI-written first lines. Use AI to pull one fact, then put it into a fixed template a person wrote. Practitioner figures (self-reported): AI-written first lines got 0.27% replies. Real data in a fixed template got 14.5%, against 1% to 3% without it.
8. The real sender signs with their real name.
9. Disclose any partnership or referral relationship.
10. Make one small ask: "worth a look?", "mind if I send it?". No "15 minutes" or calendar links in step 1.

## Step-1 deliverability rules

Email providers notice the same text in thousands of inboxes, and step 1 carries the most risk.

| Rule | Severity |
|---|---|
| No link, image or HTML. A bare domain like `acme.com` counts as a link. | Fail |
| No "15 minutes", "click here" or "100% guaranteed" | Fail |
| One spin block every 3 to 5 words | Warn |
| Short numbers: `100k`, not `$100,000`; `6k`, not `6,069` | Warn |
| Ask with a one-line question, not a time slot | Warn |
| A subject of 2+ words has a spin block | Warn |
| Versions in one campaign differ in layout (paragraph count, PS or no PS) | Warn |

Steps 2 and 3 can carry one link on your main domain if the reader needs it.

## Scoring procedure

1. Pick the segment, the persona and the frontend offer (points 2, 3, 9).
2. Pick the script type.
3. Write the first line (the preview) first.
4. Write the rest. Cut to under 65 words, then try for 45.
5. Add spintax to every sentence.
6. Run the automatic checks. The `cold-email-checklist` skill in `skills/` scores points 1, 4, 5, 6, 7, 10 and the step-1 rules. These two commands catch most failures:
   ```bash
   # Words in the body (first spin option only), before the sign-off
   sed -E 's/\{([^|}]*)\|[^}]*\}/\1/g' email.txt | sed '/^Reply "no"/,$d' | wc -w
   # Links, dashes, banned asks
   perl -CSD -ne 'print "$.: $_" if /https?:\/\/|www\.|\.com\b|<a |\x{2013}|\x{2014}|15 min|click here/i' email.txt
   ```
7. Note pass or fail and one reason for each judged point (2, 3, 8, 9).
8. Pass at 8 of 10, with every house rule and every "Fail" rule met.
9. A second person or a reviewer agent reads it filled for 3 real leads ([C1](c1-automation-and-agents.md)).

## Judging versions

1. Run 2 versions of step 1 per campaign.
2. Judge a version at about 1,000 people reached. Earlier reads are noise.
3. Compare people per positive reply and meetings held. Under 500 people per positive reply is good.
4. Compare within one mail-host group (Google-hosted or Microsoft-hosted leads, [A3](a3-inboxes.md)).
5. Replace the loser with a version that tests one idea, such as a new offer or proof line.
6. When a winner fades over several weeks, reword it in the same framework.

## Example emails (payments company context)

Acme sells payout infrastructure. The persona is the head of payments operations at a mid-size marketplace.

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

Check: 34 words before the sign-off (first options). No link. Lowercase 2-word subject with a spin block. The offer is in the first line. No numbers or variables are spun.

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

Check: 37 words before the sign-off. No link, and no number claims. Add a proof line only from a named peer in the same industry, with a source.

## Checklist

- [ ] Under 65 words; first line carries the offer or pain
- [ ] Subject 1 to 3 words, lowercase, spun
- [ ] No link, image or HTML in step 1
- [ ] Removal line in every step
- [ ] Variables at 100% fill, max 5
- [ ] 8 of 10 or better, reviewed on 3 filled examples

## Source

The 10 points come from a public practitioner course by @coldemailchris (Oct 2026). Figures from that course and related posts are self-reported.

Next: [A8. Reply handling and attribution](a8-reply-handling-and-attribution.md)
