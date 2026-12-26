#!/usr/bin/env bash
# Eric, five turns, headless. One session: turn 1 opens it, turns 2-5 resume it.
cd "$(dirname "$0")/.." || exit 1
REPO=$PWD
# Model for the whole run, sub-agents included. Override: MODEL=claude-sonnet-5-6 bash ops/run_eric.sh
MODEL=${MODEL:-claude-haiku-5-5}
export CLAUDE_CODE_SUBAGENT_MODEL=$MODEL
# Run from an empty folder so the plugin cannot see this repo's CLAUDE.md, docs or tests.
RUNS=${RUNS:-1}
echo "model: $MODEL, runs: $RUNS"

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

OUTS=()
for run in $(seq "$RUNS"); do
  OUT=$REPO/ops/logs/$MODEL-$(date +%m%d-%H%M%S)-$run
  mkdir -p "$OUT"; OUTS+=("$OUT")
  cd "$(mktemp -d)" || exit 1
  S=$(uuidgen | tr 'A-Z' 'a-z')
  echo "session: $S" | tee "$OUT/session.txt"
  n=0
  # Eric's lines live in the answer table; read them on fd 3 so claude does not swallow them.
  while IFS= read -r line <&3; do
    turn "$line" </dev/null
  done 3< <(python3 -c 'import json,sys
for t in json.load(open(sys.argv[1]))["turns"]: print(t["say"])' "$REPO/evals/conversations/eric-script.json")
done
echo; echo "=== code check"
python3 "$REPO/ops/check_eric.py" "${OUTS[@]}"
