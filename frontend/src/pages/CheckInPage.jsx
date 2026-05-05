import { useCallback, useEffect, useRef, useState } from 'react'
import { ConferenceHeader } from '../components/ConferenceHeader'
import '../App.css'

const API_BASE = import.meta.env.VITE_API_URL ?? 'http://127.0.0.1:8000'

function parseScanPayload(raw) {
  const normalized = String(raw)
    .replace(/\r\n/g, '\n')
    .replace(/\r/g, '')
    .replace(/\t/g, ' ')
    .trim()
  if (!normalized) return null

  const plain = normalized.match(/^(\S+)\s+(.+)$/s)
  if (plain) {
    const barcode_id = plain[1]
    const name = plain[2].trim().replace(/\s+/g, ' ')
    if (barcode_id && name) return { barcode_id, name }
  }

  if (normalized.startsWith('{')) {
    try {
      const data = JSON.parse(normalized)
      const barcode_id = data?.barcode_id
      const name = data?.name
      if (typeof barcode_id === 'string' && typeof name === 'string') {
        return { barcode_id: barcode_id.trim(), name: name.trim() }
      }
    } catch {
      /* not JSON */
    }
  }

  return null
}

async function postCheckIn(body) {
  const res = await fetch(`${API_BASE}/api/scan/`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  })
  const data = await res.json().catch(() => ({}))
  return { ok: res.ok, status: res.status, data }
}

export default function CheckInPage() {
  const [screen, setScreen] = useState('scan')
  const [welcomeName, setWelcomeName] = useState('')
  const [errorMessage, setErrorMessage] = useState('')
  const [busy, setBusy] = useState(false)
  const [manualScan, setManualScan] = useState('')
  const processingRef = useRef(false)
  const badgeInputRef = useRef(null)

  const AUTO_RETURN_MS = 3000

  const resetToScan = useCallback(() => {
    setErrorMessage('')
    setWelcomeName('')
    setManualScan('')
    setScreen('scan')
  }, [])

  const handleDecoded = useCallback(async (text) => {
    if (processingRef.current) return
    const payload = parseScanPayload(text)
    if (!payload) {
      setErrorMessage(
        'Badge text must look like: id, spaces, then name (e.g. "001    rayyan" or "005 aisha khan").',
      )
      setScreen('error')
      return
    }

    processingRef.current = true
    setBusy(true)
    const { ok, data } = await postCheckIn(payload)
    setBusy(false)
    processingRef.current = false

    if (ok && data?.ok) {
      setWelcomeName(data.name ?? payload.name)
      setManualScan('')
      setScreen('welcome')
      return
    }

    const detail =
      typeof data?.detail === 'string'
        ? data.detail
        : data?.non_field_errors?.[0] ??
          (typeof data === 'object' ? JSON.stringify(data) : 'Request failed')
    setErrorMessage(detail)
    setScreen('error')
  }, [])

  useEffect(() => {
    if (screen !== 'welcome' && screen !== 'error') return undefined
    const id = window.setTimeout(() => {
      resetToScan()
    }, AUTO_RETURN_MS)
    return () => window.clearTimeout(id)
  }, [screen, resetToScan])

  useEffect(() => {
    if (screen !== 'scan' || busy) return undefined
    const id = window.requestAnimationFrame(() => {
      badgeInputRef.current?.focus({ preventScroll: true })
    })
    return () => window.cancelAnimationFrame(id)
  }, [screen, busy])

  const onBadgeKeyDown = (e) => {
    if (e.key !== 'Enter' || e.shiftKey) return
    e.preventDefault()
    void handleDecoded(manualScan)
  }

  return (
    <div className="conference-page conference-checkin">
      <ConferenceHeader stackMain>
      <div className="conference-main">
      {screen === 'scan' && (
        <section className="card checkin-scan-card">
          {busy && <div className="overlay">Checking…</div>}
          <div className="manual">
            <label className="checkin-scan-label" htmlFor="badge-text">Please scan barcode</label>
            <textarea
              ref={badgeInputRef}
              id="badge-text"
              rows={1}
              value={manualScan}
              onChange={(e) => setManualScan(e.target.value)}
              onKeyDown={onBadgeKeyDown}
              placeholder="001    rayyan"
              disabled={busy}
              autoComplete="off"
              spellCheck={false}
            />
          </div>
        </section>
      )}

      {screen === 'welcome' && (
        <section className="card welcome checkin-welcome" key={welcomeName}>
          <p className="eyebrow checkin-welcome-eyebrow">Welcome</p>
          <h2 className="name checkin-welcome-name">{welcomeName}</h2>
          <p className="muted checkin-welcome-tag">Enjoy the event.</p>
        </section>
      )}

      {screen === 'error' && (
        <section className="card error">
          <p className="eyebrow">Could not check in</p>
          <p className="err-msg">{errorMessage}</p>
        </section>
      )}
      </div>
      </ConferenceHeader>
    </div>
  )
}
