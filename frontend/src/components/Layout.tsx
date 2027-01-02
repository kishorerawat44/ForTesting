import { NavLink, Outlet } from 'react-router-dom'
import {
  BarChart3,
  BookOpen,
  Bot,
  CheckSquare,
  FlaskConical,
  Inbox,
  LayoutDashboard,
  Mail,
  Megaphone,
  Search,
  Send,
  Settings,
  Users,
} from 'lucide-react'

const NAV = [
  { to: '/', label: 'Overview', icon: LayoutDashboard, end: true },
  { to: '/contacts', label: 'Contacts', icon: Users },
  { to: '/research', label: 'Research', icon: Search },
  { to: '/campaigns', label: 'Campaigns', icon: Megaphone },
  { to: '/approvals', label: 'Email Approvals', icon: CheckSquare },
  { to: '/sent', label: 'Sent Emails', icon: Send },
  { to: '/replies', label: 'Replies', icon: Inbox },
  { to: '/analytics', label: 'Analytics', icon: BarChart3 },
  { to: '/knowledge-base', label: 'Knowledge Base', icon: BookOpen },
  { to: '/ai-settings', label: 'AI Settings', icon: Bot },
  { to: '/playground', label: 'AI Playground', icon: FlaskConical },
  { to: '/smtp-settings', label: 'SMTP Settings', icon: Mail },
  { to: '/settings', label: 'Application Settings', icon: Settings },
]

export default function Layout() {
  return (
    <div className="flex min-h-screen bg-midnight text-ivory">
      {/* Sidebar */}
      <aside className="flex w-64 shrink-0 flex-col border-r border-midnight-600 bg-midnight-800">
        <div className="border-b border-midnight-600 px-5 py-5">
          <div className="flex items-center gap-2">
            <span className="inline-block h-2.5 w-2.5 rounded-full bg-gold" />
            <span className="text-lg font-bold tracking-tight text-ivory">JN MailPilot</span>
          </div>
          <p className="mt-1 text-xs text-ivory/50">Jasoda Nandan Studio</p>
        </div>
        <nav className="flex-1 overflow-y-auto px-3 py-4">
          <ul className="space-y-1">
            {NAV.map(({ to, label, icon: Icon, end }) => (
              <li key={to}>
                <NavLink
                  to={to}
                  end={end}
                  className={({ isActive }) =>
                    `flex items-center gap-3 rounded-md px-3 py-2 text-sm transition ${
                      isActive
                        ? 'bg-midnight-700 font-semibold text-gold'
                        : 'text-ivory/70 hover:bg-midnight-700 hover:text-ivory'
                    }`
                  }
                >
                  <Icon size={16} />
                  {label}
                </NavLink>
              </li>
            ))}
          </ul>
        </nav>
        <div className="border-t border-midnight-600 px-5 py-4 text-xs text-ivory/40">
          v1.0 · Phase 1 foundation
        </div>
      </aside>

      {/* Main */}
      <main className="min-w-0 flex-1 overflow-y-auto">
        <div className="mx-auto max-w-6xl px-8 py-8">
          <Outlet />
        </div>
      </main>
    </div>
  )
}
