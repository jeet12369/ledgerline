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
  #
  # AND A FAILED PUSH HAS TO BE LOUD. This swallowed stderr and only printed on success, so when the
  # pushes failed for want of a credential the script still ended with "all 8 present, shipped suite
  # green" — true of the LOCAL branches and false of the ones a codespace clones. A run then started from
  # a stale remote branch, its devcontainer had none of the watch tooling, and the missing terminal
  # looked like a VS Code problem for an hour.
  failed=0
  for id in $ids; do
    if err=$(git push --force "$REMOTE" "bug/$id:bug/$id" 2>&1); then
      echo "  pushed bug/$id"
    else
      echo "  ✗ FAILED to push bug/$id — the remote branch is STALE and a codespace will clone the old one"
      echo "    $(echo "$err" | tail -1)"
      failed=1
    fi
  done
  if [ "$failed" = "1" ]; then
    echo
    echo "  the local branches are armed; the REMOTE ones are not. A push needs a credential —"
    echo "  GIT_ASKPASS=/path/to/askpass ./scripts/arm_demo_branches.sh"
    exit 1
  fi
fi

echo
echo "the defects these branches carry:"
PYTHON="${PYTHON:-python3}" ./scripts/verify_demo.sh --quiet && echo "  all 8 present, shipped suite green"
