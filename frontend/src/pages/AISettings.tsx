import { useEffect, useState } from 'react'
import { useMutation } from '@tanstack/react-query'
import axios from 'axios'
import {
  AlertTriangle,
  CheckCircle2,
  Circle,
  Loader2,
  Plug,
  Save,
  Send,
  XCircle,
} from 'lucide-react'

const DEFAULT_BASE_URL = 'http://localhost:1234/v1'

interface ProbeResult {
  ok: boolean
  reachable: boolean
  base_url: string
  models: string[]
  error: string | null
  diagnosis: string | null
  hints: string[]
  elapsed_ms: number | null
}

interface PromptResult {
  ok: boolean
  reply: string | null
  error: string | null
  diagnosis: string | null
  hints: string[]
  elapsed_ms: number | null
}

interface StatusPayload {
  base_url: string
  api_key_set: boolean
  model: string | null
  probe: ProbeResult
}

const api = axios.create({ baseURL: '/api', timeout: 90000 })

const LM_STUDIO_STEPS = [
  {
    title: 'Open LM Studio on this PC',
    body: 'JN MailPilot talks to LM Studio running on the same computer. LM Studio must be open while you use AI features.',
  },
  {
    title: 'Load a model',
    body: 'In LM Studio, go to the model library, download a chat model you like, and load it. Any chat/instruct model works — the app auto-detects it.',
  },
  {
    title: 'Start the local server',
    body: "Open the Developer tab (the </> icon) and click 'Start Server'. It should say the server is running at http://localhost:1234.",
  },
  {
    title: 'Test the connection below',
    body: "Click 'Test connection'. If it succeeds, pick your model and click 'Test model'. That's it — you're connected.",
  },
]

function StepRow({
  done,
  active,
  index,
  title,
  body,
}: {
  done: boolean
  active: boolean
  index: number
  title: string
  body: string
}) {
  return (
    <li className="flex gap-3">
      <span className="mt-1 shrink-0">
        {done ? (
          <CheckCircle2 size={16} className="text-teal-light" />
        ) : active ? (
          <Circle size={16} className="text-gold" />
        ) : (
          <Circle size={16} className="text-ivory/30" />
        )}
      </span>
      <div>
        <div className={`text-sm font-medium ${done ? 'text-teal-light' : active ? 'text-gold' : 'text-ivory/80'}`}>
          {index + 1}. {title}
        </div>
        <p className="mt-0.5 text-xs leading-relaxed text-ivory/60">{body}</p>
      </div>
    </li>
  )
}

