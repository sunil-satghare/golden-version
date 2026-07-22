import { useCallback, useEffect, useState } from 'react'
import { api } from './api'
import './index.css'

function StatusPill({ status }) {
  const key = String(status || '').toLowerCase().replace(/\s+/g, '_')
  return <span className={`status-pill status-${key}`}>{status}</span>
}

function formatWhen(iso) {
  if (!iso) return '—'
  try {
    return new Date(iso).toLocaleString()
  } catch {
    return iso
  }
}

export default function App() {
  const [metrics, setMetrics] = useState(null)
  const [story, setStory] = useState(null)
  const [packages, setPackages] = useState([])
  const [pipeline, setPipeline] = useState([])
  const [events, setEvents] = useState([])
  const [repos, setRepos] = useState([])
  const [subs, setSubs] = useState([])
  const [busy, setBusy] = useState(false)
  const [toast, setToast] = useState(null)
  const [error, setError] = useState(null)

  const showToast = (message, isError = false) => {
    setToast({ message, isError })
    setTimeout(() => setToast(null), 4200)
  }

  const refresh = useCallback(async () => {
    try {
      const [m, s, p, pipe, ev, r, sub] = await Promise.all([
        api.metrics(),
        api.story(),
        api.packages(),
        api.pipeline(),
        api.events(),
        api.repos(),
        api.subscriptions(),
      ])
      setMetrics(m)
      setStory(s)
      setPackages(p)
      setPipeline(pipe)
      setEvents(ev)
      setRepos(r)
      setSubs(sub)
      setError(null)
    } catch (e) {
      setError(e.message || 'Failed to load API — is the backend running on :8000?')
    }
  }, [])

  useEffect(() => {
    refresh()
    const id = setInterval(refresh, 8000)
    return () => clearInterval(id)
  }, [refresh])

  const run = async (label, fn) => {
    setBusy(true)
    try {
      const result = await fn()
      await refresh()
      showToast(label)
      return result
    } catch (e) {
      showToast(e.message || 'Action failed', true)
    } finally {
      setBusy(false)
    }
  }

  const runLiveDemo = async () => {
    setBusy(true)
    try {
      await api.scan()
      const lodash = packages.find((p) => p.name === 'lodash') || packages[0]
      if (!lodash) throw new Error('No packages available')
      const injected = await api.injectCve(lodash.id)
      await api.promote(lodash.id, injected.candidate || undefined)
      await api.syncAll()
      await refresh()
      showToast(`Live demo: patched ${lodash.name} → golden → subscribers synced`)
    } catch (e) {
      showToast(e.message || 'Demo failed', true)
    } finally {
      setBusy(false)
    }
  }

  if (error && !metrics) {
    return (
      <div className="app-shell">
        <div className="loading panel" style={{ marginTop: '3rem', padding: '2rem' }}>
          <h2 style={{ fontFamily: 'var(--font-display)' }}>Golden Version</h2>
          <p>{error}</p>
          <p className="hint">Start backend: <code>cd backend && uvicorn app.main:app --reload --port 8000</code></p>
          <button className="btn btn-primary" onClick={refresh}>Retry</button>
        </div>
      </div>
    )
  }

  return (
    <div className="app-shell">
      <header className="topnav">
        <div className="brand">
          <div className="brand-mark">◈</div>
          Golden Version
        </div>
        <nav className="nav-links">
          <a href="#impact">Impact</a>
          <a href="#pipeline">Pipeline</a>
          <a href="#catalog">Catalog</a>
          <a href="#artifactory">Artifactory</a>
          <a href="#subscribers">Subscribers</a>
        </nav>
      </header>

      <section className="hero">
        <div className="hero-copy">
          <h1>
            Golden Version
            <span>Shift vulnerability resolution left.</span>
          </h1>
          <p>
            Curate continuously updated golden packages, publish them to Artifactory,
            and let business application teams subscribe so every app stays patched — by default.
          </p>
          <div className="cta-row">
            <button className="btn btn-primary" disabled={busy} onClick={runLiveDemo}>
              Run live demo
            </button>
            <a className="btn btn-secondary" href="#catalog">Browse golden catalog</a>
          </div>
        </div>
        <div className="hero-panel">
          <div className="flow-steps">
            {(story?.flow || [
              '1. Discover upstream releases',
              '2. Scan with OSV / NVD / SCA',
              '3. Policy gate — no critical/high',
              '4. Promote & publish to Artifactory',
              '5. Subscribers auto-sync',
            ]).map((step, i) => {
              const text = step.replace(/^\d+\.\s*/, '')
              return (
                <div className="flow-step" key={step}>
                  <div className="n">{i + 1}</div>
                  <div>
                    <strong>{text.split('—')[0].split('→')[0].trim()}</strong>
                    <span>
                      {text.includes('—')
                        ? text.split('—').slice(1).join('—').trim()
                        : text.includes('→')
                          ? text.split('→').slice(1).join('→').trim()
                          : 'Continuous golden curation'}
                    </span>
                  </div>
                </div>
              )
            })}
          </div>
        </div>
      </section>

      <section id="impact">
        <div className="section-head">
          <div>
            <h2>Shift-left impact</h2>
            <p>Fix once in the golden catalog — every subscribed app inherits the patch.</p>
          </div>
        </div>
        <div className="metrics-grid">
          <div className="panel metric">
            <div className="label">Vulns prevented (30d)</div>
            <div className="value">{metrics?.vulns_prevented_30d ?? '—'}</div>
            <div className="hint">Blocked before reaching app CI</div>
          </div>
          <div className="panel metric">
            <div className="label">Coverage</div>
            <div className="value">{metrics ? `${metrics.shift_left_coverage_pct}%` : '—'}</div>
            <div className="hint">Apps on golden subscriptions</div>
          </div>
          <div className="panel metric">
            <div className="label">Golden packages</div>
            <div className="value">{metrics?.golden_packages ?? '—'}</div>
            <div className="hint">{metrics?.artifactory_artifacts ?? 0} Artifactory artifacts</div>
          </div>
          <div className="panel metric">
            <div className="label">Subscribers</div>
            <div className="value">{metrics?.active_subscribers ?? '—'}</div>
            <div className="hint">{metrics?.packages_updated_24h ?? 0} updates in 24h</div>
          </div>
        </div>
        <div className="compare">
          <div className="panel compare-card before">
            <h3>Before — react late</h3>
            <div className="big">{metrics?.mttr_before_days ?? 21} days</div>
            <div className="hint">Mean time to remediate</div>
            <ul>
              {(story?.problem || []).map((p) => <li key={p}>{p}</li>)}
            </ul>
          </div>
          <div className="panel compare-card after">
            <h3>After — golden subscribe</h3>
            <div className="big">{metrics?.mttr_after_hours ?? 6.5} hrs</div>
            <div className="hint">Time to golden promote + sync</div>
            <ul>
              {(story?.solution || []).map((p) => <li key={p}>{p}</li>)}
            </ul>
          </div>
        </div>
      </section>

      <section id="pipeline">
        <div className="section-head">
          <div>
            <h2>Curation pipeline</h2>
            <p>Discover → scan → gate → promote → publish → notify subscribers.</p>
          </div>
          <button
            className="btn btn-secondary"
            disabled={busy}
            onClick={() => run('Scan cycle complete', () => api.scan())}
          >
            Run scan
          </button>
        </div>
        <div className="split">
          <div className="panel pipeline-list">
            {pipeline.map((row) => (
              <div className="pipe-row" key={row.id}>
                <StatusPill status={row.status} />
                <div>
                  <strong>{row.stage}</strong>
                  <span>{row.message}</span>
                </div>
                <span className="mono">{row.duration_ms ? `${row.duration_ms}ms` : '…'}</span>
              </div>
            ))}
          </div>
          <div className="panel event-list">
            {events.slice(0, 8).map((ev, i) => (
              <div className="event-row" key={`${ev.ts}-${i}`}>
                <span className="event-type">{ev.type}</span>
                <div>
                  <strong>{ev.message}</strong>
                  <span>{formatWhen(ev.ts)}</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      <section id="catalog">
        <div className="section-head">
          <div>
            <h2>Golden catalog</h2>
            <p>Only versions that pass the policy gate become golden and land in Artifactory.</p>
          </div>
        </div>
        <div className="panel demo-bar">
          <span className="label">Demo controls</span>
          <button className="btn-sm" disabled={busy} onClick={() => run('Scan complete', () => api.scan())}>
            Scan all
          </button>
          <button className="btn-sm" disabled={busy} onClick={() => run('Subscribers synced', () => api.syncAll())}>
            Sync subscribers
          </button>
          <button className="btn-sm" disabled={busy} onClick={runLiveDemo}>
            Inject CVE → promote → sync
          </button>
        </div>
        <div className="panel table-wrap">
          <table>
            <thead>
              <tr>
                <th>Package</th>
                <th>Golden</th>
                <th>Status</th>
                <th>Risk</th>
                <th>Subs</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {packages.map((pkg) => (
                <tr key={pkg.id}>
                  <td>
                    <div className="pkg-name">
                      {pkg.name}
                      <small>{pkg.ecosystem} · {pkg.description}</small>
                    </div>
                  </td>
                  <td className="mono">{pkg.golden_version}</td>
                  <td><StatusPill status={pkg.status} /></td>
                  <td className="mono">{pkg.risk_score}</td>
                  <td className="mono">{pkg.subscribers}</td>
                  <td>
                    <div className="actions">
                      <button
                        className="btn-sm danger"
                        disabled={busy}
                        onClick={() =>
                          run(`Injected CVE on ${pkg.name}`, () => api.injectCve(pkg.id))
                        }
                      >
                        Inject CVE
                      </button>
                      <button
                        className="btn-sm"
                        disabled={busy}
                        onClick={() =>
                          run(`Promoted ${pkg.name}`, () => api.promote(pkg.id))
                        }
                      >
                        Promote
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section id="artifactory">
        <div className="section-head">
          <div>
            <h2>Artifactory golden repos</h2>
            <p>One curated repo per ecosystem — the single source of safe versions.</p>
          </div>
        </div>
        <div className="repo-grid">
          {repos.map((repo) => (
            <div className="panel repo-card" key={repo.name}>
              <h3>{repo.name}</h3>
              <p>{repo.description}</p>
              <div className="repo-meta">
                <span>{repo.golden_count} golden</span>
                <span>{repo.artifact_count} artifacts</span>
                <span>{repo.ecosystem}</span>
              </div>
              <code className="hint-code">{repo.consume_hint}</code>
            </div>
          ))}
        </div>
      </section>

      <section id="subscribers">
        <div className="section-head">
          <div>
            <h2>Application subscribers</h2>
            <p>Business teams subscribe once. Auto-update keeps manifests on the golden line.</p>
          </div>
          <button
            className="btn btn-secondary"
            disabled={busy}
            onClick={() => run('All auto-update apps synced', () => api.syncAll())}
          >
            Sync all
          </button>
        </div>
        <div className="panel table-wrap">
          <table>
            <thead>
              <tr>
                <th>Application</th>
                <th>Team</th>
                <th>Packages</th>
                <th>Auto</th>
                <th>Drift</th>
                <th>Status</th>
                <th></th>
              </tr>
            </thead>
            <tbody>
              {subs.map((s) => (
                <tr key={s.id}>
                  <td className="pkg-name">{s.app_name}</td>
                  <td>{s.team}</td>
                  <td className="mono">{s.packages.length}</td>
                  <td>{s.auto_update ? 'On' : 'Off'}</td>
                  <td className="mono">{s.drift_count}</td>
                  <td><StatusPill status={s.sync_status} /></td>
                  <td>
                    <button
                      className="btn-sm"
                      disabled={busy}
                      onClick={() => run(`Synced ${s.app_name}`, () => api.syncOne(s.id))}
                    >
                      Sync
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <footer className="site-footer">
        <span>Golden Version · Hackathon demo — shift vulnerability resolution left</span>
        <span>API docs at <a href="http://localhost:8000/docs">/docs</a></span>
      </footer>

      {toast && (
        <div className={`toast ${toast.isError ? 'error' : ''}`}>{toast.message}</div>
      )}
    </div>
  )
}
