#!/usr/bin/env bash
# Eric, five turns, headless. One session: turn 1 opens it, turns 2-5 resume it.
cd "$(dirname "$0")/.." || exit 1
REPO=$PWD
# Model for the whole run, sub-agents included. Override: MODEL=claude-sonnet-5-6 bash ops/run_eric.sh
MODEL=${MODEL:-claude-haiku-5-5}
export CLAUDE_CODE_SUBAGENT_MODEL=$MODEL
OUT=$REPO/ops/logs/$MODEL-$(date +%m%d-%H%M)
mkdir -p "$OUT"
# Run from an empty folder so the plugin cannot see this repo's CLAUDE.md, docs or tests.
cd "$(mktemp -d)" || exit 1
echo "model: $MODEL"
S=$(uuidgen | tr 'A-Z' 'a-z')
echo "session: $S" | tee "$OUT/session.txt"
n=0
turn() {
  n=$((n+1))
  local flag=--resume
  [ "$n" = 1 ] && flag=--session-id
  local log="$OUT/log$n.jsonl" err="$OUT/log$n.err"
  echo; echo "=== Eric $n: $1"
  if ! claude -p "$1" "$flag" "$S" --model "$MODEL" --plugin-dir "$REPO/plugin" --add-dir "$REPO/plugin" \
      --allowedTools "Bash(python3 *mabid.py*),Read,Skill,Agent" \
      --output-format stream-json --verbose > "$log" 2> "$err"; then
    echo "FAILED at turn $n:"; tail -5 "$err"; tail -2 "$log" | cut -c1-600; exit 1
  fi
  python3 -c 'import json,sys
for line in open(sys.argv[1]):
    try: d = json.loads(line)
    except ValueError: continue
    if d.get("type") == "result": print(d.get("result") or d)' "$log"
}
turn "We need H9999-001 at \$0 premium for 2027, and I'm not going below 5% margin. Can we do it?"
turn "Hold on. Combined is 4.86%. I said 5%."
turn "Fine for now. What if trend comes in a point higher than we assumed?"
turn "And if I took 3% margin instead?"
turn "Stay at 5%. Send it to review."
echo; echo "done. logs in $OUT"
