#!/usr/bin/env bash
# Create (or restore) one buggy branch per demo scenario.
#
# WHY A BRANCH PER TICKET, RATHER THAN ONE BUGGY main
#
# A maintenance lifecycle starts from a repository STATE, and "the state this bug lives in" should be
# something you can name, point a ticket at, hand to a codespace, and open a pull request against. With
# every scenario sharing one branch none of that is expressible: two runs race on the same base, a merged
# fix silently disarms the next demo, and the PR's base is whatever the default branch happens to be.
#
# So each ticket gets `bug/<id>` at the tagged baseline. The lifecycle is then honest end to end —
#
#     bug/lgr-101  →  ticket names it  →  agent_fix/… is cut from it  →  PR is opened against it
#                  →  a human merges   →  bug/lgr-101 is now FIXED    →  this script re-arms it
#
# — and the branches are independent, so a merged fix cannot disturb another scenario.
#
#   ./scripts/arm_demo_branches.sh            # create/restore all of them locally and on the remote
#   ./scripts/arm_demo_branches.sh --check    # report which are armed, which have been fixed
#   ./scripts/arm_demo_branches.sh --local    # do not touch the remote
set -uo pipefail
cd "$(dirname "$0")/.."

TAG="${DEMO_BASELINE_TAG:-demo-baseline}"
REMOTE="${DEMO_REMOTE:-origin}"
MODE="${1:-}"

git rev-parse -q --verify "refs/tags/$TAG" >/dev/null || {
  echo "no $TAG tag — fetch it first:  git fetch $REMOTE --tags"; exit 1; }
BASE=$(git rev-parse "$TAG^{}")          # ^{} → the COMMIT, not the annotated tag object

# The ticket ids come from the manifest, so adding a ticket adds its branch with no edit here.
PY_BIN="${PYTHON:-python3}"
ids=$("$PY_BIN" -c 'import json;print(" ".join(t["id"].lower() for t in json.load(open(".demo/tickets/manifest.json"))["tickets"]))' 2>/dev/null)
[ -z "${ids:-}" ] && { echo "could not read .demo/tickets/manifest.json"; exit 1; }

if [ "$MODE" = "--check" ]; then
  printf "%-14s %-10s %s\n" branch state note
  for id in $ids; do
    b="bug/$id"
    if ! git rev-parse -q --verify "refs/heads/$b" >/dev/null; then
      printf "%-14s %-10s %s\n" "$b" absent "run this script to create it"
    elif [ "$(git rev-parse "$b")" = "$BASE" ]; then
      printf "%-14s %-10s %s\n" "$b" ARMED "at the baseline — the defect is present"
    else
      printf "%-14s %-10s %s\n" "$b" moved "a fix was merged; re-arm before demoing it again"
    fi
  done
  exit 0
fi

for id in $ids; do
  b="bug/$id"
  git branch -f "$b" "$BASE" >/dev/null 2>&1
  echo "  armed $b at ${BASE:0:8}"
done

if [ "$MODE" != "--local" ]; then
  # force-with-lease would refuse after someone merges a fix into the branch, which is exactly when this
  # needs to run. These branches are demo fixtures whose only correct state is the baseline.
  for id in $ids; do git push -q --force "$REMOTE" "bug/$id:bug/$id" 2>/dev/null && echo "  pushed bug/$id"; done
fi

echo
echo "the defects these branches carry:"
PYTHON="${PYTHON:-python3}" ./scripts/verify_demo.sh --quiet && echo "  all 8 present, shipped suite green"
