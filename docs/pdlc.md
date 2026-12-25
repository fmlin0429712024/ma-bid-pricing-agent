# PDLC: how this product is decided, built and measured

PDLC asks *is it worth building, and is it working?* SDLC asks *is it built right?*
Here SDLC is the light engine inside the loop; the loop itself is the product decision.

```mermaid
flowchart LR
  idea["Idea<br/>problem written"] --> hyp["Hypothesis issue<br/>metric, pass line, kill line"]
  hyp --> build["Build<br/>PR + CI runs the scoreboard"]
  build --> rel["Release<br/>versioned plugin"]
  rel --> use["Users try it<br/>ops log: runs, cost"]
  use --> score["Scoreboard<br/>score per version"]
  score --> dec{"Decide<br/>decision log"}
  dec -- continue / pivot --> hyp
  dec -- kill --> retire["Retire"]
  classDef pdlc fill:#EEEDFE,stroke:#534AB7,color:#3C3489
  classDef sdlc fill:#E1F5EE,stroke:#0F6E56,color:#085041
  class hyp,score,dec pdlc
  class build,rel sdlc
```

Purple = PDLC evidence. Teal = light SDLC engine.

## Each step, and the artifact that proves it

| Step | Question | Artifact you can open |
|---|---|---|
| Idea | Is there a real problem? | Problem statement (README "The idea") |
| Hypothesis | What do we believe, and how would we know? | GitHub issue, label `hypothesis`: metric, pass line, kill line, cheapest test |
| Build | Is the change built right? | PR; CI runs tests + the code-graded scoreboard; a score drop blocks the merge |
| Release | Can people get it? | A versioned, installable plugin (local "CD", no cloud) |
| Users try it | Do they use it, and what does it cost? | Ops log: runs, outcomes, API cost |
| Scoreboard | Is it good, by segment? | `evals/` results per version (MA / Part D, deterministic / judgment) |
| Decide | Continue, pivot or kill? | `docs/decisions.md`, one line per round |
| Retire | When do we stop? | A kill line in the decision log, with the evidence |

## The scoreboard, inside Build

```mermaid
flowchart LR
  change["Skill or prompt change"] --> run["Run eval cases"]
  run --> code["Code-graded<br/>numbers vs engine / CMS BPT"]
  run --> judge["Model-graded<br/>rubric judge"]
  judge -- "disagree, off-menu,<br/>no progress" --> human["Human review"]
  human -- "becomes a labelled case" --> run
  code --> board["Scoreboard<br/>per version, per segment"]
  judge --> board
  board -- "drop" --> block["Change blocked"]
  board -- "hold or rise" --> merge["Merge candidate"]
```

Free code-graded cases run in CI on every PR. Model-graded and human-graded runs are manual (they cost money).
