import { Construction } from 'lucide-react'

export default function Placeholder({
  title,
  phase,
  description,
}: {
  title: string
  phase: string
  description: string
}) {
  return (
    <div>
      <header className="mb-8">
        <h1 className="text-2xl font-bold tracking-tight">{title}</h1>
      </header>
      <div className="card flex max-w-xl items-start gap-3 p-6">
        <Construction className="mt-0.5 shrink-0 text-gold" size={20} />
        <div>
          <p className="font-semibold text-ivory">Planned for {phase}</p>
          <p className="mt-1 text-sm text-ivory/60">{description}</p>
        </div>
      </div>
    </div>
  )
}
