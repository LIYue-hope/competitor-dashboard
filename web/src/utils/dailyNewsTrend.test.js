import assert from 'node:assert/strict'
import test from 'node:test'
import { buildDailyNewsTrend } from './dailyNewsTrend.js'

const now = new Date('2026-12-07T15:00:00Z')
const sources = [{ key: 'gs', label: '游民星空', news: {
  crawled_at: '2026-12-04T17:00:00Z', window_days: 2,
  items: [{ published_at: '2026-12-04 23:00:00' }],
} }]

test('historical counts and missing dates survive stale source files', () => {
  const snapshot = { generated_at: now.toISOString(), days: [
    { date: '2026-12-04', counts: { gs: 143 } },
    { date: '2026-12-06', counts: { gs: 0 } },
  ] }
  const result = buildDailyNewsTrend(snapshot, sources, now)
  assert.equal(result.temporary, false)
  assert.deepEqual(result.days.map(day => day.counts.gs), [143, undefined, 0, undefined])
})

test('temporary counts stop at each source’s own Beijing crawl date', () => {
  const fresh = { key: 'dm', label: '3DM', news: { crawled_at: now.toISOString(), window_days: 2, items: [] } }
  const result = buildDailyNewsTrend(null, [...sources, fresh], now)
  assert.deepEqual(result.days.map(day => day.counts), [{ gs: 1 }, { gs: 0 }, { dm: 0 }, { dm: 0 }])
  assert.equal(buildDailyNewsTrend(null, [{ ...fresh, news: { ...fresh.news, items: [{}] } }], now), null)
})
