import { useCallback, useEffect, useMemo, useState } from 'react'
import { ConferenceHeader } from '../components/ConferenceHeader'
import '../App.css'

const API_BASE = import.meta.env.VITE_API_URL ?? 'http://127.0.0.1:8000'

function localDateISO() {
  const n = new Date()
  const y = n.getFullYear()
  const m = String(n.getMonth() + 1).padStart(2, '0')
  const d = String(n.getDate()).padStart(2, '0')
  return `${y}-${m}-${d}`
}

const TYPE_KEYS = [
  'distributor',
  'sales_team',
  'cross_function',
  'test',
]

async function fetchDayStats(iso) {
  const res = await fetch(
    `${API_BASE}/api/dashboard/stats/?date=${encodeURIComponent(iso)}`,
  )
  if (!res.ok) {
    const body = await res.json().catch(() => ({}))
    const msg =
      typeof body?.detail === 'string' ? body.detail : `HTTP ${res.status}`
    throw new Error(msg)
  }
  return res.json()
}

/** `iso` like YYYY-MM-DD → e.g. 22 April 2026 */
function formatBlockDate(iso) {
  if (!iso || typeof iso !== 'string') return ''
  const parts = iso.split('-').map(Number)
  if (parts.length !== 3 || parts.some(Number.isNaN)) return iso
  const [y, m, d] = parts
  return new Date(y, m - 1, d).toLocaleDateString(undefined, {
    day: 'numeric',
    month: 'long',
    year: 'numeric',
  })
}

function DayBlock({ payload }) {
  const labels = payload?.labels ?? {}
  const byType = payload?.by_type ?? {}
  const dateLine = formatBlockDate(payload?.date)

  return (
    <section className="dashboard-day-block">
      <h2 className="dashboard-day-title">{dateLine}</h2>

      <div className="card dashboard-total">
        <p className="eyebrow">Total scans this day</p>
        <p className="dashboard-big">{payload?.total ?? 0}</p>
      </div>

      <h3 className="dashboard-section-title">Category</h3>
      <ul className="dashboard-grid">
        {TYPE_KEYS.map((key) => (
          <li key={key} className="card dashboard-tile">
            <p className="dashboard-tile-label">{labels[key] ?? key}</p>
            <p className="dashboard-tile-count">{byType[key] ?? 0}</p>
          </li>
        ))}
      </ul>
    </section>
  )
}

export default function Dashboard() {
  /** Block 1 = local “today” for testing; block 2 = fixed event day. */
  const eventDays = useMemo(() => {
    const today = localDateISO()
    return [{ iso: today }, { iso: '2026-04-22' }]
  }, [])

  const [byIso, setByIso] = useState(() =>
    Object.fromEntries(eventDays.map((d) => [d.iso, null])),
  )
  const [error, setError] = useState(null)
  const [loading, setLoading] = useState(true)

  const load = useCallback(async () => {
    setError(null)
    try {
      const entries = await Promise.all(
        eventDays.map(async ({ iso }) => {
          const data = await fetchDayStats(iso)
          return [iso, data]
        }),
      )
      setByIso(Object.fromEntries(entries))
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Failed to load')
    } finally {
      setLoading(false)
    }
  }, [eventDays])

  useEffect(() => {
    void load()
    const id = setInterval(() => void load(), 8000)
    return () => clearInterval(id)
  }, [load])

  const hasAnyData = eventDays.some(({ iso }) => byIso[iso] != null)

  return (
    <div className="conference-page dashboard-app">
      <ConferenceHeader>
        <button type="button" className="btn-ghost" onClick={() => void load()}>
          Refresh now
        </button>
      </ConferenceHeader>

      <div className="conference-main">
      {loading && !hasAnyData && <p className="muted">Loading…</p>}
      {error && <p className="err-msg dashboard-err">{error}</p>}

      {hasAnyData && (
        <div className="dashboard-days">
          {eventDays.map(({ iso }) => (
            <DayBlock key={iso} payload={byIso[iso]} />
          ))}
        </div>
      )}
      </div>
    </div>
  )
}
