import { useQuery, useQueryClient } from '@tanstack/react-query'
import { useNavigate } from 'react-router-dom'
import { getMe, login as apiLogin } from '../../features/auth/authApi'
import { User } from '../types'

export function useAuth() {
  const queryClient = useQueryClient()
  const navigate = useNavigate()
  const token = localStorage.getItem('token')

  const { data: user, isLoading } = useQuery<User>({
    queryKey: ['me'],
    queryFn: getMe,
    enabled: !!token,
    retry: false,
  })

  const login = async (email: string, password: string) => {
    const { access_token } = await apiLogin(email, password)
    localStorage.setItem('token', access_token)
    await queryClient.invalidateQueries({ queryKey: ['me'] })
    navigate('/')
  }

  const logout = () => {
    localStorage.removeItem('token')
    queryClient.clear()
    navigate('/login')
  }

  return {
    user,
    isAdmin: user?.role === 'admin',
    isTeacher: user?.role === 'teacher',
    isTeacherOrAdmin: user?.role === 'teacher' || user?.role === 'admin',
    isLoading,
    isAuthenticated: !!token,
    login,
    logout,
  }
}
