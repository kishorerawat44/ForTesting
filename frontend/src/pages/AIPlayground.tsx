import { useState } from 'react'
import { useMutation } from '@tanstack/react-query'
import axios from 'axios'
import { AlertTriangle, Braces, CheckCircle2, Eraser, Loader2, Send } from 'lucide-react'

const api = axios.create({ baseURL: '/api', timeout: 180000 })

interface ChatResponse {
  ok: boolean
  content: string | null
  model: string | null
  error: string | null
  diagnosis: string | null
  hints: string[]
  elapsed_ms: number | null
}

interface StructuredResponse {
  ok: boolean
  parsed: unknown
  raw: string | null
  model: string | null
  error: string | null
  diagnosis: string | null
  hints: string[]
  elapsed_ms: number | null
}

const SAMPLE_PROMPT =
  'Write a short, friendly one-paragraph introduction for Jasoda Nandan Studio, an independent creative & technology studio, to an engineering company. Keep it under 80 words.'

export default function AIPlayground() {
  const [prompt, setPrompt] = useState('')
  const [temperature, setTemperature] = useState(0.7)
  const [structuredPrompt, setStructuredPrompt] = useState(
    'Company: Acme Engineering Pvt Ltd, based in India. Summarise the company in JSON with company_name, industry and a one-line summary.',
  )
  const [structuredResult, setStructuredResult] = useState<StructuredResponse | null>(null)

  const chat = useMutation({
    mutationFn: () =>
      api
        .post<ChatResponse>('/ai/chat', {
          messages: [
            { role: 'system', content: 'You are a helpful assistant inside JN MailPilot, a business outreach tool.' },
            { role: 'user', content: prompt },
          ],
          temperature,
        })
        .then((r) => r.data),
  })

  const structured = useMutation({
    mutationFn: () =>
      api
        .post<StructuredResponse>('/ai/test-structured', {
          prompt: structuredPrompt,
          schema_hint: '{"company_name": string, "industry": string, "summary": string}',
        })
        .then((r) => r.data),
    onSuccess: (data) => setStructuredResult(data),
  })

  return (
    <div>
      <header className="mb-8">
        <h1 className="text-2xl font-bold tracking-tight">AI Playground</h1>
        <p className="mt-1 text-sm text-ivory/60">
          Manual test bench: type a prompt and see exactly what the model answers through your LM Studio connection.
        </p>
      </header>

      <div className="grid gap-6 lg:grid-cols-2">
        {/* Chat */}
        <section className="card p-5">
          <h2 className="flex items-center gap-2 text-sm font-semibold text-ivory/80">
            <Send size={15} className="text-gold" /> Chat test
          </h2>

          <div className="mt-3 space-y-3">
            <textarea
              className="input min-h-[120px]"
              placeholder="Type your prompt…"
              value={prompt}
              onChange={(e) => setPrompt(e.target.value)}
            />
            <div className="flex flex-wrap items-center gap-2">
              <button
                className="btn-primary"
                onClick={() => chat.mutate()}
                disabled={!prompt.trim() || chat.isPending}
              >
                {chat.isPending ? <Loader2 size={16} className="animate-spin" /> : <Send size={16} />}
                {chat.isPending ? 'Waiting for model…' : 'Send'}
              </button>
              <button
                className="btn-ghost"
                onClick={() => {
                  setPrompt(SAMPLE_PROMPT)
                  setTemperature(0.7)
                }}
              >
                Use sample prompt
              </button>
              <button className="btn-ghost" onClick={() => chat.reset()} title="Clear result">
                <Eraser size={14} /> Clear
              </button>
              <label className="ml-auto flex items-center gap-2 text-xs text-ivory/50">
                temperature
                <input
                  type="range"
                  min={0}
                  max={1.5}
                  step={0.1}
                  value={temperature}
                  onChange={(e) => setTemperature(Number(e.target.value))}
                  className="w-24 accent-[#C28A2A]"
                />
                <span className="w-8 font-mono">{temperature.toFixed(1)}</span>
              </label>
            </div>

            {chat.data && (
              <div
                className={`rounded-md border px-3 py-2 text-sm ${
                  chat.data.ok
                    ? 'border-teal/40 bg-teal/10 text-ivory/85'
                    : 'border-red-400/30 bg-red-500/10 text-ivory/85'
                }`}
              >
                {chat.data.ok ? (
                  <>
                    <div className="mb-1 flex items-center gap-2 text-xs text-teal-light">
                      <CheckCircle2 size={13} /> {chat.data.model} · {chat.data.elapsed_ms} ms
                    </div>
                    <div className="whitespace-pre-wrap">{chat.data.content}</div>
                  </>
                ) : (
                  <>
                    <div className="flex items-center gap-2 font-medium">
                      <AlertTriangle size={14} /> {chat.data.diagnosis ?? 'Request failed.'}
                    </div>
                    {chat.data.hints.length > 0 && (
                      <ul className="mt-1 list-disc space-y-0.5 pl-4 text-xs text-ivory/60">
                        {chat.data.hints.map((h) => (
                          <li key={h}>{h}</li>
                        ))}
                      </ul>
                    )}
                  </>
                )}
              </div>
            )}
            {chat.isError && (
              <p className="text-sm text-red-300">Could not reach the backend. Is the app running?</p>
            )}
          </div>
        </section>

        {/* Structured */}
        <section className="card p-5">
          <h2 className="flex items-center gap-2 text-sm font-semibold text-ivory/80">
            <Braces size={15} className="text-gold" /> Structured JSON test
          </h2>
          <p className="mt-1 text-xs text-ivory/50">
            Checks whether the model reliably returns valid JSON — the format every agent will rely on.
          </p>

          <div className="mt-3 space-y-3">
            <textarea
              className="input min-h-[90px]"
              value={structuredPrompt}
              onChange={(e) => setStructuredPrompt(e.target.value)}
            />
            <div className="flex gap-2">
              <button
                className="btn-primary"
                onClick={() => structured.mutate()}
                disabled={!structuredPrompt.trim() || structured.isPending}
              >
                {structured.isPending ? <Loader2 size={16} className="animate-spin" /> : <Braces size={16} />}
                {structured.isPending ? 'Asking model for JSON…' : 'Test JSON output'}
              </button>
            </div>

            {structuredResult && (
              <div
                className={`rounded-md border px-3 py-2 text-sm ${
                  structuredResult.ok
                    ? 'border-teal/40 bg-teal/10 text-ivory/85'
                    : 'border-red-400/30 bg-red-500/10 text-ivory/85'
                }`}
              >
                {structuredResult.ok ? (
                  <>
                    <div className="mb-1 flex items-center gap-2 text-xs text-teal-light">
                      <CheckCircle2 size={13} /> Valid JSON · {structuredResult.elapsed_ms} ms
                    </div>
                    <pre className="overflow-auto text-xs text-ivory/80">
                      {JSON.stringify(structuredResult.parsed, null, 2)}
                    </pre>
                  </>
                ) : (
                  <>
                    <div className="flex items-center gap-2 font-medium">
                      <AlertTriangle size={14} /> {structuredResult.diagnosis ?? 'Test failed.'}
                    </div>
                    {structuredResult.raw && (
                      <pre className="mt-1 max-h-40 overflow-auto whitespace-pre-wrap text-xs text-ivory/60">
                        {structuredResult.raw}
                      </pre>
                    )}
                    {structuredResult.hints.length > 0 && (
                      <ul className="mt-1 list-disc space-y-0.5 pl-4 text-xs text-ivory/60">
                        {structuredResult.hints.map((h) => (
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
      </div>

      <p className="mt-6 text-xs text-ivory/40">
        This playground only talks to your local LM Studio model, selected in AI Settings. Nothing is sent to any cloud
        service and no email is involved.
      </p>
    </div>
  )
}
