import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useState } from 'react'
import { NoteEditor } from '../components/NoteEditor'
import { createNote, deleteNote, listNotes, searchNotes, updateNote } from '../api/notes'
import type { Note } from '../types/note'
import { useToast } from '../hooks/useToast'

/** Notes CRUD + semantic search backed by FastAPI RAG. */
export function Notes() {
  const qc = useQueryClient()
  const toast = useToast()
  const [selected, setSelected] = useState<Note | null>(null)
  const [query, setQuery] = useState('What decisions were captured?')

  const notesQuery = useQuery({ queryKey: ['notes'], queryFn: listNotes })

  const saveMutation = useMutation({
    mutationFn: async (payload: Pick<Note, 'title' | 'body' | 'user_id'>) => {
      if (selected) {
        return updateNote(selected.id, payload)
      }
      return createNote(payload)
    },
    onSuccess: async () => {
      toast.show('Note saved — embeddings queued.')
      await qc.invalidateQueries({ queryKey: ['notes'] })
      setSelected(null)
    },
    onError: (err) => toast.show(`Save failed: ${String(err)}`),
  })

  const deleteMutation = useMutation({
    mutationFn: deleteNote,
    onSuccess: async () => {
      toast.show('Note deleted (vectors removed).')
      await qc.invalidateQueries({ queryKey: ['notes'] })
      setSelected(null)
    },
  })

  const searchMutation = useMutation({
    mutationFn: () => searchNotes(query),
    onError: (err) => toast.show(`Search failed: ${String(err)}`),
  })

  return (
    <div className="grid gap-8 lg:grid-cols-2">
      <div className="space-y-6">
        <header>
          <p className="text-xs uppercase tracking-[0.4em] text-slate-500">Knowledge base</p>
          <h1 className="text-3xl font-semibold text-white">Notes + RAG</h1>
        </header>

        <div className="rounded-xl border border-slate-800 bg-slate-900/40 p-4">
          <div className="flex flex-wrap gap-2">
            <input
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              className="flex-1 rounded-lg border border-slate-800 bg-slate-950 px-3 py-2 text-sm text-white outline-none focus:border-emerald-400"
            />
            <button
              type="button"
              onClick={() => searchMutation.mutate()}
              disabled={searchMutation.isPending}
              className="rounded-lg bg-emerald-500 px-4 py-2 text-sm font-semibold text-slate-950 disabled:opacity-40"
            >
              Search
            </button>
          </div>
          {searchMutation.data ? (
            <div className="mt-4 space-y-3 text-sm text-slate-300">
              <p>{searchMutation.data.answer}</p>
              <div className="text-xs text-slate-500">
                Citations:{' '}
                {searchMutation.data.citations.map((c) => (
                  <span key={`${c.note_id}-${c.chunk_index}`} className="mr-2 font-mono text-emerald-300">
                    {c.note_id}:{c.chunk_index}
                  </span>
                ))}
              </div>
            </div>
          ) : null}
        </div>

        <div className="space-y-3">
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-semibold text-white">Library</h2>
            <button
              type="button"
              onClick={() => setSelected(null)}
              className="text-xs text-emerald-300 hover:underline"
            >
              New note
            </button>
          </div>
          <div className="space-y-2">
            {notesQuery.data?.map((note) => (
              <button
                key={note.id}
                type="button"
                onClick={() => setSelected(note)}
                className={`w-full rounded-lg border px-4 py-3 text-left text-sm transition ${
                  selected?.id === note.id
                    ? 'border-emerald-400 bg-emerald-950/40 text-white'
                    : 'border-slate-800 bg-slate-900/40 text-slate-300 hover:border-slate-700'
                }`}
              >
                <div className="font-semibold">{note.title || 'Untitled'}</div>
                <div className="text-xs text-slate-500">{note.id}</div>
              </button>
            ))}
          </div>
          {selected ? (
            <button
              type="button"
              onClick={() => deleteMutation.mutate(selected.id)}
              className="text-sm text-red-400 hover:underline"
            >
              Delete selected note
            </button>
          ) : null}
        </div>
      </div>

      <NoteEditor
        note={selected}
        disabled={saveMutation.isPending}
        onSave={async (payload) => {
          await saveMutation.mutateAsync(payload)
        }}
      />
    </div>
  )
}
