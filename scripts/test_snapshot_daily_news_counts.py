"""Tests for daily news-count snapshots (stdlib unittest, no network)."""
import json
import os
import sys
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import snapshot_daily_news_counts as snapshot  # noqa: E402


class _FixedDateTime(datetime):
    @classmethod
    def now(cls, tz=None):
        return cls(2026, 9, 10, 0, 0, tzinfo=snapshot.timezone.utc).astimezone(tz)


class TestDailyNewsSnapshot(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.data = Path(self.temp.name)
        self.output = self.data / "daily_news_history.json"
        self.environment = {}
        for patch in (
            mock.patch.object(snapshot, "DATA", self.data),
            mock.patch.object(snapshot, "OUTPUT", self.output),
            mock.patch.object(snapshot, "datetime", _FixedDateTime),
            mock.patch.object(snapshot, "os", mock.Mock(environ=self.environment)),
        ):
            patch.start()
            self.addCleanup(patch.stop)

    def _write_source(self, key, dates=(), crawled_at="2026-09-09T23:30:00Z", window_days=2):
        filename = next(filename for item_key, _label, filename in snapshot.SOURCES if item_key == key)
        (self.data / filename).write_text(json.dumps({
            "crawled_at": crawled_at,
            "window_days": window_days,
            "items": [{"published_at": f"{day} 12:00:00"} for day in dates],
        }), encoding="utf-8")

    def _save_history(self, days):
        self.output.write_text(json.dumps({"days": [
            {"date": day, "counts": counts} for day, counts in days.items()
        ]}), encoding="utf-8")

    def _run_snapshot(self):
        snapshot.main()
        output = json.loads(self.output.read_text(encoding="utf-8"))
        return {row["date"]: row["counts"] for row in output["days"]}

    def test_counts_and_verified_zero_use_each_source_window(self):
        self._write_source("dm", ["2026-09-09", "2026-09-09", "2026-09-08", "2026-09-11"])
        self._write_source("yx", window_days=1)
        self._write_source("gl", window_days=3)
        self.assertEqual(self._run_snapshot(), {
            "2026-09-08": {"gl": 0},
            "2026-09-09": {"dm": 2, "gl": 0},
            "2026-09-10": {"dm": 0, "yx": 0, "gl": 0},
        })

    def test_repeat_run_is_idempotent(self):
        self._write_source("dm", ["2026-09-09"])
        self.assertEqual(self._run_snapshot(), self._run_snapshot())

    def test_unavailable_sources_keep_history_and_do_not_create_zeros(self):
        self._save_history({"2026-09-09": {"dm": 7, "yx": 8, "gs": 9}})
        (self.data / "youxia_news.json").write_text("{", encoding="utf-8")
        (self.data / "gamersky_news.json").write_text("", encoding="utf-8")
        self._write_source("gl", crawled_at="2026-09-09T15:59:59Z")
        self._write_source("gr", window_days=True)
        self.assertEqual(self._run_snapshot(), {"2026-09-09": {"dm": 7, "yx": 8, "gs": 9}})

    def test_no_available_sources_does_not_create_zero_day(self):
        self.assertEqual(self._run_snapshot(), {})

    def test_future_crawl_times_and_invalid_dates_only_leave_missing_counts(self):
        self._write_source("dm", crawled_at="2026-09-10T00:00:01Z")
        self._write_source("yx", dates=["invalid"])
        self._write_source("gs", crawled_at="2026-09-10T00:00:00")
        self.assertEqual(self._run_snapshot(), {})

    def test_window_outside_counts_and_prior_positive_survive_a_new_zero(self):
        self._save_history({
            "2026-09-08": {"dm": 12},
            "2026-09-09": {"dm": 7, "yx": 8, "gs": 9},
        })
        self._write_source("dm")
        self._write_source("yx", ["2026-09-09", "2026-09-09"])
        self._write_source("gs", window_days=1)
        self.assertEqual(self._run_snapshot(), {
            "2026-09-08": {"dm": 12},
            "2026-09-09": {"dm": 7, "yx": 2, "gs": 9},
            "2026-09-10": {"dm": 0, "yx": 0, "gs": 0},
        })

    def test_future_history_is_removed(self):
        self._save_history({"2026-10-10": {"dm": 1}})
        self._write_source("dm", ["2026-10-10"], window_days=1)
        self.assertEqual(self._run_snapshot(), {"2026-09-10": {"dm": 0}})

    def test_ci_rejects_stale_and_failed_inputs_and_accepts_fresh_partial_success(self):
        self.environment.update({
            "NEWS_CRAWL_STARTED_AT": "2026-09-09T22:30:00Z",
            "NEWS_OUTCOME_DM": "failure",
            "NEWS_OUTCOME_YX": "success",
            "NEWS_OUTCOME_GS": "skipped",
            "NEWS_OUTCOME_GL": "failure",
            "NEWS_OUTCOME_GR": "success",
        })
        self._save_history({"2026-09-09": {"yx": 4}})
        self._write_source("dm", ["2026-09-09"])
        self._write_source("yx", ["2026-09-09"], crawled_at="2026-09-09T22:25:00Z")
        self._write_source("gs", ["2026-09-09"])
        self._write_source("gl", ["2026-09-09"])
        self._write_source("gr", ["2026-09-10"])
        self.assertEqual(self._run_snapshot(), {
            "2026-09-09": {"dm": 1, "yx": 4, "gr": 0},
            "2026-09-10": {"dm": 0, "gr": 1},
        })

    def test_ci_run_crossing_beijing_midnight_uses_each_sources_crawl_date(self):
        self.environment.update({
            "NEWS_CRAWL_STARTED_AT": "2026-09-09T15:25:00Z",
            "NEWS_OUTCOME_DM": "success",
            "NEWS_OUTCOME_YX": "success",
            "NEWS_OUTCOME_GS": "failure",
        })
        self._write_source("dm", ["2026-09-09"], crawled_at="2026-09-09T15:55:00Z")
        self._write_source("yx")
        self._write_source("gs", ["2026-09-09"], crawled_at="2026-09-09T15:20:00Z")
        self._write_source("gr")
        self.assertEqual(self._run_snapshot(), {
            "2026-09-08": {"dm": 0},
            "2026-09-09": {"dm": 1, "yx": 0},
            "2026-09-10": {"yx": 0},
        })

    def test_invalid_ci_timestamp_leaves_confirmed_history(self):
        self.environment.update({"NEWS_CRAWL_STARTED_AT": "", "NEWS_OUTCOME_DM": "success"})
        self._write_source("dm", ["2026-09-09", "2026-09-09"])
        historical = {"2026-09-09": {"dm": 1}}
        self._save_history(historical)
        self.assertEqual(self._run_snapshot(), historical)


if __name__ == "__main__":
    unittest.main()
