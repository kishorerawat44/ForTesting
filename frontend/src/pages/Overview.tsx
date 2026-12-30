import { useQuery } from '@tanstack/react-query'
import {
  AlertTriangle,
  CheckCircle2,
  Inbox,
  MailCheck,
  MailX,
  Megaphone,
  Search,
  Send,
  SquarePen,
  Users,
} from 'lucide-react'
import { api } from '../api/client'

function StatCard({
  label,
  value,
  icon: Icon,
  accent = 'text-gold',
}: {
  label: string
  value: number
  icon: React.ElementType
  accent?: string
}) {
  return (
    <div className="card p-5">
      <div className="flex items-center justify-between">
        <span className="text-sm text-ivory/60">{label}</span>
        <Icon size={18} className={accent} />
      </div>
      <div className="mt-2 text-3xl font-bold text-ivory">{value}</div>
    </div>
  )
}

export default function Overview() {
  const { data, isLoading, error } = useQuery({ queryKey: ['overview'], queryFn: api.overview })
  const health = useQuery({ queryKey: ['health'], queryFn: api.health })

  if (isLoading) return <p className="text-ivory/60">Loading…</p>
  if (error || !data) {
    return (
      <div className="card p-6 text-ivory/80">
        <h2 className="text-lg font-semibold">Backend unreachable</h2>
        <p className="mt-1 text-sm text-ivory/60">
          Start the backend with <code className="text-gold">start.bat</code> (or{' '}
          <code className="text-gold">uvicorn app.main:app --port 8000</code> in{' '}
          <code className="text-gold">backend/</code>) and reload.
        </p>
      </div>
    )
  }

  return (
    <div>
      <header className="mb-8">
        <h1 className="text-2xl font-bold tracking-tight">Overview</h1>
        <p className="mt-1 text-sm text-ivory/60">
          All metrics below come from live database records — nothing is simulated.
        </p>
      </header>

      {health.data?.warnings?.length ? (
        <div className="mb-6 space-y-2">
          {health.data.warnings.map((w) => (
            <div key={w} className="flex items-start gap-2 rounded-md border border-gold/30 bg-gold/10 px-4 py-2 text-sm text-ivory/80">
              <AlertTriangle size={16} className="mt-0.5 shrink-0 text-gold" />
              {w}
            </div>
          ))}
        </div>
      ) : null}

      <div className="grid grid-cols-2 gap-4 md:grid-cols-4">
        <StatCard label="Total contacts" value={data.total_contacts} icon={Users} />
        <StatCard label="Researched companies" value={data.researched_companies} icon={Search} accent="text-teal" />
        <StatCard label="Generated emails" value={data.generated_emails} icon={SquarePen} />
        <StatCard label="Pending approvals" value={data.pending_approvals} icon={AlertTriangle} accent="text-gold" />
        <StatCard label="Approved emails" value={data.approved_emails} icon={CheckCircle2} accent="text-feather-green" />
        <StatCard label="Emails sent" value={data.emails_sent} icon={Send} accent="text-teal" />
        <StatCard label="Failed emails" value={data.failed_emails} icon={MailX} accent="text-red-400" />
        <StatCard label="Replies received" value={data.replies_received} icon={Inbox} accent="text-feather-blue" />
      </div>

      <div className="mt-8 grid gap-4 md:grid-cols-2">
        <div className="card p-5">
          <div className="flex items-center gap-2 text-sm font-semibold text-ivory/80">
            <Megaphone size={16} className="text-gold" />
            Campaigns
          </div>
          <div className="mt-3 flex items-end gap-6">
            <div>
              <div className="text-2xl font-bold">{data.campaigns}</div>
              <div className="text-xs text-ivory/50">total campaigns</div>
            </div>
            <div>
              <div className="text-2xl font-bold text-teal">{data.campaigns_active}</div>
              <div className="text-xs text-ivory/50">active</div>
            </div>
          </div>
        </div>
        <div className="card p-5">
          <div className="flex items-center gap-2 text-sm font-semibold text-ivory/80">
            <MailCheck size={16} className="text-gold" />
            Phase 1 status
          </div>
          <ul className="mt-3 space-y-1.5 text-sm text-ivory/70">
            <li>✅ Backend + SQLite database running</li>
            <li>✅ Excel / CSV import with validation</li>
            <li>✅ Campaigns and contacts</li>
            <li className="text-ivory/40">◦ AI (LM Studio) — Phase 2</li>
            <li className="text-ivory/40">◦ Research — Phase 3</li>
            <li className="text-ivory/40">◦ Emails, approval, SMTP — Phases 4–5</li>
          </ul>
        </div>
      </div>
    </div>
  )
}
