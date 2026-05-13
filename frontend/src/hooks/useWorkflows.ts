import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { createWorkflow, getWorkflow, listWorkflows } from '../api/workflows'

export function useWorkflowList() {
  return useQuery({
    queryKey: ['workflows'],
    queryFn: listWorkflows,
    refetchInterval: 5000,
  })
}

export function useWorkflowDetail(id: string | undefined) {
  return useQuery({
    queryKey: ['workflow', id],
    queryFn: () => getWorkflow(id ?? ''),
    enabled: Boolean(id),
    refetchInterval: 2000,
  })
}

export function useCreateWorkflow() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (payload: { input: string; context: Record<string, unknown> }) =>
      createWorkflow(payload.input, payload.context),
    onSuccess: async () => {
      await qc.invalidateQueries({ queryKey: ['workflows'] })
    },
  })
}
