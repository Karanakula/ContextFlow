import {
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import type { TelemetrySnapshot } from '../types/telemetry'

type Props = {
  snapshot: TelemetrySnapshot | undefined
}

/** Rolling telemetry visualization for dashboard charts. */
export function TelemetryChart({ snapshot }: Props) {
  if (!snapshot || !snapshot.labels.length) {
    return (
      <div className="flex h-72 items-center justify-center rounded-xl border border-dashed border-slate-800 text-sm text-slate-500">
        Collecting telemetry samples…
      </div>
    )
  }

  const rows = snapshot.labels.map((label, idx) => ({
    label,
    rpm: snapshot.requests_per_minute[idx] ?? 0,
    avg: snapshot.avg_latency_ms[idx] ?? 0,
    p95: snapshot.p95_latency_ms[idx] ?? 0,
    errors: (snapshot.error_rate[idx] ?? 0) * 100,
  }))

  return (
    <div className="h-80 w-full rounded-xl border border-slate-800 bg-slate-900/40 p-4">
      <ResponsiveContainer width="100%" height="100%">
        <LineChart data={rows}>
          <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
          <XAxis dataKey="label" stroke="#94a3b8" fontSize={12} />
          <YAxis yAxisId="left" stroke="#94a3b8" fontSize={12} />
          <YAxis yAxisId="right" orientation="right" stroke="#94a3b8" fontSize={12} />
          <Tooltip
            contentStyle={{ backgroundColor: '#020617', borderColor: '#1e293b' }}
            labelStyle={{ color: '#e2e8f0' }}
          />
          <Legend />
          <Line yAxisId="left" type="monotone" dataKey="rpm" stroke="#34d399" name="req/min" dot={false} />
          <Line yAxisId="left" type="monotone" dataKey="avg" stroke="#38bdf8" name="avg ms" dot={false} />
          <Line yAxisId="left" type="monotone" dataKey="p95" stroke="#fbbf24" name="p95 ms" dot={false} />
          <Line
            yAxisId="right"
            type="monotone"
            dataKey="errors"
            stroke="#f87171"
            name="errors %"
            dot={false}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  )
}
