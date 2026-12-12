"""Export canonical Top 24 and Top 10 New project sets as a shared JSON feed.

Consumed by galtzo.com and peterboling.com so both homepages display the exact
same selection and ordering as the pboling GitHub profile without re-ranking.
"""

from __future__ import annotations

import datetime
import json
from pathlib import Path
from typing import Any

SCHEMA_VERSION = 1


def resolve_project_urls(project: dict[str, Any]) -> tuple[str | None, str | None, str | None]:
    """Return (href, docs_url, repo_url) with deterministic fallback.

    Fallback order for ``href``:
    1. ``docs_site`` (explicit documentation URL)
    2. GitHub forge URL
    3. First forge URL of any type
    4. ``None``
    """
    docs_url = (project.get("docs_site") or "").strip() or None
    forges = project.get("forges") or []
    repo_url = next(
        ((f.get("url") or "").strip() for f in forges if f.get("type") == "GitHub" and (f.get("url") or "").strip()),
        None,
    )
    fallback_forge = next(
        ((f.get("url") or "").strip() for f in forges if (f.get("url") or "").strip()),
        None,
    )
    href = docs_url or repo_url or fallback_forge
    return href, docs_url, repo_url


def human_downloads(count: int) -> str:
    """Format download counts identically to render.py's human()."""
    if count >= 1_000_000:
        return f"{count / 1_000_000:.1f}M"
    if count >= 1_000:
        return f"{count / 1_000:.1f}k"
    return str(count)


def first_release_for(project: dict[str, Any], first_release_map: dict[str, str]) -> str | None:
    raw = project.get("_first_release")
    if not raw and project.get("ecosystem") and project.get("name"):
        raw = first_release_map.get(f"{project['ecosystem']}:{project['name']}")
    if not raw:
        return None
    return str(raw)[:10]


def first_commit_for(project: dict[str, Any]) -> str | None:
    """The owner's own first commit (ISO date), e.g. ``2022/12/11`` -> ``2022-12-11``.

    Unlike ``first_release_date``, this is not the project's first release, which for
    inherited projects predates the owner's involvement. Consumers show "SINCE" from it.
    """
    raw = str(project.get("first_commit_by_person_on") or "").strip().replace("/", "-")
    return raw[:10] or None


def build_entry(
    group_id: str,
    position: int,
    project: dict[str, Any],
    first_release_map: dict[str, str],
) -> dict[str, Any]:
    href, docs_url, repo_url = resolve_project_urls(project)
    downloads = int(project.get("total_downloads") or 0)
    downloads_human = human_downloads(downloads)
    first_rel = first_release_for(project, first_release_map)

    if group_id == "top_10_new":
        metric_label = "downloads_since_first_release"
        metric_value = f"{downloads_human} · {first_rel}" if first_rel else downloads_human
    else:
        metric_label = "lifetime_downloads"
        metric_value = downloads_human

    return {
        "group": group_id,
        "position": position,
        "name": str(project["name"]),
        "href": href,
        "docs_url": docs_url,
        "repo_url": repo_url,
        "ecosystem": project.get("ecosystem"),
        "role": project.get("role"),
        "total_downloads": downloads,
        "downloads_human": downloads_human,
        "first_release_date": first_rel,
        "first_commit_by_person_on": first_commit_for(project),
        "metric_label": metric_label,
        "metric_value": metric_value,
    }


def build_board_feed(
    top_24: list[dict[str, Any]],
    top_10_new: list[dict[str, Any]],
    *,
    first_release_map: dict[str, str],
    scraped_at: str,
    snapshot_date: datetime.date | None = None,
) -> dict[str, Any]:
    date_str = (snapshot_date or datetime.date.today()).isoformat()
    top_24_entries = [
        build_entry("top_24", idx, proj, first_release_map)
        for idx, proj in enumerate(top_24, start=1)
    ]
    top_10_entries = [
        build_entry("top_10_new", idx, proj, first_release_map)
        for idx, proj in enumerate(top_10_new, start=1)
    ]

    return {
        "schema_version": SCHEMA_VERSION,
        "snapshot_date": date_str,
        "scraped_at": scraped_at,
        "link_fallback_order": ["docs_site", "github_forge", "first_forge"],
        "groups": [
            {
                "id": "top_24",
                "label": "Top 24",
                "description": "Projects I author & maintain, sorted by lifetime downloads descending",
                "entries": top_24_entries,
            },
            {
                "id": "top_10_new",
                "label": "Top 10 New",
                "description": "First released in the last 12 months, not in the top 24, sorted by lifetime downloads descending",
                "entries": top_10_entries,
            },
        ],
    }


def write_board_feed(path: Path, feed: dict[str, Any]) -> None:
    path.write_text(json.dumps(feed, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
