import { apiFetch } from './client'
import type { WorkflowRecord } from '../types/workflow'

export async function createWorkflow(input: string, context: Record<string, unknown>) {
  return apiFetch<{ workflow_id: string; status: string }>('/api/workflows', {
    method: 'POST',
    body: JSON.stringify({ input, context }),
  })
}

export async function listWorkflows() {
  return apiFetch<WorkflowRecord[]>('/api/workflows')
}

export async function getWorkflow(id: string) {
  return apiFetch<WorkflowRecord>(`/api/workflows/${id}`)
}
