"""GitHub API client. Network is contained to this module."""

from __future__ import annotations

import requests

API_ROOT = "https://api.github.com"
FEATURED_TOPIC = "featured"
# v1 fetches up to 100 repos in a single page. To support more, switch to the
# paginated `Link` header pattern here. Nothing else needs to change.
PAGE_SIZE = 100


def _headers(token: str) -> dict[str, str]:
    return {
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {token}",
        "User-Agent": "profile-dashboard",
        "X-GitHub-Api-Version": "2022-11-28",
    }


def fetch_user_repos(username: str, token: str) -> list[dict]:
    url = f"{API_ROOT}/users/{username}/repos"
    params = {"per_page": PAGE_SIZE, "sort": "pushed", "type": "owner"}
    response = requests.get(url, headers=_headers(token), params=params, timeout=30)
    response.raise_for_status()
    return response.json()


def fetch_repo(full_name: str, token: str) -> dict:
    """Fetch a single repo by 'owner/name' — lets us feature repos in other orgs."""
    url = f"{API_ROOT}/repos/{full_name}"
    response = requests.get(url, headers=_headers(token), timeout=30)
    response.raise_for_status()
    return response.json()


def filter_featured(repos: list[dict]) -> list[dict]:
    return [r for r in repos if FEATURED_TOPIC in (r.get("topics") or [])]


def fetch_merged_upstream_prs(username: str, token: str, exclude_owners: list[str]) -> list[dict]:
    """Every merged PR authored by the user in repos outside the excluded owners.

    Pages through the search, because team PRs are only filtered out after the
    fetch and must not crowd real upstream PRs off the first page.
    """
    owners = {username, *exclude_owners}
    q = f"is:pr is:merged author:{username} " + " ".join(f"-user:{o}" for o in sorted(owners))
    url = f"{API_ROOT}/search/issues"
    items: list[dict] = []
    page = 1
    while True:
        params = {"q": q, "per_page": PAGE_SIZE, "page": page, "sort": "created", "order": "asc"}
        response = requests.get(url, headers=_headers(token), params=params, timeout=30)
        response.raise_for_status()
        data = response.json()
        if data.get("incomplete_results"):
            raise RuntimeError("GitHub search timed out and returned partial results.")
        batch = data.get("items", [])
        items.extend(batch)
        if len(batch) < PAGE_SIZE or len(items) >= data.get("total_count", 0):
            return items
        page += 1
