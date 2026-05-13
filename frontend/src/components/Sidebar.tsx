import { ActivitySquare, LayoutDashboard, NotebookPen, Workflow } from 'lucide-react'
import { NavLink } from 'react-router-dom'

const linkBase =
  'flex items-center gap-2 rounded-lg px-3 py-2 text-sm font-medium transition hover:bg-slate-800'

/** Primary navigation rail. */
export function Sidebar() {
  return (
    <aside className="w-64 border-r border-slate-800 bg-slate-950/80 px-4 py-8 backdrop-blur">
      <div className="mb-10 flex items-center gap-2 px-2">
        <ActivitySquare className="h-7 w-7 text-emerald-400" />
        <div>
          <div className="text-xs uppercase tracking-[0.2em] text-slate-500">CortexFlow</div>
          <div className="text-lg font-semibold text-white">Control Room</div>
        </div>
      </div>
      <nav className="flex flex-col gap-2">
        <NavLink
          to="/"
          className={({ isActive }) =>
            `${linkBase} ${isActive ? 'bg-slate-800 text-white' : 'text-slate-300'}`
          }
        >
          <LayoutDashboard className="h-4 w-4" />
          Dashboard
        </NavLink>
        <NavLink
          to="/workflows"
          className={({ isActive }) =>
            `${linkBase} ${isActive ? 'bg-slate-800 text-white' : 'text-slate-300'}`
          }
        >
          <Workflow className="h-4 w-4" />
          Workflows
        </NavLink>
        <NavLink
          to="/notes"
          className={({ isActive }) =>
            `${linkBase} ${isActive ? 'bg-slate-800 text-white' : 'text-slate-300'}`
          }
        >
          <NotebookPen className="h-4 w-4" />
          Notes + RAG
        </NavLink>
      </nav>
      <div className="mt-12 rounded-xl border border-slate-800 bg-slate-900/60 p-4 text-xs text-slate-400">
        Streams telemetry from <span className="text-emerald-300">/ws</span>. REST docs live at{' '}
        <span className="text-emerald-300">/docs</span> on the API host.
      </div>
    </aside>
  )
}
