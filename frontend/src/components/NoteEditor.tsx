import type { FormEvent } from 'react'
import type { Note } from '../types/note'

type Props = {
  note: Note | null
  disabled?: boolean
  onSave: (payload: Pick<Note, 'title' | 'body' | 'user_id'>) => Promise<void>
}

/** Simple markdown-friendly editor for notes CRUD. */
export function NoteEditor({ note, disabled, onSave }: Props) {
  const handleSubmit = async (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault()
    const form = new FormData(e.currentTarget)
    await onSave({
      title: String(form.get('title') ?? ''),
      body: String(form.get('body') ?? ''),
      user_id: String(form.get('user_id') ?? 'default'),
    })
    e.currentTarget.reset()
  }

  return (
    <form
      onSubmit={handleSubmit}
      className="space-y-4 rounded-xl border border-slate-800 bg-slate-900/50 p-6"
    >
      <div className="flex items-center justify-between">
        <div>
          <div className="text-xs uppercase tracking-[0.3em] text-slate-500">Editor</div>
          <h3 className="text-lg font-semibold text-white">
            {note ? `Edit ${note.id.slice(0, 8)}` : 'Create note'}
          </h3>
        </div>
        <button
          type="submit"
          disabled={disabled}
          className="rounded-lg bg-emerald-500 px-4 py-2 text-sm font-semibold text-slate-950 transition hover:bg-emerald-400 disabled:opacity-40"
        >
          Save
        </button>
      </div>
      <input type="hidden" name="user_id" defaultValue={note?.user_id ?? 'default'} />
      <label className="block text-sm text-slate-300">
        Title
        <input
          name="title"
          defaultValue={note?.title}
          className="mt-2 w-full rounded-lg border border-slate-800 bg-slate-950 px-3 py-2 text-white outline-none focus:border-emerald-400"
        />
      </label>
      <label className="block text-sm text-slate-300">
        Body
        <textarea
          name="body"
          rows={8}
          defaultValue={note?.body}
          className="mt-2 w-full rounded-lg border border-slate-800 bg-slate-950 px-3 py-2 font-mono text-sm text-white outline-none focus:border-emerald-400"
        />
      </label>
    </form>
  )
}
