import { Outlet } from 'react-router-dom'
import { Sidebar } from './Sidebar'

/** Shell layout with sidebar navigation. */
export function Layout() {
  return (
    <div className="flex min-h-screen bg-slate-950 text-slate-100">
      <Sidebar />
      <main className="flex-1 overflow-y-auto px-8 py-10">
        <Outlet />
      </main>
    </div>
  )
}
