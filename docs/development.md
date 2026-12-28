# Development

How to set up, run and test the dashboard. What it does is in the [README](../README.md), and the reasons behind the design are in [design.md](design.md).

## First-time setup

1. **Create a fine-grained personal access token** at <https://github.com/settings/personal-access-tokens/new>:
   - Resource owner: your account
   - Repository access: *Only select repositories*, then pick `malinfossum/malinfossum`
   - Permissions: *Repository permissions* → *Contents* → *Read and write*. Nothing else.
   - Expiration: 1 year (small blast radius, less rotation churn)
2. **Add the token as a repo secret** in `profile-dashboard`: Settings → Secrets and variables → Actions → New repository secret, named `PROFILE_README_TOKEN`.
3. **Add the markers** to `malinfossum/README.md` where the dashboard should appear:
   ```html
   <!-- DASHBOARD:START -->
   <!-- DASHBOARD:END -->
   ```
4. **Tag at least one repo** with the `featured` topic on GitHub (repo page → About gear → Topics).
5. **Run the workflow once by hand:** Actions → *Update dashboard* → *Run workflow*.
6. **Set a calendar reminder** about a month before the token expires.

The workflow then runs every night. An afternoon run is the backstop for a late or dropped one.

## Token rotation

1. Create a new fine-grained token with the same scope and permission as before.
2. Update the `PROFILE_README_TOKEN` secret in this repo.
3. Run *Update dashboard* by hand and confirm it succeeds.
4. Revoke the old token at <https://github.com/settings/personal-access-tokens>.

## Local setup

```bash
python -m venv .venv
source .venv/Scripts/activate   # Windows (Git Bash)
# .venv\Scripts\Activate.ps1    # Windows (PowerShell)
# source .venv/bin/activate     # macOS / Linux

pip install -e ".[dev]"
```

Set the token as the environment variable `PROFILE_README_TOKEN`. Every run needs it, dry runs included. Never commit it.

## Run

```bash
# Dry run: prints the generated block, writes nothing
python -m src.main --repo malinfossum/malinfossum --dry-run

# Real run against a local README
python -m src.main --repo malinfossum/malinfossum --readme-path ./path/to/README.md

# Also feature a repo from another org (repeatable)
python -m src.main --repo malinfossum/malinfossum --readme-path ./path/to/README.md \
  --feature-repo wendhq/wend
```

## Options in detail

**Groups.** `--group KEY=NAME,NAME` takes the keys `play`, `focus`, `wellbeing`, `momentum` and `love`. The rows follow the order the flags are given. A featured repo in no group is skipped with a warning, and so is a name that matches no featured repo. A group with no match left gets no row.

**Line length.** Every project line has to fit on one line of the desktop profile page: the repo name plus the first sentence of its GitHub description, 72 characters at most together. A longer one fails the run and says how many characters to cut, so the README is never rewritten with a wrapping line. Only the first sentence is shown, so the rest of the description can be as long as it likes.

**Team projects.** They never count as upstream contributions. A PR is dropped when GitHub marks me as an owner, member or collaborator on its repo, so a team repo on a teammate's account stays out without being named anywhere. GitHub works this out from my access today, not when the PR merged: if an upstream project later makes me a collaborator, its PRs drop out too. Org membership is only visible when it is public, so an org where my membership is private still needs `--exclude-owner`.

**Star badges.** `--assets-dir` gets one file per distinct count. Repos on the same count share a badge, and an unchanged count rewrites nothing. Badges no repo uses any more are deleted on the next run. The SVG carries transparent padding so the badge lands on the text's optical center: see [design.md](design.md).

## Tests and lint

```bash
ruff check
ruff format --check
pytest
```

## Folder layout

| File | Responsibility |
|---|---|
| `src/github_client.py` | Talks to the GitHub API. Returns plain dicts. |
| `src/stats.py` | Pure aggregation. Counts repos, groups featured repos. Filters forks and archived repos. |
| `src/renderer.py` | Composes Markdown sections. Escapes user-supplied strings. |
| `src/readme_writer.py` | Replaces content between markers in the target README. Idempotent. |
| `src/main.py` | Top-down orchestrator. Wires everything together. |

**The renderer never calls the API, and stats never format strings.** New features add new functions, and nothing existing gets rewritten.
