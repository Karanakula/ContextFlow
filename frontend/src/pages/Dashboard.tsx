import { useQuery } from '@tanstack/react-query'
import { Activity, RadioTower } from 'lucide-react'
import { TelemetryChart } from '../components/TelemetryChart'
import { WorkflowGraph } from '../components/WorkflowGraph'
import { fetchTelemetry } from '../api/telemetry'
import { useWebSocket } from '../hooks/useWebSocket'
import { useTelemetryStore } from '../store/telemetry'

/** Live telemetry cockpit with charts, graph preview, and WS-driven panels. */
export function Dashboard() {
  useWebSocket(true)
  const feed = useTelemetryStore((s) => s.feed)
  const active = useTelemetryStore((s) => s.active)
  const connection = useTelemetryStore((s) => s.connection)

  const telemetryQuery = useQuery({
    queryKey: ['telemetry'],
    queryFn: fetchTelemetry,
    refetchInterval: 10000,
  })

  const primaryActive = Object.entries(active)[0]

  return (
    <div className="space-y-10">
      <header className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <p className="text-xs uppercase tracking-[0.4em] text-slate-500">Realtime</p>
          <h1 className="text-3xl font-semibold text-white">Mission Control</h1>
          <p className="text-sm text-slate-400">
            WebSocket telemetry augments REST snapshots every few seconds.
          </p>
        </div>
        <div className="flex items-center gap-3 rounded-full border border-slate-800 px-4 py-2 text-sm">
          <RadioTower className="h-4 w-4 text-emerald-400" />
          <span className="text-slate-300">Socket</span>
          <span className="rounded-full bg-slate-800 px-2 py-0.5 text-xs uppercase tracking-wide text-emerald-300">
            {connection}
          </span>
        </div>
      </header>

      <section className="grid gap-6 lg:grid-cols-3">
        <div className="lg:col-span-2 space-y-4">
          <div className="flex items-center gap-2 text-sm text-slate-400">
            <Activity className="h-4 w-4 text-emerald-300" />
            Last 15 minutes (bucketed per minute)
          </div>
          <TelemetryChart snapshot={telemetryQuery.data} />
        </div>
        <div className="space-y-4 rounded-xl border border-slate-800 bg-slate-900/40 p-4">
          <div className="text-sm font-semibold text-white">Active workflows</div>
          {primaryActive ? (
            <div className="space-y-2 text-sm text-slate-300">
              <div className="text-xs uppercase tracking-wide text-slate-500">Workflow</div>
              <div className="font-mono text-emerald-300">{primaryActive[0]}</div>
              <div className="text-xs uppercase tracking-wide text-slate-500">Current node</div>
              <div>{primaryActive[1].node ?? 'routing…'}</div>
              <div className="text-xs uppercase tracking-wide text-slate-500">Intent hint</div>
              <div>{primaryActive[1].intent ?? 'unknown'}</div>
            </div>
          ) : (
            <p className="text-sm text-slate-500">Waiting for orchestrator traffic.</p>
          )}
          <WorkflowGraph activeNode={primaryActive?.[1].node} />
        </div>
      </section>

      <section>
        <div className="mb-4 flex items-center justify-between">
          <h2 className="text-lg font-semibold text-white">Live workflow feed</h2>
          <span className="text-xs text-slate-500">{feed.length} buffered events</span>
        </div>
        <div className="max-h-96 space-y-3 overflow-y-auto rounded-xl border border-slate-800 bg-slate-950/60 p-4">
          {feed.slice(0, 40).map((evt, idx) => (
            <div key={`${evt.type}-${idx}`} className="rounded-lg border border-slate-900 bg-slate-900/60 p-3 text-xs">
              <div className="flex flex-wrap gap-2 text-slate-400">
                <span className="font-semibold text-emerald-300">{evt.type}</span>
                {evt.workflow_id ? (
                  <span className="font-mono text-slate-200">{evt.workflow_id}</span>
                ) : null}
                {evt.node ? <span className="text-amber-200">{evt.node}</span> : null}
              </div>
              <pre className="mt-2 overflow-x-auto text-[11px] text-slate-500">
                {JSON.stringify(evt, null, 2)}
              </pre>
            </div>
          ))}
          {!feed.length ? <div className="text-sm text-slate-500">Listening…</div> : null}
        </div>
      </section>
    </div>
  )
}
