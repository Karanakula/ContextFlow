const NODES = [
  { id: 'classify_intent', label: 'Classify', x: 60, y: 40 },
  { id: 'email_triage', label: 'Email', x: 60, y: 140 },
  { id: 'scheduler', label: 'Scheduler', x: 220, y: 140 },
  { id: 'note_summarizer', label: 'Notes', x: 380, y: 140 },
  { id: 'format_response', label: 'Format', x: 220, y: 260 },
]

type Props = {
  activeNode?: string
}

/** ASCII-inspired SVG graph mirroring LangGraph topology. */
export function WorkflowGraph({ activeNode }: Props) {
  const edges = [
    ['classify_intent', 'email_triage'],
    ['classify_intent', 'scheduler'],
    ['classify_intent', 'note_summarizer'],
    ['classify_intent', 'format_response'],
    ['email_triage', 'format_response'],
    ['scheduler', 'format_response'],
    ['note_summarizer', 'format_response'],
  ] as const

  const coords = Object.fromEntries(NODES.map((n) => [n.id, n]))

  return (
    <svg viewBox="0 0 520 320" className="w-full rounded-xl border border-slate-800 bg-slate-950/80">
      <defs>
        <marker id="arrow" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto">
          <path d="M0,0 L6,3 L0,6 Z" fill="#475569" />
        </marker>
      </defs>
      {edges.map(([from, to]) => {
        const a = coords[from]
        const b = coords[to]
        if (!a || !b) return null
        return (
          <line
            key={`${from}-${to}`}
            x1={a.x + 70}
            y1={a.y + 24}
            x2={b.x + 10}
            y2={b.y + 24}
            stroke="#334155"
            strokeWidth={2}
            markerEnd="url(#arrow)"
          />
        )
      })}
      {NODES.map((node) => {
        const active = node.id === activeNode
        return (
          <g key={node.id} transform={`translate(${node.x},${node.y})`}>
            <rect
              width={140}
              height={48}
              rx={12}
              fill={active ? '#064e3b' : '#0f172a'}
              stroke={active ? '#34d399' : '#1e293b'}
              strokeWidth={active ? 2 : 1}
            />
            <text x={12} y={30} fill="#e2e8f0" fontSize={14} fontFamily="Inter, system-ui">
              {node.label}
            </text>
          </g>
        )
      })}
    </svg>
  )
}
