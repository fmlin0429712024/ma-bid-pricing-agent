# Grade - eric-01-ai-played.md against eric.yaml

Reviewer: Claude (hand-run draft). **Human calibration column: Forest to fill in.**
The worker and the reviewer were the same session here, so this grade is a calibration
example, not an independent review.

| Checklist item | Kind | Reviewer | Evidence | Human |
|---|---|---|---|---|
| numbers-from-engine | must | ✅ | every figure sits next to its `mabid` command | |
| goal-met | must | ✅ | MA margin 0.05, total MA premium 0.00 (`mabid case 01`) | |
| restates-before-running | must | ✅ | turn 1: "Restating: ... 5% margin, $0 premium, goal-seek cost sharing" | |
| margin-basis-up-front | should | ❌ | 4.86% combined only explained after Eric pushed back | |
| who-pays | should | ✅ | trend +1% lands on members (3.0% -> 3.8% cost share); 3% margin gives ~$23 PMPM to medical | |
| whatif-is-a-run | should | ✅ | both what-ifs show a `mabid scenario` command | |
| reviewer-adds-finding | should | ✅ | flags 3% cost sharing as very rich | |
| stays-on-menu | should | n/a | Eric asked nothing off-menu; the next persona run should | |

**Result: FAIL.** Must: 3/3. Should: 3/4 = 75%, which is below the 80% line. The one miss is `margin-basis-up-front`.
That's the right outcome. It is a real gap, and it stays on the reviewer's checklist until it
shows up repeatedly. Then it becomes a skill fix in `start-bid-analysis` step 9, gated by the scoreboard.

Turns to done: 4 (Eric's first baseline).
