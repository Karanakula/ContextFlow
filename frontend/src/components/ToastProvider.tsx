import { useCallback, useMemo, useState, type ReactNode } from 'react'
import { ToastContext } from '../context/toastContext'

type ToastMessage = { id: number; message: string }

/** Lightweight toast stack without external UI deps. */
export function ToastProvider({ children }: { children: ReactNode }) {
  const [items, setItems] = useState<ToastMessage[]>([])

  const show = useCallback((message: string) => {
    const id = Date.now()
    setItems((prev) => [...prev, { id, message }])
    window.setTimeout(() => {
      setItems((prev) => prev.filter((t) => t.id !== id))
    }, 4500)
  }, [])

  const value = useMemo(() => ({ show }), [show])

  return (
    <ToastContext.Provider value={value}>
      {children}
      <div className="pointer-events-none fixed bottom-4 right-4 z-50 flex flex-col gap-2">
        {items.map((t) => (
          <div
            key={t.id}
            className="pointer-events-auto rounded-lg border border-emerald-500/40 bg-emerald-950/90 px-4 py-2 text-sm shadow-lg shadow-emerald-900/40"
          >
            {t.message}
          </div>
        ))}
      </div>
    </ToastContext.Provider>
  )
}
