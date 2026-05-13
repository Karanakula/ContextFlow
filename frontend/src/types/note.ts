export type Note = {
  id: string
  title: string
  body: string
  user_id: string
  created_at: string
  updated_at: string
}

export type SearchResponse = {
  answer: string
  citations: { note_id: string; chunk_index: number; score: number }[]
}
