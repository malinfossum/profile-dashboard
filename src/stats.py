"""Pure aggregation. No I/O, no formatting."""

from __future__ import annotations


def filter_active(repos: list[dict]) -> list[dict]:
    return [r for r in repos if not r.get("fork") and not r.get("archived")]


def count_repos(repos: list[dict]) -> int:
    return len(repos)


def most_recent_first(repos: list[dict]) -> list[dict]:
    """Sort by last-pushed, newest first. ISO timestamps sort lexically."""
    return sorted(repos, key=lambda r: r.get("pushed_at") or "", reverse=True)


def dedupe(repos: list[dict]) -> list[dict]:
    """Drop repos with a repeated id, keeping the first occurrence."""
    seen = set()
    result = []
    for repo in repos:
        key = repo.get("id")
        if key in seen:
            continue
        seen.add(key)
        result.append(repo)
    return result


def group_featured(
    featured: list[dict], group_specs: list[tuple[str, list[str]]]
) -> tuple[list[tuple[str, list[dict]]], list[dict], list[tuple[str, str]]]:
    """Split featured repos into named groups per the CLI specs.

    Each spec is (group_key, [repo names or owner/name]). Within a group, repos
    keep spec order, and a group where no name matches is left out. Returns
    (grouped, leftovers, unknown): leftovers are featured repos no spec claimed,
    unknown is every (group_key, name) that matches no featured repo. The caller
    warns about both instead of dropping them silently.
    """
    by_name: dict[str, dict] = {}
    for repo in featured:
        by_name[repo.get("name", "")] = repo
        by_name[repo.get("full_name", "")] = repo
    claimed_ids = set()
    grouped = []
    unknown = []
    for key, names in group_specs:
        members = []
        for name in names:
            repo = by_name.get(name)
            if repo is None:
                unknown.append((key, name))
                continue
            members.append(repo)
            claimed_ids.add(repo.get("id"))
        if members:
            grouped.append((key, members))
    leftovers = [r for r in featured if r.get("id") not in claimed_ids]
    return grouped, leftovers, unknown


# GitHub's author_association for repos where I am part of the team.
# Team projects are not upstream contributions, whoever owns the repo.
TEAM_ASSOCIATIONS = frozenset({"OWNER", "MEMBER", "COLLABORATOR"})


def outside_contributions(items: list[dict]) -> list[dict]:
    """Keep merged-PR search items from repos where I am not on the team."""
    return [i for i in items if i.get("author_association") not in TEAM_ASSOCIATIONS]


def group_prs_by_repo(items: list[dict]) -> dict[str, list[dict]]:
    """Group merged-PR search items by upstream repo full name."""
    by_repo: dict[str, list[dict]] = {}
    for item in items:
        full_name = item["repository_url"].split("/repos/", 1)[1]
        by_repo.setdefault(full_name, []).append(item)
    return by_repo
