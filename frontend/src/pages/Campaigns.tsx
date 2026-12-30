import { useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { Plus, Archive, Pause, Play } from 'lucide-react'
import { api } from '../api/client'
import type { Campaign } from '../types'

const STATUS_STYLES: Record<string, string> = {
  draft: 'bg-midnight-600 text-ivory/70',
  active: 'bg-teal/20 text-teal-light',
  paused: 'bg-gold/20 text-gold',
  archived: 'bg-midnight-700 text-ivory/40',
}

export default function Campaigns() {
  const qc = useQueryClient()
  const { data: campaigns, isLoading } = useQuery({ queryKey: ['campaigns'], queryFn: api.campaigns })
  const [showCreate, setShowCreate] = useState(false)
  const [name, setName] = useState('')
  const [description, setDescription] = useState('')

  const create = useMutation({
    mutationFn: () => api.createCampaign({ name, description: description || undefined }),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['campaigns'] })
      setShowCreate(false)
      setName('')
      setDescription('')
    },
  })

  const setStatus = useMutation({
    mutationFn: ({ id, status }: { id: number; status: string }) => api.setCampaignStatus(id, status),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['campaigns'] }),
  })

  if (isLoading) return <p className="text-ivory/60">Loading…</p>

  const list: Campaign[] = campaigns ?? []

  return (
    <div>
      <header className="mb-8 flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Campaigns</h1>
          <p className="mt-1 text-sm text-ivory/60">
            Each campaign holds one uploaded contact list, its research, emails and sends.
          </p>
        </div>
        <button className="btn-primary" onClick={() => setShowCreate((v) => !v)}>
          <Plus size={16} /> New Campaign
        </button>
      </header>

      {showCreate && (
        <form
          className="card mb-6 max-w-xl space-y-3 p-5"
          onSubmit={(e) => {
            e.preventDefault()
            if (name.trim()) create.mutate()
          }}
        >
          <div>
            <label className="mb-1 block text-xs font-medium text-ivory/60">Campaign name *</label>
            <input
              className="input"
              value={name}
              onChange={(e) => setName(e.target.value)}
              placeholder="e.g. Campaign 001 — Engineering Companies"
              autoFocus
            />
          </div>
          <div>
            <label className="mb-1 block text-xs font-medium text-ivory/60">Description</label>
            <textarea
              className="input"
              rows={2}
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              placeholder="Optional"
            />
          </div>
          <div className="flex gap-2">
            <button type="submit" className="btn-primary" disabled={!name.trim() || create.isPending}>
              Create
            </button>
            <button type="button" className="btn-ghost" onClick={() => setShowCreate(false)}>
              Cancel
            </button>
          </div>
        </form>
      )}

      {list.length === 0 ? (
        <div className="card p-8 text-center text-ivory/50">
          No campaigns yet. Create one to start importing contacts.
        </div>
      ) : (
        <div className="overflow-hidden card">
          <table className="table w-full">
            <thead className="border-b border-midnight-600">
              <tr>
                <th>Campaign</th>
                <th>Status</th>
                <th>Contacts</th>
                <th>Created</th>
                <th className="text-right">Actions</th>
              </tr>
            </thead>
            <tbody>
              {list.map((c) => (
                <tr key={c.id} className="border-b border-midnight-700 last:border-0">
                  <td>
                    <Link to={`/campaigns/${c.id}`} className="font-medium text-ivory hover:text-gold">
                      {c.name}
                    </Link>
                    {c.description && <div className="text-xs text-ivory/40">{c.description}</div>}
                  </td>
                  <td>
                    <span className={`badge ${STATUS_STYLES[c.status] ?? 'bg-midnight-600'}`}>{c.status}</span>
                  </td>
                  <td>{c.contact_count}</td>
                  <td className="text-ivory/50">{new Date(c.created_at).toLocaleDateString()}</td>
                  <td>
                    <div className="flex justify-end gap-2">
                      {c.status === 'active' ? (
                        <button className="btn-ghost !px-2 !py-1 text-xs" onClick={() => setStatus.mutate({ id: c.id, status: 'paused' })}>
                          <Pause size={13} /> Pause
                        </button>
                      ) : c.status !== 'archived' ? (
                        <button className="btn-ghost !px-2 !py-1 text-xs" onClick={() => setStatus.mutate({ id: c.id, status: 'active' })}>
                          <Play size={13} /> Activate
                        </button>
                      ) : null}
                      {c.status !== 'archived' && (
                        <button className="btn-ghost !px-2 !py-1 text-xs" onClick={() => setStatus.mutate({ id: c.id, status: 'archived' })}>
                          <Archive size={13} /> Archive
                        </button>
                      )}
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}
