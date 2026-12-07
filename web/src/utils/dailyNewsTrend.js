const START_DATE = '2026-09-01'
const DAY_MS = 86_400_000
const beijingDate = new Intl.DateTimeFormat('sv-SE', { timeZone: 'Asia/Shanghai' })

function calendarRows(rows, end) {
  if (!rows.size) return []
  const first = [...rows.keys()].sort()[0]
  const days = []
  for (let time = Date.parse(first); time <= Date.parse(end); time += DAY_MS) {
    const date = new Date(time).toISOString().slice(0, 10)
    days.push({ date, counts: rows.get(date) || {} })
  }
  return days
}

export function buildDailyNewsTrend(snapshot, sources, now = new Date()) {
  const today = beijingDate.format(now)
  const meta = sources.map(({ key, label }) => ({ key, label }))
  const rows = new Map()
  if (Array.isArray(snapshot?.days)) {
    for (const day of snapshot.days) {
      if (day?.date >= START_DATE && day.date <= today) rows.set(day.date, day.counts || {})
    }
    const latest = [...rows.keys()].sort().at(-1)
    const generated = Date.parse(snapshot.generated_at)
    const end = Number.isFinite(generated) ? beijingDate.format(generated) : latest
    return { ...snapshot, sources: snapshot.sources?.length ? snapshot.sources : meta,
      days: calendarRows(rows, end >= latest && end <= today ? end : latest), temporary: false }
  }

  for (const { key, news } of sources) {
    if (!/(?:Z|[+-]\d\d:\d\d)$/i.test(news?.crawled_at ?? '')) continue
    const timestamp = Date.parse(news.crawled_at)
    if (!Number.isFinite(timestamp) || timestamp > now.getTime() ||
        !Number.isInteger(news.window_days) || news.window_days < 1 || !Array.isArray(news.items)) continue
    if (news.items.some(item => typeof item?.published_at !== 'string' ||
        !/^\d{4}-\d{2}-\d{2}/.test(item.published_at))) continue
    const end = beijingDate.format(timestamp)
    if (end > today || end < START_DATE) continue
    const first = Math.max(Date.parse(START_DATE), Date.parse(end) - (news.window_days - 1) * DAY_MS)
    for (let time = first; time <= Date.parse(end); time += DAY_MS) {
      const date = new Date(time).toISOString().slice(0, 10)
      if (!rows.has(date)) rows.set(date, {})
      rows.get(date)[key] = 0
    }
    for (const item of news.items) {
      const day = rows.get(item?.published_at?.slice(0, 10))
      if (day && Object.hasOwn(day, key)) day[key]++
    }
  }
  if (!rows.size) return null
  const days = calendarRows(rows, [...rows.keys()].sort().at(-1))
  return { sources: meta, days, start_date: days[0].date, temporary: true }
}
