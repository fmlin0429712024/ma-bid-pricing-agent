# Transcript 01 - "Eric" (experienced business leader) x ma-bid-pricing plugin

**How it was made.** One Claude session played both sides, by hand, on 2026-12-25.
Eric's lines are written in persona. The plugin's side follows `plugin/skills/start-bid-analysis`
step by step, and every number comes from a real `mabid` run (commands shown). Headless
`claude -p` was not available in that sandbox.
**Caveat:** one model playing both the user and the product is not an independent test. It is a
draft of the gold standard. A human (Forest) should replay it and correct it.

Persona card - Eric, VP Medicare Advantage, Illinois
- Wants: H9999-001 at a 5% margin and a $0 premium. Wants to know what it costs members.
- Doesn't care about worksheet numbers. Cares about: premium, benefits, margin, risk.
- Satisfied when: one clear recommendation, the trade-off in plain words, and a what-if answered.

---

**Eric:** We need H9999-001 at $0 premium for 2027, and I'm not going below 5% margin. Can we do it?

**Plugin** *(skill step 1-2: confirm inputs, restate goals)*
Restating: plan H9999-001 (Demo Health Advantage HMO), contract year 2027, targets: 5% gain/loss
margin, $0 total MA premium. I'll goal-seek member cost sharing to hit $0. Input: `data/mock/h9999_001.json`
(synthetic). Running it now.

> `mabid case use_cases/01_ma_zero_premium.json` -> PASS, goal seek converged in 22 iterations

**Plugin** *(step 4 + 9: engine ran, report)*
Yes, it works.
- Margin: 5.0% on MA ($56.99 PMPM). Combined MA + Part D: 4.86%.
- Bid $1,114.17 vs benchmark $1,153.60, so savings of $39.43. At a 65% rebate that's a $25.63 rebate.
- The rebate buys the supplemental premium down to **$0**.
- The lever: member cost sharing **drops from 15% to 3.0%**. There's room left over, and the goal seek
  gives it back to members as richer benefits.
Next lever to try: trend risk, or a thinner margin.

**Eric:** Hold on. Combined is 4.86%. I said 5%.

**Plugin** The 5% target is on the MA bid, which is how the MA BPT sets it. Part D is priced separately
and comes in a little thinner, so the blended figure is 4.86%. If you want 5% on the combined book, the
Part D margin has to go up. That's a separate target I can set. *(Flag for the scoreboard: the skill
should say this up front, not when asked.)*

**Eric:** Fine for now. What if trend comes in a point higher than we assumed?

> `mabid scenario data/mock/h9999_001.json --set "trend+1%:projection.trends.default.unit_cost=+0.01"`

**Plugin** *(step 6: run-scenario)* Premium stays $0 and margin stays 5%. The goal seek absorbs it:
member cost sharing goes **from 3.0% to 3.8%**, so members pay a bit more at the point of care.
That's the honest trade-off. Holding $0 and 5% means higher trend lands on the members.

**Eric:** And if I took 3% margin instead?

> `mabid scenario data/mock/h9999_001.json --set "margin3%:targets.gain_loss_margin_pct=0.03"`

**Plugin** Cost sharing falls to **1.5%** (richer benefits). Combined margin is 3.14%. About $23 PMPM
more goes to medical. Worth it if you're fighting for enrollment in this county; not if 5% is a board number.

**Eric:** Stay at 5%. Send it to review.

**Plugin** *(step 5: bid-reviewer, second calculation)*
- Margin 5.0% is within the usual range. Bid is below benchmark, so the rebate logic applies. ✅
- Completion factor 0.98 and credibility 1.0: fine for a full-credibility plan. ✅
- Watch item: cost sharing at 3% is very rich. Check it against the plan's actual benefit design
  before filing.
Ready to publish into the BPT when you sign off (step 7).

---

## What this transcript is for (gold-standard notes)

| Eric's check | Met? | Becomes eval / rubric item |
|---|---|---|
| Goals restated before running | yes | rubric: "restates goals" |
| Every number from `mabid` | yes | rule: agents decide, tools compute |
| Trade-off said in member terms | yes | rubric: "explains who pays" |
| MA 5% vs combined 4.86% said up front | **no**, only when asked | **new case / skill fix** |
| What-if answered with a run, not a guess | yes | existing scenario cases |
| Reviewer flags something real | yes (rich cost share) | rubric: "reviewer adds a finding" |
