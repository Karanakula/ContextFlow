import { useContext } from 'react'
import { ToastContext } from '../context/toastContext'

/** Access toast helpers from descendants of ToastProvider. */
export function useToast() {
  const ctx = useContext(ToastContext)
  if (!ctx) {
    throw new Error('ToastProvider missing')
  }
  return ctx
}
