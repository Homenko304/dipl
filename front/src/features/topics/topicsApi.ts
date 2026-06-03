import api from '../../shared/lib/axios'
import { Topic, TopicDetail } from '../../shared/types'

interface TopicsParams { category?: string; skip?: number; limit?: number }

export const getTopics = async (params?: TopicsParams): Promise<Topic[]> => {
  const { data } = await api.get('/topics', { params })
  return data
}

export const getPendingTopics = async (): Promise<Topic[]> => {
  const { data } = await api.get('/topics/pending')
  return data
}

export const getTopic = async (id: number): Promise<TopicDetail> => {
  const { data } = await api.get(`/topics/${id}`)
  return data
}

export const createTopic = async (body: { title: string; description?: string; category?: string }) => {
  const { data } = await api.post('/topics', body)
  return data
}

export const updateTopic = async (id: number, body: { title?: string; description?: string; category?: string }) => {
  const { data } = await api.put(`/topics/${id}`, body)
  return data
}

export const deleteTopic = async (id: number) => {
  await api.delete(`/topics/${id}`)
}

export const approveTopic = async (id: number): Promise<Topic> => {
  const { data } = await api.post(`/topics/${id}/approve`)
  return data
}

export const rejectTopic = async (id: number, reason?: string): Promise<Topic> => {
  const { data } = await api.post(`/topics/${id}/reject`, { reason })
  return data
}

export const getCategories = async (): Promise<string[]> => {
  const { data } = await api.get('/topics/categories')
  return data
}
