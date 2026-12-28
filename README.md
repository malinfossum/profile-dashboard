# Profile dashboard

Generates a live dashboard section in my GitHub profile README: **featured projects**, **merged upstream contributions** and a **project count**, refreshed every day by GitHub Actions.

See it live on [my profile](https://github.com/malinfossum).

---

## What it shows

- **Featured projects:** repos I tag with the `featured` topic, plus any passed with `--feature-repo` (a collaboration in another org, for example), sorted by last push.
- **Stats:** the number of original projects, without forks and archived repos, and the date of the last update (UTC).
- **Upstream contributions:** merged PRs in repos where I am not on the team, grouped by repo, with a generated count pill.
- **Star badges:** a small SVG next to each upstream repo with at least one star. My own repos carry none. The badges are self-hosted on purpose, so the profile page makes no external request.

The output goes between two HTML comment markers in `malinfossum/README.md`. The job commits only when the rendered block changes, so the profile repo stays quiet.

---

## Quick start

> **Requires:** Python 3.12+ and a GitHub token in `PROFILE_README_TOKEN`

```bash
pip install -e ".[dev]"
python -m src.main --repo malinfossum/malinfossum --dry-run
```

A dry run prints the block and writes nothing. To set up the daily job with its token, secret and markers, follow [First-time setup](docs/development.md#first-time-setup).

---

## Usage

| Option | What it does |
|--------|--------------|
| `--repo OWNER/NAME` | The profile repo. Required |
| `--dry-run` | Prints the block, changes no file |
| `--readme-path FILE` | The README to update. Required without `--dry-run` |
| `--feature-repo OWNER/NAME` | Also features a repo from another org. Repeatable |
| `--group KEY=NAME,NAME` | Puts featured repos in a purpose group. Repeatable |
| `--exclude-owner OWNER` | Keeps an org out of the upstream contributions. Repeatable |
| `--pill-path FILE` | Where the merged-PRs pill is written |
| `--assets-dir DIR` | Where the star badges are written |

Group keys, the 72-character line limit and how team repos are filtered out: [docs/development.md](docs/development.md#options-in-detail)

---

## Stack

Python 3.12+, `requests` · pytest, ruff · GitHub Actions · CI via Ward

---

## Development

Setup, token rotation, tests and folder layout: [docs/development.md](docs/development.md). The reasons behind the design: [docs/design.md](docs/design.md)

---

## Links

- [Live on my profile](https://github.com/malinfossum)
- [Report an issue](https://github.com/malinfossum/profile-dashboard/issues)

## License

Apache 2.0, see [LICENSE](LICENSE).
