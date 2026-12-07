import unittest
from datetime import date
from unittest.mock import patch

import crawl_9game as crawler


class NineGameScheduleTests(unittest.TestCase):
    def test_scoped_upcoming_today_and_past_sections(self):
        row = """
            <tr><td class="List-module__a1__nametr">
            <a class="List-module__a1__name" href="https://www.9game.cn/a/">A\uff08\u793c\u5305\uff09</a></td>
            <td class="List-module__a1__stattr">\u9996\u53d1</td>
            <td class="List-module__a1__typetr">\u7b56\u7565</td>
            <td class="List-module__a1__btntr">
            <a data-gamename="A" data-gameid="1"></a></td></tr>"""

        def block(day, rows, kind="des-table1"):
            return f"""<div class="List-module__a1__{kind}"><div class="List-module__a1__day">
                {day}</div><table><tbody>{rows}</tbody></table></div>"""

        table = '<div class="List-module__a1__des-table">' + "".join([
            block("\u660e\u5929", row + row + row.replace("\u9996\u53d1", "\u5185\u6d4b").replace('data-gamename="A"', 'data-gamename="Beta"')),
            block("1-1", row), block("1\u6708", row), block("12-29", row, "des-table2"),
        ]) + "</div>"
        today = """
            <div class="shared-module__q0__box Today-module__-z3__today-new-server">
            <ul class="Today-module__-z3__today-server-list"><li>
            <p class="Today-module__-z3__tit"><a href="https://www.9game.cn/b/" title="B">B</a></p>
            <div class="Today-module__-z3__type"><span class="Today-module__-z3__type-con">
            \u72b6\u6001\uff1a<span class="Today-module__-z3__na">\u9996\u53d1</span></span></div>
            </li></ul></div>"""
        days = crawler.parse_kaice_table(today + table, date(2026, 12, 30))
        self.assertEqual([d["date"] for d in days], ["2026-12-30", "2026-12-31", "2027-01-01"])
        self.assertEqual([[g["game_name"] for g in d["games"]] for d in days], [["B"], ["A"], ["A"]])
        self.assertEqual(days[1]["games"][0]["event_desc"], "\u793c\u5305")
        self.assertEqual(days[1]["games"][0]["categories"], ["\u7b56\u7565"])

    def test_legacy_upcoming_still_parses(self):
        html = """<div class="des-table"><div class="des-table1"><div class="day">\u4eca\u5929</div>
            <table><tbody><tr><td class="nametr"><a class="name" href="https://www.9game.cn/a/">
            A\uff08\u793c\u5305\uff09</a></td><td class="stattr">\u9996\u53d1</td><td class="btntr">
            <a data-params='{"name":"A"}'></a></td></tr></tbody></table></div></div>"""
        days = crawler.parse_kaice_table(html, date(2026, 12, 7))
        self.assertEqual(days[0]["games"][0]["game_name"], "A")
        self.assertEqual(crawler.parse_kaice_table("<h2>\u5f00\u6d4b\u8868</h2>", date(2026, 12, 7)), [])

    def test_comment_score_uses_official_label(self):
        game = {"detail_url": "https://www.9game.cn/a/"}
        detail = """<p class="PlayerComments-module__a8__score">Other<span>10.0</span></p>
            <p class="PlayerComments-module__a8__score">\u4e5d\u6e38\u8bc4\u5206<span>8.1</span></p>"""
        with patch.object(crawler, "fetch_html", return_value=detail):
            crawler.enrich_with_detail(game)
        self.assertEqual(game["score"], "8.1")

    def test_scoped_detail(self):
        game = {"detail_url": "https://www.9game.cn/a/"}
        detail = """<h2 class="Detail-module__zz__score"><span class="Detail-module__zz__score-detail">
            7.8</span></h2><div class="Detail-module__zz__ngame-desc">\u6302\u673a</div>"""
        with patch.object(crawler, "fetch_html", return_value=detail):
            crawler.enrich_with_detail(game)
        self.assertEqual(game["score"], "7.8")
        self.assertTrue(game["has_afk_grinding_tag"])


if __name__ == "__main__":
    unittest.main()
