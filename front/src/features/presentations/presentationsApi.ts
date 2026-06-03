import api from '../../shared/lib/axios'
import { Presentation } from '../../shared/types'

export const getPresentations = async (topicId: number): Promise<Presentation[]> => {
  const { data } = await api.get(`/topics/${topicId}/presentations`)
  return data
}

export const uploadPresentation = async (topicId: number, title: string, file: File): Promise<Presentation> => {
  const form = new FormData()
  form.append('title', title)
  form.append('file', file)
  const { data } = await api.post(`/topics/${topicId}/presentations`, form, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
  return data
}

export const deletePresentation = async (id: number): Promise<void> => {
  await api.delete(`/presentations/${id}`)
}
