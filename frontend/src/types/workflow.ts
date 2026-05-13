export type WorkflowStatus = 'pending' | 'running' | 'completed' | 'failed'

export type WorkflowTraceEntry = {
  node: string
  duration_ms?: number
  timestamp?: number
  tokens?: number | null
  error?: string
}

export type WorkflowRecord = {
  id: string
  status: WorkflowStatus
  intent: string | null
  input_text: string
  trace: WorkflowTraceEntry[]
  result: Record<string, unknown> | null
  error: string | null
  created_at: string
  updated_at: string
}

export type WorkflowEvent = {
  type: string
  workflow_id?: string
  intent?: string | null
  node?: string
  timestamp?: number
  duration_ms?: number
  tokens?: number | null
  error?: string
  result?: Record<string, unknown>
  total_duration_ms?: number
}
