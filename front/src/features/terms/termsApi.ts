import api from '../../shared/lib/axios'
import { Term } from '../../shared/types'

export const searchTerms = async (q?: string, skip = 0): Promise<Term[]> => {
  const { data } = await api.get('/terms', { params: { q, skip, limit: 50 } })
  return data
}

export const createTerm = async (body: { title: string; definition: string; topic_id?: number }): Promise<Term> => {
  const { data } = await api.post('/terms', body)
  return data
}

export const updateTerm = async (id: number, body: { title?: string; definition?: string; topic_id?: number }): Promise<Term> => {
  const { data } = await api.put(`/terms/${id}`, body)
  return data
}

export const deleteTerm = async (id: number): Promise<void> => {
  await api.delete(`/terms/${id}`)
}
