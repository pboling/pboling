# Shared Board Feed (`data/board_feed.json`)

`data/board_feed.json` exports the canonical **Top 24** and **Top 10 New** project sets produced by `tools/profile/render.py` so `galtzo.com`, `peterboling.com`, and `flappy-board` consumers display the exact same selection and ordering as the GitHub profile without independently re-ranking.

## Schema (`schema_version: 1`)

```json
{
  "schema_version": 1,
  "snapshot_date": "2026-12-07",
  "scraped_at": "2026-12-06",
  "link_fallback_order": ["docs_site", "github_forge", "first_forge"],
  "groups": [
    {
      "id": "top_24",
      "label": "Top 24",
      "description": "Projects I author & maintain, sorted by lifetime downloads descending",
      "entries": [
        {
          "group": "top_24",
          "position": 1,
          "name": "oauth2",
          "href": "https://oauth2.galtzo.com",
          "docs_url": "https://oauth2.galtzo.com",
          "repo_url": "https://github.com/ruby-oauth/oauth2",
          "ecosystem": "rubygems",
          "role": "maintainer",
          "total_downloads": 123456789,
          "downloads_human": "123.5M",
          "first_release_date": "2010-01-01",
          "first_commit_by_person_on": "2017-12-15",
          "metric_label": "lifetime_downloads",
          "metric_value": "123.5M"
        }
      ]
    },
    {
      "id": "top_10_new",
      "label": "Top 10 New",
      "description": "First released in the last 12 months, not in the top 24, sorted by lifetime downloads descending",
      "entries": []
    }
  ]
}
```

## Link Fallback

Each entry's `href` is resolved deterministically:

1. `docs_site` from `data/projects.yml`
2. Primary GitHub forge URL
3. First forge URL of any type
4. `null` if no URL is present

## Updating & Consuming

- **Automatic refresh**: `.github/workflows/profile.yml` runs `python3 tools/profile/render.py` every 6 hours and commits `data/board_feed.json` alongside `data/cards.json` and the rendered SVGs.
- **Offline / cached builds**: Consumers can check in or cache `data/board_feed.json` (no API calls or credentials required).
- **Parity check**: Run `python3 -m unittest tools/profile/test_board_feed.py`.

## "Since" year

`first_release_date` is the project's first release, which may predate the owner (inherited projects). Display "SINCE <year>" from `first_commit_by_person_on` when present, falling back to `first_release_date`.
