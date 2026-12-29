# RFC-WD-020: Build and test pull requests from a clean checkout

- **Date:** 29 December 2026 (Africa/Johannesburg)
- **Environment:** DEV (branch `chg-wd-ci-pr-check`)
- **Base:** `origin/main` `98590a390f4779d10860418a9a20b4778632f364`

## Purpose and files

Add a check that builds and tests every pull request to `main` from a fresh checkout.

- `.github/workflows/pr-check.yml`: runs on pull requests to `main` and when started manually. It fails if local-only files are present, builds the site with `python3 build.py`, checks that the generated files match the commit, verifies the geographic data checksums and runs all tests with `python -m pytest -q`. Only the pinned test runner is installed, because the site builder uses the Python standard library and one test is collected by pytest only.
- `.github/CODEOWNERS`: assigns `/.github/` to `@GrokForum`.
- `changes/RFC-WD-020.md`: this record.
- `STATUS.md`: adds this change to the status table.

The workflow has read-only contents permission, a 20-minute timeout and one concurrency group per pull request. It does not deploy and uploads no artifacts.

This repository publishes through GitHub Pages directly from the root of `main` and has no deployment workflow. The checkout and Python actions are therefore pinned to the commit hashes of `actions/checkout` v4.4.0 and `actions/setup-python` v5.6.0. Publishing, the site files and `_config.yml` are unchanged.

## Repository settings

Observed on 29 December 2026, before applying these settings:

- Ruleset `28832718`, `main: no force-push or deletion`, is active on `main`, with no bypass actors.
- No required status check and no classic branch protection are configured on `main`.
- Fork pull-request workflow approval is `first_time_contributors`.

Settings to apply:

1. **Required status check on `main`:** `pr-check / build-and-test`, reported by GitHub Actions (integration ID `15368`).
2. **Approval for fork and outside-contributor workflow runs:** `all_external_contributors`, which requires approval for all external contributors.
3. **No force pushes or deletion on `main`:** keep existing ruleset `28832718` unchanged; the new ruleset repeats both restrictions.
4. **Administrator bypass, with no required approving review:** repository administrators (repository role ID `5`) may bypass only the new ruleset, and only through a pull request. Neither ruleset requires a pull-request review or a code-owner review. The existing ruleset still prevents force pushes and deletion for everyone.

## Apply settings

Run only after merge, and after `pr-check / build-and-test` has passed on this change. Run in a separate shell.

```bash
set -euo pipefail
# Save the existing ruleset names in a temporary file.
rulesets_file=$(mktemp)
trap 'rm -f "$rulesets_file"' EXIT
gh api repos/GrokForum/watch-directory/rulesets --paginate --jq '.[].name' > "$rulesets_file"
if grep -Fxq 'main: required pull-request check' "$rulesets_file"; then
  echo "Ruleset already exists; not creating a duplicate." >&2
  exit 1
fi
gh api --method POST repos/GrokForum/watch-directory/rulesets --input - <<'JSON'
{
  "name": "main: required pull-request check",
  "target": "branch",
  "enforcement": "active",
  "conditions": {
    "ref_name": {
      "include": ["refs/heads/main"],
      "exclude": []
    }
  },
  "bypass_actors": [
    {
      "actor_id": 5,
      "actor_type": "RepositoryRole",
      "bypass_mode": "pull_request"
    }
  ],
  "rules": [
    {
      "type": "required_status_checks",
      "parameters": {
        "strict_required_status_checks_policy": false,
        "do_not_enforce_on_create": false,
        "required_status_checks": [
          {
            "context": "pr-check / build-and-test",
            "integration_id": 15368
          }
        ]
      }
    },
    { "type": "non_fast_forward" },
    { "type": "deletion" }
  ]
}
JSON

gh api --method PUT repos/GrokForum/watch-directory/actions/permissions/fork-pr-contributor-approval \
  -f approval_policy=all_external_contributors
```

## Verify settings

Run after this change is on `main`, so that `CODEOWNERS` is read from `main`.

