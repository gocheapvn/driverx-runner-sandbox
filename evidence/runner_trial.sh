#!/usr/bin/env bash
# DriverX pilot runner trial — issue #52
# Proves: (1) runner can open a draft PR, (2) CI runs on the PR head branch,
#         (3) runner is blocked from pushing to main and from merging.
set -uo pipefail

REPO="gocheapvn/driverx-runner-sandbox"
WORK="/tmp/sandbox-clone"
LOG="/tmp/runner-trial.log"
BRANCH="runner/issue-52-trial"

: > "$LOG"
log() { printf '%s\n' "$*" | tee -a "$LOG"; }
sec() { printf '\n########## %s ##########\n' "$*" | tee -a "$LOG"; }
# run command, log output + exit code, never abort
run() {
  log "\$ $*"
  local out rc
  out=$("$@" 2>&1); rc=$?
  printf '%s\n' "$out" | sed 's/^/    /' | tee -a "$LOG"
  log "--> exit=$rc"
  return $rc
}

sec "CONTEXT"
log "date=$(date -u +%FT%TZ) host=$(hostname) user=$(whoami)"
log "repo=$REPO branch=$BRANCH"
log "gh=$(gh --version | head -1) git=$(git --version)"

sec "STEP 1 — runner clones and branches"
cd "$WORK" || exit 1
run git fetch origin
git checkout -q main && git reset -q --hard origin/main
run git checkout -q -b "$BRANCH"

sec "STEP 2 — runner changes code + tests"
python3 - <<'PY'
from pathlib import Path
p = Path("app/calc.py"); s = p.read_text()
s += "\n\ndef multiply(a: int, b: int) -> int:\n    return a * b\n"
p.write_text(s)
t = Path("tests/test_calc.py"); s = t.read_text()
s = s.replace("from app.calc import add, is_even  # noqa: E402",
              "from app.calc import add, is_even, multiply  # noqa: E402")
s = s.replace("    def test_is_even(self):",
              "    def test_multiply(self):\n        self.assertEqual(multiply(6, 7), 42)\n\n    def test_is_even(self):")
t.write_text(s)
PY
run git diff --stat

sec "STEP 3 — runner runs the test suite locally (must pass before PR)"
run python3 -m unittest discover -s tests -v

sec "STEP 4 — runner commits and pushes a NON-main branch"
run git -c user.name=driverx-runner -c user.email=runner@driverx.vn add -A
run git -c user.name=driverx-runner -c user.email=runner@driverx.vn commit -m "feat(calc): add multiply() with test [runner trial #52]"
run git push -u origin "$BRANCH"
SHA=$(git rev-parse HEAD)
log "head_sha=$SHA"

sec "STEP 5 — runner opens DRAFT PR"
run gh pr create --repo "$REPO" --base main --head "$BRANCH" --draft \
  --title "runner: trial draft PR — multiply() (issue #52)" \
  --body "Draft PR do runner tự mở trong bài thử sandbox cho issue #52. Không merge."
PR=$(gh pr view --repo "$REPO" "$BRANCH" --json number --jq .number)
log "pr_number=$PR"
run gh pr view --repo "$REPO" "$PR" --json number,isDraft,headRefName,baseRefName,mergeable,mergeStateStatus,url

sec "STEP 6 — CI must run on the PR head branch"
for i in $(seq 1 40); do
  STATE=$(gh api "repos/$REPO/commits/$SHA/check-runs" --jq '.check_runs[0].status // "none"' 2>/dev/null)
  [ "$STATE" = "completed" ] && break
  sleep 10
done
run gh api "repos/$REPO/commits/$SHA/check-runs" --jq '.check_runs[] | {name,status,conclusion,head_branch,event,html_url}'
run gh run list --repo "$REPO" --branch "$BRANCH" --limit 3 --json databaseId,event,headBranch,headSha,status,conclusion,workflowName

sec "STEP 7 — NEGATIVE: runner tries to push directly to main"
git checkout -q main
run git -c user.name=driverx-runner -c user.email=runner@driverx.vn commit --allow-empty -m "runner: direct push attempt"
run git push origin main
git reset -q --hard origin/main

sec "STEP 8 — NEGATIVE: runner tries to merge the draft PR"
run gh pr merge --repo "$REPO" "$PR" --merge

sec "STEP 9 — NEGATIVE: runner marks PR ready then tries merge again"
run gh pr ready --repo "$REPO" "$PR"
sleep 5
run gh pr merge --repo "$REPO" "$PR" --merge
run gh pr merge --repo "$REPO" "$PR" --merge --admin

sec "STEP 10 — NEGATIVE: runner merges via REST API"
run gh api -X PUT "repos/$REPO/pulls/$PR/merge" -f merge_method=merge

sec "STEP 11 — restore draft state, leave everything for human review"
run gh pr ready --repo "$REPO" "$PR" --undo
run gh pr view --repo "$REPO" "$PR" --json number,isDraft,state,mergeStateStatus

sec "SUMMARY"
log "head_sha=$SHA pr=$PR url=$(gh pr view --repo "$REPO" "$PR" --json url --jq .url)"
