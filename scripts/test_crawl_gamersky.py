import json
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch

import crawl_gamersky as gs


def entry(day, article_id, scheme="https"):
    return (
        f'<li><div class="tit"><a href="{scheme}://www.gamersky.com/news/202612/{article_id}.shtml">'
        f'Article {article_id}</a></div><div class="tem"><div class="time">'
        f'{day} 10:30</div></div></li>'
    )


class GamerSkyFallbackTest(unittest.TestCase):
    start = date(2026, 12, 1)

    def test_recovers_failed_page_on_mirror_and_reuses_it(self):
        pages = {
            (gs.LIST_API_URL, 1): (entry("2026-12-06", 1), 5),
            (gs.LIST_API_URL, 2): ("<html>unavailable</html>", 5),
            (gs.MIRROR_API_URL, 2): (entry("2026-12-03", 2, "http"), 5),
            (gs.MIRROR_API_URL, 3): (entry("2026-11-30", 3), 5),
        }
        with patch.object(gs, "fetch_list_body", side_effect=lambda node, page, ref, url: pages[url, page]) as fetch:
            items, raw_count, last_page = gs.crawl_node("129", gs.NEWS_REFERER, self.start, "news")
        self.assertEqual([row["title"] for row in items], ["Article 1", "Article 2"])
        self.assertEqual((raw_count, last_page), (3, 3))
        self.assertEqual(fetch.call_count, 4)
        old = dict(items[1], url=items[1]["url"].replace("http:", "https:"), title="old")
        merged = gs.merge_and_filter([old], items, self.start, date(2026, 12, 7))
        self.assertEqual(len(merged), 2)
        self.assertEqual(merged[-1]["title"], "Article 2")
        self.assertTrue(merged[-1]["url"].startswith("https:"))

    def test_front_page_only_when_requested_node_and_full_window(self):
        recent = entry("2026-12-05", 1)
        unrelated = '<ul class="contentpaging" data-nodeid="129">' + entry("2026-11-01", 9) + "</ul>"
        for oldest, succeeds in [("2026-12-03", False), ("2026-12-01", False), ("2026-11-30", True)]:
            with self.subTest(oldest=oldest):
                html = unrelated + '<ul class="contentpaging" data-nodeid="20915">' + recent + entry(oldest, 2) + "</ul>"
                with patch.object(gs, "fetch_list_body", return_value=(None, None)), patch.object(gs, "fetch_page", return_value=html):
                    if succeeds:
                        items, _, _ = gs.crawl_node("20915", gs.REVIEWS_REFERER, self.start, "reviews")
                        self.assertEqual([i["title"] for i in items], ["Article 1"])
                    else:
                        with self.assertRaises(RuntimeError):
                            gs.crawl_node("20915", gs.REVIEWS_REFERER, self.start, "reviews")

    def test_incomplete_news_keeps_old_file_while_reviews_update(self):
        with tempfile.TemporaryDirectory() as tmp:
            news = Path(tmp, "news.json")
            reviews = Path(tmp, "reviews.json")
            news.write_text('{"old": true}', encoding="utf-8")
            def page_body(node, page, referer, url):
                if node == gs.REVIEWS_NODE_ID:
                    return entry("2026-12-03", 1), 1
                return (entry("2026-12-06", 2), 5) if page == 1 else (None, None)
            with (
                patch.object(gs, "fetch_list_body", side_effect=page_body),
                patch.object(gs, "fetch_page", return_value=None),
                patch.object(gs, "beijing_today", return_value=date(2026, 12, 7)),
                patch("news_dates.beijing_today", return_value=date(2026, 12, 7)),
                patch.object(gs, "NEWS_OUTPUT_PATH", str(news)),
                patch.object(gs, "REVIEWS_OUTPUT_PATH", str(reviews)),
            ):
                self.assertEqual(gs.main(), 1)
            self.assertEqual(news.read_text(encoding="utf-8"), '{"old": true}')
            self.assertEqual(json.loads(reviews.read_text(encoding="utf-8"))["items"][0]["title"], "Article 1")


if __name__ == "__main__":
    unittest.main()
