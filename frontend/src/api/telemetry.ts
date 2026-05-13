import { apiFetch } from './client'
import type { TelemetrySnapshot } from '../types/telemetry'

export async function fetchTelemetry() {
  return apiFetch<TelemetrySnapshot>('/api/telemetry')
}
