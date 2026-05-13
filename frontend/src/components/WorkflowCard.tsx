import type { WorkflowRecord } from '../types/workflow'

type Props = {
  workflow: WorkflowRecord
  onOpen?: (id: string) => void
}

/** Compact workflow summary tile. */
export function WorkflowCard({ workflow, onOpen }: Props) {
  return (
    <button
      type="button"
      onClick={() => onOpen?.(workflow.id)}
      className="w-full rounded-xl border border-slate-800 bg-slate-900/60 p-4 text-left transition hover:border-emerald-500/40"
    >
      <div className="flex items-center justify-between">
        <div className="text-sm font-semibold text-white">{workflow.id.slice(0, 8)}…</div>
        <span className="rounded-full bg-slate-800 px-2 py-0.5 text-xs uppercase tracking-wide text-emerald-300">
          {workflow.status}
        </span>
      </div>
      <p className="mt-2 line-clamp-2 text-sm text-slate-400">{workflow.input_text}</p>
      <div className="mt-3 text-xs text-slate-500">
        Intent{' '}
        <span className="text-slate-200">{workflow.intent ?? 'pending classification'}</span>
      </div>
    </button>
  )
}
