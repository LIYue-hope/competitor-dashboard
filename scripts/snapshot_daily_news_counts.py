"""持久化各资讯站每日新增条数，供前端趋势图使用。"""

import json
import os
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUTPUT = DATA / "daily_news_history.json"
START_DATE = "2026-09-01"
BEIJING = timezone(timedelta(hours=8))
SOURCES = (
    ("dm", "3DMGame", "3dmgame_news.json"),
    ("yx", "游侠网", "youxia_news.json"),
    ("gs", "游民星空", "gamersky_news.json"),
    ("gl", "GameLook", "gamelook_news.json"),
    ("gr", "游资网", "gameres_news.json"),
)
SOURCES_WITH_REVIEWS = {"dm", "yx", "gs"}


def read_json(path):
    try:
        with path.open(encoding="utf-8") as handle:
            return json.load(handle)
    except (OSError, ValueError):
        return None


def parse_timestamp(value):
    if isinstance(value, str):
        try:
            instant = datetime.fromisoformat(value)
        except ValueError:
            return None
        if instant.tzinfo is not None:
            return instant
    return None


def source_counts(filename, earliest_crawl, now):
    """读取本次成功更新的新闻文件，返回实际滚动覆盖日期与对应数量。"""
    payload = read_json(DATA / filename)
    if not isinstance(payload, dict):
        return None
    crawled_at = parse_timestamp(payload.get("crawled_at"))
    window_days = payload.get("window_days")
    items = payload.get("items")
    if (
        crawled_at is None
        or not earliest_crawl <= crawled_at <= now
        or type(window_days) is not int
        or window_days < 1
        or not isinstance(items, list)
    ):
        return None

    window_end = crawled_at.astimezone(BEIJING).date()
    first_day = date.fromisoformat(START_DATE)
    window_length = min(window_days, (window_end - first_day).days + 1)
    if window_length < 1:
        return None
    window_start = window_end - timedelta(days=window_length - 1)
    counts = Counter()
    for item in items:
        published_at = item.get("published_at") if isinstance(item, dict) else None
        if not isinstance(published_at, str):
            return None
        try:
            published = date.fromisoformat(published_at[:10])
        except ValueError:
            return None
        if window_start <= published <= window_end:
            counts[published] += 1
    return window_start, window_end, counts


def read_previous_counts(today):
    payload = read_json(OUTPUT)
    entries = payload.get("days") if isinstance(payload, dict) else None
    days = {}
    if not isinstance(entries, list):
        return days

    for entry in entries:
        if not isinstance(entry, dict):
            continue
        day = entry.get("date")
        counts = entry.get("counts")
        if not isinstance(day, str) or not START_DATE <= day <= today or not isinstance(counts, dict):
            continue
        days[day] = {
            key: counts[key]
            for key, _label, _filename in SOURCES
            if type(counts.get(key)) is int and counts[key] >= 0
        }
    return days


def main():
    now = datetime.now(BEIJING)
    days = read_previous_counts(now.date().isoformat())
    started_at = os.environ.get("NEWS_CRAWL_STARTED_AT")
    earliest_crawl = (
        parse_timestamp(started_at)
        if started_at is not None
        else now.replace(hour=0, minute=0, second=0, microsecond=0)
    )

    if earliest_crawl is not None:
        for key, _label, filename in SOURCES:
            outcome = os.environ.get(f"NEWS_OUTCOME_{key.upper()}")
            if started_at is not None and outcome != "success":
                # 新闻与评测共用步骤的站点可能已写入新闻，随后才因评测失败退出。
                # 仍需由当前批次的 crawled_at 证明新闻文件确实成功更新。
                if outcome != "failure" or key not in SOURCES_WITH_REVIEWS:
                    continue
            snapshot = source_counts(filename, earliest_crawl, now)
            if snapshot is None:
                continue
            window_start, window_end, counts = snapshot
            for offset in range((window_end - window_start).days + 1):
                day = window_start + timedelta(days=offset)
                row = days.setdefault(day.isoformat(), {})
                # 保留已采到的历史资讯，当前结果为空也可能是分页未覆盖。
                if counts[day] or key not in row:
                    row[key] = counts[day]

    output = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "start_date": START_DATE,
        "sources": [{"key": key, "label": label} for key, label, _filename in SOURCES],
        "days": [{"date": day, "counts": days[day]} for day in sorted(days)],
    }
    with OUTPUT.open("w", encoding="utf-8") as handle:
        json.dump(output, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    print(f"wrote {OUTPUT}: {len(output['days'])} days")


if __name__ == "__main__":
    main()
