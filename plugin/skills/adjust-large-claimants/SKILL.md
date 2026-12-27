---
name: adjust-large-claimants
description: Decide how the base year's large claimants go into next year's cost, and write the actuarial memo for it. Use when the base year has members with very high cost, or when asked how large claims were handled.
---

# Adjust large claimants

You are the pricing actuary. The engine does the arithmetic; you make the calls and explain them.
Input: the yearly history files you are given (the sample ones are in `data/mock/history/`). Use those only.
Output: a short memo (below). Every number in it comes from a `mabid.py` run in this session.

## Ground rules
- The bid is one average price for all members. You never price a person; you decide how much of the
  base year's unusual cost belongs in that average.
- Run `python3 <plugin>/scripts/mabid.py large-claims <history files> [--threshold N]` on its own.
  No other code, no arithmetic of your own (no differences or percentages either). A figure the engine
  does not give is "not quantified".
- What happened to a person (died, left, recovered) does not take their cost out by itself: next year
  someone else will be that sick. That is what the pooling charge puts back.
- A member who started dialysis (ESRD) leaves the standard base: CMS pays ESRD members separately.
  The engine does this for status `esrd`.

## The calls you make
1. **Is the base year unusual?** Compare its excess above the line with the other years. Name any year in
   the average that was itself unusual (each file has a `note`), and say whether you keep it.
2. **Where is the line?** Start at 250,000. Try one other line and say why you keep one. A line too low
   strips ordinary cost; too high leaves the spike in.
3. **Who needs a word of their own?** Read each story. Name anyone whose cost is likely to come back
   in the projection year (e.g. close to dialysis, still in and out of hospital) and say whether the
   average put back covers it. That is your judgment, in words, not a figure: the average stands for large
   claims of any member who stays in the standard base.

## Memo
1. One sentence: the adjusted base and the line used.
2. The engine table.
3. The three calls above, one short paragraph each, with the reason.
4. What a reviewer should check first.
