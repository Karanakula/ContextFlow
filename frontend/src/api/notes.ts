import { apiFetch } from './client'
import type { Note, SearchResponse } from '../types/note'

export async function listNotes() {
  return apiFetch<Note[]>('/api/notes')
}

export async function createNote(payload: Pick<Note, 'title' | 'body' | 'user_id'>) {
  return apiFetch<Note>('/api/notes', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}

export async function updateNote(id: string, payload: Pick<Note, 'title' | 'body' | 'user_id'>) {
  return apiFetch<Note>(`/api/notes/${id}`, {
    method: 'PUT',
    body: JSON.stringify(payload),
  })
}

export async function deleteNote(id: string) {
  await apiFetch<void>(`/api/notes/${id}`, { method: 'DELETE' })
}

export async function searchNotes(query: string, userId = 'default') {
  return apiFetch<SearchResponse>('/api/notes/search', {
    method: 'POST',
    body: JSON.stringify({ query, user_id: userId }),
  })
}
