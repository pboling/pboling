"""Tests for the shared Top 24 / Top 10 New board feed snapshot."""

from __future__ import annotations

import datetime
import json
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import board_feed

ROOT = pathlib.Path(__file__).resolve().parents[2]


class BoardFeedTest(unittest.TestCase):
    def test_resolve_project_urls_prefers_docs_site_then_github_then_first_forge(self) -> None:
        with_docs = {
            "docs_site": "https://yard-timekeeper.galtzo.com",
            "forges": [{"type": "GitHub", "url": "https://github.com/galtzo-floss/yard-timekeeper"}],
        }
        self.assertEqual(
            board_feed.resolve_project_urls(with_docs),
            (
                "https://yard-timekeeper.galtzo.com",
                "https://yard-timekeeper.galtzo.com",
                "https://github.com/galtzo-floss/yard-timekeeper",
            ),
        )

        without_docs = {
            "docs_site": None,
            "forges": [{"type": "GitHub", "url": "https://github.com/galtzo-floss/example"}],
        }
        self.assertEqual(
            board_feed.resolve_project_urls(without_docs),
            (
                "https://github.com/galtzo-floss/example",
                None,
                "https://github.com/galtzo-floss/example",
            ),
        )

        gitlab_only = {
            "forges": [{"type": "GitLab", "url": "https://gitlab.com/galtzo-floss/example"}],
        }
        self.assertEqual(
            board_feed.resolve_project_urls(gitlab_only),
            ("https://gitlab.com/galtzo-floss/example", None, None),
        )

    def test_generated_snapshot_parity_with_cards_and_schema(self) -> None:
        feed_path = ROOT / "data" / "board_feed.json"
        cards_path = ROOT / "data" / "cards.json"
        self.assertTrue(feed_path.exists(), "data/board_feed.json must exist")

        raw = feed_path.read_text(encoding="utf-8")
        feed = json.loads(raw)
        cards = json.loads(cards_path.read_text(encoding="utf-8"))["cards"]

        self.assertEqual(feed["schema_version"], 1)
        datetime.date.fromisoformat(feed["snapshot_date"])
        self.assertEqual([g["id"] for g in feed["groups"]], ["top_24", "top_10_new"])

        top_24 = feed["groups"][0]["entries"]
        top_10_new = feed["groups"][1]["entries"]

        self.assertEqual(len(top_24), 24)
        self.assertEqual([e["name"] for e in top_24], [c["name"] for c in cards[:24]])
        self.assertEqual([e["position"] for e in top_24], list(range(1, 25)))

        self.assertLessEqual(len(top_10_new), 10)
        self.assertEqual([e["position"] for e in top_10_new], list(range(1, len(top_10_new) + 1)))

        top_24_names = {e["name"] for e in top_24}
        for entry in top_10_new:
            self.assertNotIn(entry["name"], top_24_names)
            self.assertEqual(entry["group"], "top_10_new")
            self.assertTrue(entry["first_release_date"])

        # Ensure no credentials or tokens are embedded
        for forbidden in ("ghp_", "github_pat_", "Bearer ", "token="):
            self.assertNotIn(forbidden, raw)


    def test_first_commit_is_iso_and_distinct_from_release(self):
        self.assertEqual(board_feed.first_commit_for({"first_commit_by_person_on": "2022/12/11"}), "2022-12-11")
        self.assertIsNone(board_feed.first_commit_for({}))


if __name__ == "__main__":
    unittest.main()
