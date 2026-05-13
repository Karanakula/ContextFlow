import { useState, type FormEvent } from 'react'
import { Link } from 'react-router-dom'
import { WorkflowCard } from '../components/WorkflowCard'
import { useCreateWorkflow, useWorkflowList } from '../hooks/useWorkflows'
import { useToast } from '../hooks/useToast'

/** Workflow launcher + history browser. */
export function Workflows() {
  const { data, isLoading } = useWorkflowList()
  const mutation = useCreateWorkflow()
  const toast = useToast()
  const [input, setInput] = useState('Summarize my notes about the CortexFlow beta.')

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault()
    try {
      await mutation.mutateAsync({ input, context: {} })
      toast.show('Workflow queued — watch telemetry on the dashboard.')
    } catch (err) {
      toast.show(`Failed: ${String(err)}`)
    }
  }

  return (
    <div className="space-y-8">
      <header>
        <p className="text-xs uppercase tracking-[0.4em] text-slate-500">Automation</p>
        <h1 className="text-3xl font-semibold text-white">Workflows</h1>
      </header>

      <form onSubmit={handleSubmit} className="space-y-4 rounded-xl border border-slate-800 bg-slate-900/50 p-6">
        <label className="block text-sm text-slate-300">
          Natural language instruction
          <textarea
            value={input}
            onChange={(e) => setInput(e.target.value)}
            rows={4}
            className="mt-2 w-full rounded-lg border border-slate-800 bg-slate-950 px-3 py-2 text-white outline-none focus:border-emerald-400"
          />
        </label>
        <button
          type="submit"
          disabled={mutation.isPending}
          className="rounded-lg bg-emerald-500 px-5 py-2 text-sm font-semibold text-slate-950 transition hover:bg-emerald-400 disabled:opacity-40"
        >
          Run orchestrator
        </button>
      </form>

      <section className="space-y-4">
        <div className="flex items-center justify-between">
          <h2 className="text-lg font-semibold text-white">Recent executions</h2>
          {isLoading ? <span className="text-xs text-slate-500">Loading…</span> : null}
        </div>
        <div className="grid gap-4 md:grid-cols-2">
          {data?.map((wf) => (
            <Link key={wf.id} to={`/workflows/${wf.id}`} className="block">
              <WorkflowCard workflow={wf} />
            </Link>
          ))}
        </div>
      </section>
    </div>
  )
}
