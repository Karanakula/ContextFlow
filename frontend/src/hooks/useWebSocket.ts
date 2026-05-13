import { useEffect, useRef } from 'react'
import { useTelemetryStore } from '../store/telemetry'
import type { WorkflowEvent } from '../types/workflow'

const WS_URL = import.meta.env.VITE_WS_URL

/** Auto-reconnecting WebSocket with exponential backoff (max 30s). */
export function useWebSocket(enabled: boolean) {
  const pushEvent = useTelemetryStore((s) => s.pushEvent)
  const setConnection = useTelemetryStore((s) => s.setConnection)
  const backoffRef = useRef(1000)
  const socketRef = useRef<WebSocket | null>(null)

  useEffect(() => {
    if (!enabled || !WS_URL) return

    let disposed = false

    const connect = () => {
      if (disposed) return
      setConnection('connecting')
      const ws = new WebSocket(WS_URL)
      socketRef.current = ws

      ws.onopen = () => {
        backoffRef.current = 1000
        setConnection('open')
      }

      ws.onmessage = (evt) => {
        try {
          const data = JSON.parse(evt.data as string) as WorkflowEvent
          pushEvent(data)
        } catch {
          /* ignore malformed payloads */
        }
      }

      ws.onclose = () => {
        setConnection('closed')
        if (disposed) return
        const delay = Math.min(backoffRef.current, 30000)
        backoffRef.current = Math.min(backoffRef.current * 2, 30000)
        window.setTimeout(connect, delay)
      }

      ws.onerror = () => {
        ws.close()
      }
    }

    connect()

    return () => {
      disposed = true
      socketRef.current?.close()
    }
  }, [enabled, pushEvent, setConnection])

  const status = useTelemetryStore((s) => s.connection)
  return { status }
}
