import { useEffect, useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import axios from 'axios'
import {
  AlertTriangle,
  CheckCircle2,
  Loader2,
  Mail,
  Pause,
  Play,
  Plug,
  Save,
  Send,
  ShieldAlert,
} from 'lucide-react'

const api = axios.create({ baseURL: '/api', timeout: 60000 })

interface SmtpStatus {
  host: string
  port: number
  use_starttls: boolean
  username: string
  sender_name: string
  sender_email: string
  daily_limit: number
  interval_seconds: number
  test_mode: boolean
  paused: boolean
  password_set: boolean
}

interface SmtpProbe {
  ok: boolean
  connected: boolean
  tls: boolean
  authenticated: boolean
  error: string | null
  diagnosis: string | null
  hints: string[]
  elapsed_ms: number | null
}

interface SendResult {
  ok: boolean
  simulated: boolean
  to: string | null
  error: string | null
  diagnosis: string | null
  hints: string[]
  elapsed_ms: number | null
}

function ResultBox({ ok, children }: { ok: boolean; children: React.ReactNode }) {
  return (
    <div
      className={`rounded-md border px-3 py-2 text-sm ${
        ok
          ? 'border-teal/40 bg-teal/10 text-ivory/85'
          : 'border-red-400/30 bg-red-500/10 text-ivory/85'
      }`}
    >
      {children}
    </div>
  )
}

function Diagnosis({ diagnosis, hints }: { diagnosis: string | null; hints: string[] }) {
  return (
    <>
      <div className="flex items-center gap-2 font-medium">
        <AlertTriangle size={14} /> {diagnosis ?? 'Request failed.'}
      </div>
      {hints.length > 0 && (
        <ul className="mt-1 list-disc space-y-0.5 pl-4 text-xs text-ivory/60">
          {hints.map((h) => (
            <li key={h}>{h}</li>
          ))}
        </ul>
      )}
    </>
  )
}

export default function SmtpSettings() {
  const qc = useQueryClient()
  const [form, setForm] = useState({
    host: 'smtp.hostinger.com',
    port: 587,
    use_starttls: true,
    username: '',
    sender_name: 'Jasoda Nandan Studio',
    sender_email: '',
    daily_limit: 50,
    interval_seconds: 30,
  })
  const [password, setPassword] = useState('')
  const [passwordSet, setPasswordSet] = useState(false)
  const [testMode, setTestMode] = useState(true)
  const [paused, setPaused] = useState(false)
  const [testTo, setTestTo] = useState('')
  const [probe, setProbe] = useState<SmtpProbe | null>(null)
  const [sendResult, setSendResult] = useState<SendResult | null>(null)

  const { data, isLoading } = useQuery({
    queryKey: ['smtp-status'],
    queryFn: () => api.get<SmtpStatus>('/smtp/status').then((r) => r.data),
  })

  useEffect(() => {
    if (!data) return
    setForm({
      host: data.host || 'smtp.hostinger.com',
      port: data.port || 587,
      use_starttls: data.use_starttls,
      username: data.username || '',
      sender_name: data.sender_name || '',
      sender_email: data.sender_email || '',
      daily_limit: data.daily_limit || 50,
      interval_seconds: data.interval_seconds ?? 30,
    })
    setPasswordSet(data.password_set)
    setTestMode(data.test_mode)
    setPaused(data.paused)
  }, [data])

  const testConnection = useMutation({
    mutationFn: () =>
      api
        .post<SmtpProbe>('/smtp/test-connection', {
          host: form.host,
          port: form.port,
          use_starttls: form.use_starttls,
          username: form.username,
          password: password || null,
        })
        .then((r) => r.data),
    onSuccess: (d) => {
      setProbe(d)
      setSendResult(null)
    },
  })

  const save = useMutation({
    mutationFn: () =>
      api
        .put<SmtpStatus>('/smtp/settings', {
          ...form,
          password: password || undefined,
          test_mode: testMode,
        })
        .then((r) => r.data),
    onSuccess: (d) => {
      setPasswordSet(d.password_set)
      setPassword('')
      qc.invalidateQueries({ queryKey: ['smtp-status'] })
    },
  })

  const sendTest = useMutation({
    mutationFn: () => api.post<SendResult>('/smtp/test-email', { to_email: testTo }).then((r) => r.data),
    onSuccess: (d) => setSendResult(d),
  })

  const togglePause = useMutation({
    mutationFn: (next: boolean) => api.post<SmtpStatus>('/smtp/pause', { paused: next }).then((r) => r.data),
    onSuccess: (d) => {
      setPaused(d.paused)
      qc.invalidateQueries({ queryKey: ['smtp-status'] })
    },
  })

  if (isLoading) return <p className="text-ivory/60">Loading…</p>

  const connected = probe?.ok === true

  return (
    <div>
      <header className="mb-8">
        <h1 className="text-2xl font-bold tracking-tight">SMTP Settings</h1>
        <p className="mt-1 text-sm text-ivory/60">
          Hostinger SMTP for email delivery. Manual test tools: test the connection, send a test email, and control
          the global sending switch. Nothing is sent while <b>Test mode</b> is on.
        </p>
      </header>

      {/* Test mode banner */}
      <div
        className={`mb-6 flex items-start gap-2 rounded-md border px-4 py-3 text-sm ${
          testMode
            ? 'border-gold/40 bg-gold/10 text-ivory/85'
            : 'border-red-400/40 bg-red-500/10 text-ivory/85'
        }`}
      >
        <ShieldAlert size={16} className={`mt-0.5 shrink-0 ${testMode ? 'text-gold' : 'text-red-400'}`} />
        <div>
          {testMode ? (
            <>
              <b>Test mode is ON</b> — test emails and campaign sends are <b>simulated</b>, never delivered. Turn it off
              only when you want real sending.
            </>
          ) : (
            <>
              <b>Test mode is OFF — real emails WILL be delivered.</b> A test email goes to the real recipient address.
            </>
          )}
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-5">
        {/* Left column: settings form */}
        <section className="card p-5 lg:col-span-3">
          <h2 className="flex items-center gap-2 text-sm font-semibold text-ivory/80">
            <Mail size={15} className="text-gold" /> Connection settings (Hostinger)
          </h2>

          <div className="mt-4 space-y-4">
            <div className="grid gap-3 md:grid-cols-3">
              <div className="md:col-span-2">
                <label className="mb-1 block text-xs font-medium text-ivory/60">SMTP host</label>
                <input
                  className="input font-mono text-xs"
                  value={form.host}
                  onChange={(e) => setForm((f) => ({ ...f, host: e.target.value }))}
                />
              </div>
              <div>
                <label className="mb-1 block text-xs font-medium text-ivory/60">Port</label>
                <input
                  className="input font-mono text-xs"
                  type="number"
                  value={form.port}
                  onChange={(e) => setForm((f) => ({ ...f, port: Number(e.target.value) }))}
                />
              </div>
            </div>

            <label className="flex items-center gap-2 text-sm text-ivory/75">
              <input
                type="checkbox"
                className="h-4 w-4 accent-[#C28A2A]"
                checked={form.use_starttls}
                onChange={(e) => setForm((f) => ({ ...f, use_starttls: e.target.checked }))}
              />
              Use STARTTLS (recommended — Hostinger uses port 587)
            </label>

            <div className="grid gap-3 md:grid-cols-2">
              <div>
                <label className="mb-1 block text-xs font-medium text-ivory/60">Username (full mailbox email)</label>
                <input
                  className="input font-mono text-xs"
                  value={form.username}
                  onChange={(e) => setForm((f) => ({ ...f, username: e.target.value }))}
                  placeholder="hello@yourdomain.com"
                />
              </div>
              <div>
                <label className="mb-1 block text-xs font-medium text-ivory/60">
                  Password {passwordSet && <span className="text-teal-light">(saved — leave blank to keep)</span>}
                </label>
                <input
                  className="input font-mono text-xs"
                  type="password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder={passwordSet ? '•••••••• (stored securely)' : 'mailbox password'}
                  autoComplete="new-password"
                />
              </div>
            </div>
            <p className="text-xs text-ivory/40">
              The password is stored in Windows Credential Manager and never shown again or sent to the frontend.
            </p>

            <div className="grid gap-3 md:grid-cols-2">
              <div>
                <label className="mb-1 block text-xs font-medium text-ivory/60">Sender name</label>
                <input
                  className="input"
                  value={form.sender_name}
                  onChange={(e) => setForm((f) => ({ ...f, sender_name: e.target.value }))}
                  placeholder="Jasoda Nandan Studio"
                />
              </div>
              <div>
                <label className="mb-1 block text-xs font-medium text-ivory/60">Sender email</label>
                <input
                  className="input font-mono text-xs"
                  value={form.sender_email}
                  onChange={(e) => setForm((f) => ({ ...f, sender_email: e.target.value }))}
                  placeholder="hello@yourdomain.com"
                />
              </div>
            </div>

            <div className="grid gap-3 md:grid-cols-2">
              <div>
                <label className="mb-1 block text-xs font-medium text-ivory/60">Daily sending limit</label>
                <input
                  className="input"
                  type="number"
                  min={1}
                  value={form.daily_limit}
                  onChange={(e) => setForm((f) => ({ ...f, daily_limit: Number(e.target.value) }))}
                />
              </div>
              <div>
                <label className="mb-1 block text-xs font-medium text-ivory/60">Seconds between sends</label>
                <input
                  className="input"
                  type="number"
                  min={0}
                  value={form.interval_seconds}
                  onChange={(e) => setForm((f) => ({ ...f, interval_seconds: Number(e.target.value) }))}
                />
              </div>
            </div>

            <label className="flex items-center gap-2 text-sm text-ivory/75">
              <input
                type="checkbox"
                className="h-4 w-4 accent-[#C28A2A]"
                checked={testMode}
                onChange={(e) => setTestMode(e.target.checked)}
              />
              Test mode — simulate sending, never deliver real emails
            </label>

            <div className="flex flex-wrap items-center gap-2">
              <button className="btn-primary" onClick={() => save.mutate()} disabled={save.isPending}>
                {save.isPending ? <Loader2 size={16} className="animate-spin" /> : <Save size={16} />}
                {save.isPending ? 'Saving…' : 'Save settings'}
              </button>
              <button
                className="btn-ghost"
                onClick={() => testConnection.mutate()}
                disabled={testConnection.isPending}
              >
                {testConnection.isPending ? <Loader2 size={16} className="animate-spin" /> : <Plug size={16} />}
                {testConnection.isPending ? 'Testing…' : 'Test connection'}
              </button>
              {save.isSuccess && (
                <span className="flex items-center gap-1 text-sm text-teal-light">
                  <CheckCircle2 size={14} /> Saved
                </span>
              )}
            </div>

            {testConnection.isError && (
              <p className="text-sm text-red-300">Could not reach the backend. Is the app running?</p>
            )}
            {probe && (
              <ResultBox ok={probe.ok}>
                {probe.ok ? (
                  <div>
                    <div className="flex items-center gap-2">
                      <CheckCircle2 size={14} className="text-teal-light" />
                      Connected to SMTP{probe.tls ? ' with STARTTLS' : ''}
                      {probe.authenticated ? ' and logged in' : ''} in {probe.elapsed_ms} ms
                    </div>
                    {probe.diagnosis && <p className="mt-1 text-xs text-ivory/60">{probe.diagnosis}</p>}
                  </div>
                ) : (
                  <Diagnosis diagnosis={probe.diagnosis} hints={probe.hints} />
                )}
              </ResultBox>
            )}
          </div>
        </section>

        {/* Right column: test email + kill switch */}
        <div className="space-y-6 lg:col-span-2">
          <section className="card p-5">
            <h2 className="flex items-center gap-2 text-sm font-semibold text-ivory/80">
              <Send size={15} className="text-gold" /> Send a test email
            </h2>
            <p className="mt-1 text-xs text-ivory/50">
              {testMode
                ? 'Test mode is on — the send is simulated and nothing is delivered.'
                : 'Test mode is off — this will send a REAL email to the address below.'}
            </p>
            <div className="mt-3 space-y-3">
              <input
                className="input font-mono text-xs"
                placeholder="you@yourdomain.com"
                value={testTo}
                onChange={(e) => setTestTo(e.target.value)}
              />
              <button
                className="btn-primary w-full justify-center"
                onClick={() => sendTest.mutate()}
                disabled={!testTo.trim() || sendTest.isPending}
              >
                {sendTest.isPending ? <Loader2 size={16} className="animate-spin" /> : <Send size={16} />}
                {sendTest.isPending ? 'Sending…' : testMode ? 'Simulate test email' : 'Send test email'}
              </button>
              {sendResult && (
                <ResultBox ok={sendResult.ok}>
                  {sendResult.ok ? (
                    <div className="flex items-center gap-2">
                      <CheckCircle2 size={14} className="text-teal-light" />
                      {sendResult.simulated
                        ? `Simulated — no real email sent to ${sendResult.to}`
                        : `Test email delivered to ${sendResult.to}`}
                    </div>
                  ) : (
                    <Diagnosis diagnosis={sendResult.diagnosis} hints={sendResult.hints} />
                  )}
                </ResultBox>
              )}
            </div>
          </section>

          <section className="card p-5">
            <h2 className="flex items-center gap-2 text-sm font-semibold text-ivory/80">
              <ShieldAlert size={15} className="text-gold" /> Global sending switch
            </h2>
            <p className="mt-1 text-xs text-ivory/50">
              Kill switch for all campaign sending. When paused, no email leaves the app.
            </p>
            <button
              className={`mt-3 w-full justify-center ${paused ? 'btn-primary' : 'btn-ghost'}`}
              onClick={() => togglePause.mutate(!paused)}
              disabled={togglePause.isPending}
            >
              {paused ? <Play size={16} /> : <Pause size={16} />}
              {paused ? 'Resume sending' : 'Pause all sending'}
            </button>
            <p className="mt-2 text-xs text-ivory/40">
              Status: <b>{paused ? 'Paused' : 'Active'}</b>
            </p>
          </section>
        </div>
      </div>
    </div>
  )
}
