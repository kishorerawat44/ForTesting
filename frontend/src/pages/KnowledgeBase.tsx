import { useEffect, useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { CheckCircle2, Save } from 'lucide-react'
import { api } from '../api/client'

export default function KnowledgeBase() {
  const qc = useQueryClient()
  const { data, isLoading } = useQuery({ queryKey: ['knowledge-base'], queryFn: api.knowledgeBase })
  const [content, setContent] = useState('')
  const [dirty, setDirty] = useState(false)

  useEffect(() => {
    if (data && !dirty) setContent(data.content)
  }, [data, dirty])

  const save = useMutation({
    mutationFn: () => api.saveKnowledgeBase(content),
    onSuccess: () => {
      setDirty(false)
      qc.invalidateQueries({ queryKey: ['knowledge-base'] })
    },
  })

  if (isLoading) return <p className="text-ivory/60">Loading…</p>

  return (
    <div>
      <header className="mb-6 flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Knowledge Base</h1>
          <p className="mt-1 text-sm text-ivory/60">
            Studio introduction, services, tone and outreach rules. AI agents read this when writing emails (Phase 2+).
          </p>
        </div>
        <button className="btn-primary" disabled={!dirty || save.isPending} onClick={() => save.mutate()}>
          <Save size={16} /> {save.isPending ? 'Saving…' : 'Save'}
        </button>
      </header>

      {save.isSuccess && !dirty && (
        <div className="mb-4 flex items-center gap-2 text-sm text-teal-light">
          <CheckCircle2 size={14} /> Saved to {save.data?.path}
        </div>
      )}

      <textarea
        className="input min-h-[60vh] font-mono text-xs leading-relaxed"
        value={content}
        onChange={(e) => {
          setContent(e.target.value)
          setDirty(true)
        }}
        spellCheck={false}
      />
      <p className="mt-2 text-xs text-ivory/40">
        Markdown file: <code>{data?.path}</code> — edit freely; never claim unverified clients or awards.
      </p>
    </div>
  )
}
