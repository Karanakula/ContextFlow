import { create } from 'zustand'
import type { TelemetrySnapshot } from '../types/telemetry'
import type { WorkflowEvent } from '../types/workflow'

export type ActiveWorkflow = {
  intent?: string | null
  node?: string
  updatedAt: number
}

type TelemetryState = {
  connection: 'connecting' | 'open' | 'closed'
  feed: WorkflowEvent[]
  active: Record<string, ActiveWorkflow>
  chart: TelemetrySnapshot | null
  pendingBuffer: WorkflowEvent[]
  setConnection: (c: TelemetryState['connection']) => void
  pushEvent: (evt: WorkflowEvent) => void
  flushPending: () => void
  setChart: (snap: TelemetrySnapshot) => void
  resetActive: (id: string) => void
}

export const useTelemetryStore = create<TelemetryState>((set, get) => ({
  connection: 'connecting',
  feed: [],
  active: {},
  chart: null,
  pendingBuffer: [],
  setConnection: (connection) => set({ connection }),
  pushEvent: (evt) => {
    const pendingBuffer = [...get().pendingBuffer, evt]
    set({ pendingBuffer })
    queueMicrotask(() => {
      get().flushPending()
    })
  },
  flushPending: () => {
    const batch = get().pendingBuffer
    if (!batch.length) return
    set((state) => {
      const feed = [...batch, ...state.feed].slice(0, 200)
      const active = { ...state.active }
      for (const evt of batch) {
        const id = evt.workflow_id
        if (!id) continue
        if (evt.type === 'workflow.started') {
          active[id] = { intent: evt.intent, updatedAt: Date.now() }
        }
        if (evt.type === 'workflow.node_entered') {
          active[id] = {
            ...active[id],
            node: evt.node,
            updatedAt: Date.now(),
          }
        }
        if (evt.type === 'workflow.completed' || evt.type === 'workflow.error') {
          delete active[id]
        }
      }
      return { feed, active, pendingBuffer: [] }
    })
  },
  setChart: (chart) => set({ chart }),
  resetActive: (id) =>
    set((state) => {
      const active = { ...state.active }
      delete active[id]
      return { active }
    }),
}))
