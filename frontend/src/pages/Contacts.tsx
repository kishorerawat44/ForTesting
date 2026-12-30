import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { api } from '../api/client'

export default function Contacts() {
  const campaigns = useQuery({ queryKey: ['campaigns'], queryFn: api.campaigns })

  if (campaigns.isLoading) return <p className="text-ivory/60">Loading…</p>
  const list = campaigns.data ?? []
  const total = list.reduce((acc, c) => acc + c.contact_count, 0)

  return (
    <div>
      <header className="mb-8">
        <h1 className="text-2xl font-bold tracking-tight">Contacts</h1>
        <p className="mt-1 text-sm text-ivory/60">
          {total} contact{total === 1 ? '' : 's'} across {list.length} campaign{list.length === 1 ? '' : 's'}.
          Contacts live inside campaigns — open one to view or edit its list.
        </p>
      </header>

      {list.length === 0 ? (
        <div className="card p-8 text-center text-ivory/50">
          No contacts yet. <Link to="/campaigns" className="text-gold">Create a campaign</Link> and import an Excel file.
        </div>
      ) : (
        <div className="grid gap-4 md:grid-cols-2">
          {list.map((c) => (
            <Link key={c.id} to={`/campaigns/${c.id}`} className="card block p-5 transition hover:border-gold">
              <div className="flex items-center justify-between">
                <span className="font-medium text-ivory">{c.name}</span>
                <span className="text-sm text-ivory/50">{c.contact_count} contacts</span>
              </div>
              <div className="mt-1 text-xs text-ivory/40">{c.status}</div>
            </Link>
          ))}
        </div>
      )}
    </div>
  )
}
