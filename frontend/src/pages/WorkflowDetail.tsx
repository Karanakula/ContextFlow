import { useMemo } from 'react'
import { Link, useParams } from 'react-router-dom'
import { WorkflowGraph } from '../components/WorkflowGraph'
import { useWorkflowDetail } from '../hooks/useWorkflows'
import { useTelemetryStore } from '../store/telemetry'

/** Drill-down trace explorer with LangGraph visualization. */
export function WorkflowDetail() {
  const { id } = useParams<{ id: string }>()
  const workflowQuery = useWorkflowDetail(id)
  const record = workflowQuery.data
  const liveNode = useTelemetryStore((s) => (id ? s.active[id]?.node : undefined))

  const traceHighlight = useMemo(() => {
    const trace = record?.trace ?? []
    for (let i = trace.length - 1; i >= 0; i -= 1) {
      const entry = trace[i]
      if (entry?.node) {
        return entry.node
      }
    }
    return undefined
  }, [record?.trace])

  const activeNode = liveNode ?? traceHighlight

  if (!id) {
    return <div className="text-sm text-red-300">Missing workflow id.</div>
  }

  const statusLabel = record?.status ?? (workflowQuery.isLoading ? 'loading' : 'pending')

  return (
    <div className="space-y-8">
      <Link to="/workflows" className="text-sm text-emerald-300 hover:underline">
        ← Back to workflows
      </Link>
      <header>
        <p className="text-xs uppercase tracking-[0.4em] text-slate-500">Execution trace</p>
        <h1 className="font-mono text-3xl text-white">{id}</h1>
        <p className="text-sm text-slate-400">
          Status: <span className="text-emerald-300">{statusLabel}</span>
        </p>
      </header>

      <WorkflowGraph activeNode={activeNode} />

      <section className="rounded-xl border border-slate-800 bg-slate-900/50 p-6">
        <h2 className="text-lg font-semibold text-white">Trace</h2>
        <div className="mt-4 space-y-3">
          {record?.trace?.length ? (
            record.trace.map((step, idx) => (
              <div
                key={`${step.node}-${idx}`}
                className="rounded-lg border border-slate-900 bg-slate-950/70 p-3 text-sm"
              >
                <div className="flex flex-wrap gap-3 text-slate-400">
                  <span className="text-emerald-300">{step.node}</span>
                  {typeof step.duration_ms === 'number' ? (
                    <span>{step.duration_ms.toFixed(1)} ms</span>
                  ) : null}
                  {step.tokens ? <span>{step.tokens} tok</span> : null}
                </div>
                {step.error ? <p className="mt-2 text-red-300">{step.error}</p> : null}
              </div>
            ))
          ) : (
            <p className="text-sm text-slate-500">Trace will populate as LangGraph advances.</p>
          )}
        </div>
      </section>

      <section className="rounded-xl border border-slate-800 bg-slate-900/50 p-6">
        <h2 className="text-lg font-semibold text-white">Result payload</h2>
        <pre className="mt-4 overflow-x-auto rounded-lg bg-slate-950 p-4 text-xs text-slate-300">
          {JSON.stringify(record?.result ?? {}, null, 2)}
        </pre>
      </section>
    </div>
  )
}
