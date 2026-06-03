import api from '../../shared/lib/axios'
import { User } from '../../shared/types'

export const login = async (email: string, password: string): Promise<{ access_token: string }> => {
  const { data } = await api.post('/auth/login', { email, password })
  return data
}

export const getMe = async (): Promise<User> => {
  const { data } = await api.get('/auth/me')
  return data
}