```bash
set -euo pipefail
gh api repos/GrokForum/watch-directory/branches/main --jq '.protected'
gh api repos/GrokForum/watch-directory/rules/branches/main --jq '.[].type' | sort -u
gh api repos/GrokForum/watch-directory/rulesets --paginate --jq '.[] | select(.name == "main: required pull-request check" or .name == "main: no force-push or deletion") | .id' |
  while read -r id; do
    gh api repos/GrokForum/watch-directory/rulesets/"$id" --jq '{id,name,enforcement,conditions,bypass_actors,rules}'
  done
gh api repos/GrokForum/watch-directory/actions/permissions/fork-pr-contributor-approval
gh api repos/GrokForum/watch-directory/branches/main/protection 2>&1 || true
gh api "repos/GrokForum/watch-directory/codeowners/errors?ref=main"
gh api repos/GrokForum/watch-directory/actions/workflows --jq '.workflows[] | {name,path,state}'
```

Expected results:

- `main` is protected (`true`).
- Active rule types on `main` are `deletion`, `non_fast_forward` and `required_status_checks`. There is no `pull_request` rule.
- Ruleset `28832718` is active with `deletion` and `non_fast_forward` and no bypass actors.
- `main: required pull-request check` is active and matches the configuration above.
- Fork pull-request approval is `{"approval_policy":"all_external_contributors"}`.
- Classic branch protection returns `Branch not protected`.
- `CODEOWNERS` errors are empty.
- `Pull request check` is active.

After this change merges normally, verify that merge:

```bash
set -euo pipefail
PULL_NUMBER=$(gh api repos/GrokForum/watch-directory/pulls --method GET -f state=closed -f base=main -f head=GrokForum:chg-wd-ci-pr-check --jq '.[0].number')
HEAD_SHA=$(gh api repos/GrokForum/watch-directory/pulls/"$PULL_NUMBER" --jq .head.sha)
gh api repos/GrokForum/watch-directory/commits/"$HEAD_SHA"/check-runs --jq '.check_runs[] | select(.name == "pr-check / build-and-test") | {name,status,conclusion}'
gh api repos/GrokForum/watch-directory/pulls/"$PULL_NUMBER" --jq '{merged,merged_at,merge_commit_sha}'
```

Expected: the check completed with `success`, and `merged` is `true`. Do not merge by using administrator bypass during this verification.

If any setting differs, correct it before relying on it. Record the applied settings and verification results in a follow-up entry in `changes/`.

## Repository settings applied after merge

Applied on 29 December 2026 at 15:10 SAST, after pull request #20 was squash-merged as `4eb84bbe799ef52d0584332a3fd02df73b4b2e01`. The settings below were read back through the API.

The active ruleset `main: required pull-request check` (id 30795745) applies to `main`:

- It requires the status check `pr-check / build-and-test` from GitHub Actions. The strict policy is off, so a branch does not have to be up to date with `main` before merging.
- It blocks force pushes and deletion.
- The repository administrator role can bypass only this ruleset, and only through a pull request.

The ruleset has no pull-request review rule and does not require a code-owner review.

The existing ruleset `main: no force-push or deletion` (id 28832718) remains active on `main` and has no bypass actors, so force pushes and deletion are blocked for everyone, including administrators.

Approval is required before workflows run for all pull requests from forks by external contributors (`all_external_contributors`; previously only first-time contributors, `first_time_contributors`).

`.github/CODEOWNERS` on `main` has no errors. Pull request #20 was merged normally after `pr-check / build-and-test` succeeded, before these settings were applied. The GitHub Pages deployment for the merge commit succeeded.

## Rollback

Disable the new ruleset first, then revert this change with a forward commit. The existing ruleset `28832718` remains in place.

```bash
set -euo pipefail
ID=$(gh api repos/GrokForum/watch-directory/rulesets --paginate --jq '.[] | select(.name == "main: required pull-request check") | .id')
test -n "$ID"
gh api repos/GrokForum/watch-directory/rulesets/"$ID" |
  jq '{name, target, enforcement: "disabled", bypass_actors, conditions, rules}' |
  gh api --method PUT repos/GrokForum/watch-directory/rulesets/"$ID" --input -
gh api --method PUT repos/GrokForum/watch-directory/actions/permissions/fork-pr-contributor-approval \
  -f approval_policy=first_time_contributors
```
