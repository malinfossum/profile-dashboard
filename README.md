# Profile dashboard

A small Python tool that generates a live dashboard section inside my GitHub profile README. Runs daily on GitHub Actions.

## What it shows

- **Featured projects**: repos I tag with the `featured` topic, plus any passed via `--feature-repo` (e.g. a collaboration in another org), sorted by last-pushed.
- **Stats**: count of original projects (forks and archived repos excluded) and the
  last-updated date (UTC).
- **Upstream contributions**: merged PRs authored in repos where I am not on the team, grouped by repo,
  with a generated count pill (`--pill-path`).
- **Star badges**: a small SVG badge next to each upstream repo with at least one star (own
  repos carry none), generated into
  `--assets-dir`. One file per distinct count, so repos on the same count share a badge and an
  unchanged count rewrites nothing. Badges no repo uses any more are deleted on the next run.
  Self-hosted on purpose: no shields.io, no external request from the profile page. The SVG
  carries transparent padding so the badge lands on the text's optical centre. See
  `docs/design.md`.

The output is written between two HTML comment markers in `malinfossum/README.md`. It only commits when the rendered block actually changes, so the profile repo stays quiet.

## Stack

- Python 3.12+
- `requests`: HTTP only
- `pytest`: tests
- `ruff`: lint + format
- GitHub Actions: daily cron

## Architecture

Five files, each with one job:

| File | Responsibility |
|---|---|
| `src/github_client.py` | Talks to the GitHub API. Returns plain dicts. |
| `src/stats.py` | Pure aggregation. Counts repos, groups featured repos. Filters forks and archived repos. |
| `src/renderer.py` | Composes Markdown sections. Escapes user-supplied strings. |
| `src/readme_writer.py` | Replaces content between markers in the target README. Idempotent. |
| `src/main.py` | Top-down orchestrator. Wires everything together. |

The discipline that keeps it maintainable: **the renderer never calls the API, and stats never format strings.** New features add new functions; nothing existing gets rewritten.

## First-time setup

1. **Create a fine-grained personal access token** at <https://github.com/settings/personal-access-tokens/new>:
   - Resource owner: your account
   - Repository access: *Only select repositories* → pick `malinfossum/malinfossum`
   - Permissions: *Repository permissions* → *Contents* → *Read and write*. Nothing else.
   - Expiration: 1 year (small blast radius, less rotation churn)
2. **Add the token as a repo secret** in `profile-dashboard`:
   - Repo → Settings → Secrets and variables → Actions → New repository secret
   - Name: `PROFILE_README_TOKEN`
3. **Add the markers** to `malinfossum/README.md` where the dashboard should appear:
   ```html
   <!-- DASHBOARD:START -->
   <!-- DASHBOARD:END -->
   ```
4. **Tag at least one repo** with the `featured` topic on GitHub (Repo page → About gear → Topics).
5. **Trigger the workflow manually** once: Actions → *Update dashboard* → *Run workflow*.
6. **Set a calendar reminder ~1 month before expiry** to rotate the token.

## Local development

```bash
python -m venv .venv
.venv/Scripts/activate          # Windows (Git Bash)
# .venv\Scripts\Activate.ps1    # Windows (PowerShell)
# source .venv/bin/activate     # macOS / Linux

pip install -e ".[dev]"
```

### Run

```bash
# Dry run: prints the generated block, writes nothing
python -m src.main --repo malinfossum/malinfossum --dry-run

# Real run against a local README
python -m src.main --repo malinfossum/malinfossum --readme-path ./path/to/README.md

# Also feature a repo from another org (repeatable)
python -m src.main --repo malinfossum/malinfossum --readme-path ./path/to/README.md \
  --feature-repo wendhq/wend
```

Other flags: `--group KEY=NAME,NAME` assigns featured repos to a purpose group
(keys: `play`, `focus`, `wellbeing`, `momentum`, `love`; row order follows the order the flags are given),
`--exclude-owner OWNER` keeps an org's repos out of the upstream-contributions count,
and `--assets-dir DIR` is where the star badges are written. All are repeatable except
`--assets-dir`.

Team projects never count as upstream contributions. A PR is dropped when GitHub marks
me as an owner, member or collaborator on its repo, so a team repo on a teammate's
account stays out without naming them anywhere. GitHub works this out from my access
today, not when the PR merged: if an upstream project later makes me a collaborator, its
PRs drop out too. Org membership is only visible when it is public, so an org where my
membership is private still needs `--exclude-owner`.

Every project line has to fit on one line of the desktop profile page: the repo name plus
the first sentence of its GitHub description, 72 characters at most together. A longer
description fails the run and says how many characters to cut, so the README is never
rewritten with a wrapping line. Only the first sentence is shown; the rest of the
description can be as long as it likes.

A token is required for both. Set it locally as the env var `PROFILE_README_TOKEN` (do not commit it).

### Tests and lint

```bash
ruff check
ruff format --check
pytest
```

## Token rotation

1. Create a new fine-grained PAT with the same scope and permission as before.
2. Update the `PROFILE_README_TOKEN` secret in this repo.
3. Manually trigger *Update dashboard*; confirm it succeeds.
4. Revoke the old token at <https://github.com/settings/personal-access-tokens>.

## License

Apache 2.0. See [LICENSE](LICENSE).