export default function AISettings() {
  const [baseUrl, setBaseUrl] = useState(DEFAULT_BASE_URL)
  const [apiKey, setApiKey] = useState('lm-studio')
  const [model, setModel] = useState('')
  const [status, setStatus] = useState<StatusPayload | null>(null)
  const [probe, setProbe] = useState<ProbeResult | null>(null)
  const [promptResult, setPromptResult] = useState<PromptResult | null>(null)
  const [loaded, setLoaded] = useState(false)

  // Load current effective settings + live probe on mount.
  useEffect(() => {
    api
      .get<StatusPayload>('/ai/status')
      .then((r) => {
        setStatus(r.data)
        setProbe(r.data.probe)
        setBaseUrl(r.data.base_url || DEFAULT_BASE_URL)
        if (r.data.model) setModel(r.data.model)
        setLoaded(true)
      })
      .catch(() => setLoaded(true))
  }, [])

  const testConnection = useMutation({
    mutationFn: () =>
      api
        .post<ProbeResult>('/ai/test-connection', { base_url: baseUrl, api_key: apiKey })
        .then((r) => r.data),
    onSuccess: (data) => {
      setProbe(data)
      setPromptResult(null)
      // Auto-select the first model if none chosen yet.
      if (data.ok && data.models.length > 0 && !data.models.includes(model)) {
        setModel(data.models[0])
      }
    },
  })

  const testPrompt = useMutation({
    mutationFn: () =>
      api
        .post<PromptResult>('/ai/test-prompt', { base_url: baseUrl, api_key: apiKey, model })
        .then((r) => r.data),
    onSuccess: (data) => setPromptResult(data),
  })

  const save = useMutation({
    mutationFn: () =>
      api
        .put<StatusPayload>('/ai/settings', { base_url: baseUrl, api_key: apiKey, model })
        .then((r) => r.data),
    onSuccess: (data) => {
      setStatus(data)
      setProbe(data.probe)
    },
  })

  const models = probe?.models ?? []
  const connected = probe?.ok === true
  const modelTested = promptResult?.ok === true

  return (
    <div>
      <header className="mb-8">
        <h1 className="text-2xl font-bold tracking-tight">AI Settings</h1>
        <p className="mt-1 text-sm text-ivory/60">
          Connect JN MailPilot to LM Studio running on this PC. No cloud AI, no paid API — everything stays local.
        </p>
      </header>

      <div className="grid gap-6 lg:grid-cols-5">
        {/* Left: status + steps */}
        <div className="space-y-6 lg:col-span-2">
          <section className="card p-5">
            <h2 className="text-sm font-semibold text-ivory/80">Connection status</h2>
            <div className="mt-3 flex items-center gap-2">
              {testConnection.isPending ? (
                <Loader2 size={18} className="animate-spin text-gold" />
              ) : connected ? (
                <CheckCircle2 size={18} className="text-teal-light" />
              ) : (
                <XCircle size={18} className="text-red-400" />
              )}
              <span className={`text-sm font-medium ${connected ? 'text-teal-light' : 'text-red-300'}`}>
                {testConnection.isPending
                  ? 'Checking…'
                  : connected
                    ? `Connected — ${models.length} model${models.length === 1 ? '' : 's'} available`
                    : 'Not connected'}
              </span>
            </div>
            {modelTested && (
              <div className="mt-2 flex items-center gap-2 text-sm text-teal-light">
                <CheckCircle2 size={16} /> Model answered — ready to use
              </div>
            )}
            {loaded && !connected && probe?.diagnosis && (
              <p className="mt-3 text-sm text-ivory/70">{probe.diagnosis}</p>
            )}
            {loaded && !connected && probe?.hints && probe.hints.length > 0 && (
              <ul className="mt-2 space-y-1 text-xs text-ivory/50">
                {probe.hints.map((h) => (
                  <li key={h} className="flex gap-1.5">
                    <AlertTriangle size={12} className="mt-0.5 shrink-0 text-gold" />
                    {h}
                  </li>
                ))}
              </ul>
            )}
          </section>

          <section className="card p-5">
            <h2 className="text-sm font-semibold text-ivory/80">Setup guide — 4 steps</h2>
            <ol className="mt-3 space-y-3">
              {LM_STUDIO_STEPS.map((s, i) => (
                <StepRow
                  key={s.title}
                  index={i}
                  title={s.title}
                  body={s.body}
                  done={modelTested || (connected && i < 3)}
                  active={!modelTested && connected && i === 3}
                />
              ))}
            </ol>
            <p className="mt-4 rounded-md border border-midnight-600 bg-midnight-700 px-3 py-2 text-xs text-ivory/60">
              Browser check: open{' '}
              <a
                className="text-gold"
                href={baseUrl.replace(/\/v1\/?$/, '') + '/v1/models'}
                target="_blank"
                rel="noreferrer"
              >
                {baseUrl.replace(/\/v1\/?$/, '')}/v1/models
              </a>{' '}
              — if you see JSON with your model, LM Studio is ready.
            </p>
          </section>
        </div>

        {/* Right: form */}
        <div className="space-y-6 lg:col-span-3">
          <section className="card p-5">
            <h2 className="text-sm font-semibold text-ivory/80">Connection settings</h2>

            <div className="mt-4 space-y-4">
              <div>
                <label className="mb-1 block text-xs font-medium text-ivory/60">LM Studio Base URL</label>
                <input
                  className="input font-mono text-xs"
                  value={baseUrl}
                  onChange={(e) => setBaseUrl(e.target.value)}
                  placeholder="http://localhost:1234/v1"
                />
                <p className="mt-1 text-xs text-ivory/40">
                  Shown in LM Studio's Developer tab. We add http:// and /v1 automatically if missing.
                </p>
              </div>

              <div>
                <label className="mb-1 block text-xs font-medium text-ivory/60">API key</label>
                <input
                  className="input font-mono text-xs"
                  value={apiKey}
                  onChange={(e) => setApiKey(e.target.value)}
                  placeholder="lm-studio"
                />
                <p className="mt-1 text-xs text-ivory/40">
                  LM Studio needs no key by default — leave as <code>lm-studio</code>. Only change this if you enabled an API key in LM Studio.
                </p>
              </div>

              <div className="flex gap-2">
                <button
                  className="btn-primary"
                  onClick={() => testConnection.mutate()}
                  disabled={testConnection.isPending}
                >
                  {testConnection.isPending ? <Loader2 size={16} className="animate-spin" /> : <Plug size={16} />}
                  {testConnection.isPending ? 'Testing…' : 'Test connection'}
                </button>
              </div>

              {/* Test result */}
              {testConnection.isError && (
                <p className="text-sm text-red-300">
                  Could not reach the backend. Is the app running? (start.bat)
                </p>
              )}
              {probe && !testConnection.isPending && (
                <div
                  className={`rounded-md border px-3 py-2 text-sm ${
                    connected
                      ? 'border-teal/40 bg-teal/10 text-ivory/80'
                      : 'border-red-400/30 bg-red-500/10 text-ivory/80'
                  }`}
                >
                  {connected ? (
                    <span>
                      Connected to {probe.base_url} in {probe.elapsed_ms ?? '?'} ms — found {models.length} model
                      {models.length === 1 ? '' : 's'}.
                    </span>
                  ) : (
                    <>
                      <div className="font-medium">{probe.diagnosis ?? 'Connection failed.'}</div>
                      {probe.hints.length > 0 && (
                        <ul className="mt-1 list-disc space-y-0.5 pl-4 text-xs text-ivory/60">
                          {probe.hints.map((h) => (
                            <li key={h}>{h}</li>
                          ))}
                        </ul>
                      )}
                    </>
                  )}
                </div>
              )}

              {/* Model picker */}
              {connected && (
                <div>
                  <label className="mb-1 block text-xs font-medium text-ivory/60">Model</label>
                  <select
                    className="input"
                    value={model}
                    onChange={(e) => {
                      setModel(e.target.value)
                      setPromptResult(null)
                    }}
                  >
                    {models.map((m) => (
                      <option key={m} value={m}>
                        {m}
                      </option>
                    ))}
                    {!models.includes(model) && model && <option value={model}>{model}</option>}
                  </select>
                  <p className="mt-1 text-xs text-ivory/40">
                    Models currently loaded in LM Studio. Auto-detected — switch models in LM Studio and re-test to refresh.
                  </p>
                </div>
              )}

              <div className="flex gap-2">
                {connected && (
                  <button
                    className="btn-ghost"
                    onClick={() => testPrompt.mutate()}
                    disabled={!model || testPrompt.isPending}
                  >
                    {testPrompt.isPending ? <Loader2 size={16} className="animate-spin" /> : <Send size={16} />}
                    {testPrompt.isPending ? 'Waiting for model…' : 'Test model'}
                  </button>
                )}
                <button className="btn-primary" onClick={() => save.mutate()} disabled={save.isPending}>
                  {save.isPending ? <Loader2 size={16} className="animate-spin" /> : <Save size={16} />}
                  {save.isPending ? 'Saving…' : 'Save settings'}
                </button>
                {save.isSuccess && (
                  <span className="flex items-center gap-1 text-sm text-teal-light">
                    <CheckCircle2 size={14} /> Saved
                  </span>
                )}
              </div>

              {promptResult && (
                <div
                  className={`rounded-md border px-3 py-2 text-sm ${
                    promptResult.ok
                      ? 'border-teal/40 bg-teal/10 text-ivory/80'
                      : 'border-red-400/30 bg-red-500/10 text-ivory/80'
                  }`}
                >
                  {promptResult.ok ? (
                    <span>
                      Model replied in {promptResult.elapsed_ms ?? '?'} ms: <span className="font-mono text-xs">{promptResult.reply}</span>
                    </span>
                  ) : (
                    <>
                      <div className="font-medium">{promptResult.diagnosis ?? 'Model test failed.'}</div>
                      {promptResult.hints.length > 0 && (
                        <ul className="mt-1 list-disc space-y-0.5 pl-4 text-xs text-ivory/60">
                          {promptResult.hints.map((h) => (
                            <li key={h}>{h}</li>
                          ))}
                        </ul>
                      )}
                    </>
                  )}
                </div>
              )}
            </div>
          </section>

          <section className="card border-midnight-600 p-5 text-xs leading-relaxed text-ivory/50">
            <p className="font-semibold text-ivory/70">How the app uses AI</p>
            <p className="mt-1">
              Once connected, the research, analysis, email-writing and quality agents (Phases 3–4) call the model you
              selected above. Nothing is sent to any external AI service — every request goes to LM Studio on this PC.
            </p>
          </section>
        </div>
      </div>
    </div>
  )
}
