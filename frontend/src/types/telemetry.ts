export type TelemetrySnapshot = {
  labels: string[]
  requests_per_minute: number[]
  avg_latency_ms: number[]
  p95_latency_ms: number[]
  error_rate: number[]
}
