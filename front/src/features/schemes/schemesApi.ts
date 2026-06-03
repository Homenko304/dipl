import api from '../../shared/lib/axios'
import { Scheme } from '../../shared/types'

export const getScheme = async (id: number): Promise<Scheme> => {
  const { data } = await api.get(`/schemes/${id}`)
  return data
}

export const createScheme = async (
  topicId: number,
  body: { title: string; description?: string; nodes_data: object }
): Promise<Scheme> => {
  const { data } = await api.post(`/topics/${topicId}/schemes`, body)
  return data
}

export const updateScheme = async (
  id: number,
  body: { title?: string; description?: string; nodes_data?: object }
): Promise<Scheme> => {
  const { data } = await api.put(`/schemes/${id}`, body)
  return data
}

export const deleteScheme = async (id: number) => {
  await api.delete(`/schemes/${id}`)
}
