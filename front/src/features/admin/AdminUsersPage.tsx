import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Users } from 'lucide-react'
import api from '../../shared/lib/axios'
import { User } from '../../shared/types'
import { Badge } from '../../shared/components/ui/Badge'
import { PageSpinner } from '../../shared/components/ui/Spinner'
import { useAuth } from '../../shared/hooks/useAuth'

const getUsers = async (): Promise<User[]> => {
  const { data } = await api.get('/users')
  return data
}

const updateRole = async (userId: number, role: string): Promise<User> => {
  const { data } = await api.put(`/users/${userId}/role`, { role })
  return data
}

const ROLE_LABELS: Record<string, string> = {
  student: 'Курсант',
  teacher: 'Викладач',
  admin: 'Адмін',
}

const NEXT_ROLES: Record<string, { label: string; role: string }[]> = {
  student: [{ label: 'Призначити викладачем', role: 'teacher' }, { label: 'Призначити адміном', role: 'admin' }],
  teacher: [{ label: 'Знизити до курсанта', role: 'student' }, { label: 'Призначити адміном', role: 'admin' }],
  admin:   [{ label: 'Знизити до викладача', role: 'teacher' }, { label: 'Знизити до курсанта', role: 'student' }],
}

export const AdminUsersPage = () => {
  const queryClient = useQueryClient()
  const { user: currentUser } = useAuth()

  const { data: users = [], isLoading } = useQuery({
    queryKey: ['users'],
    queryFn: getUsers,
  })

  const roleM = useMutation({
    mutationFn: ({ userId, role }: { userId: number; role: string }) => updateRole(userId, role),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['users'] }),
  })

  const badgeVariant = (role: string) => {
    if (role === 'admin') return 'admin' as const
    if (role === 'teacher') return 'teacher' as const
    return 'count' as const
  }

  return (
    <div className="max-w-[900px] mx-auto px-4 md:px-6 py-8">
      <div className="flex items-center gap-3 mb-6">
        <Users size={24} className="text-mundyr" />
        <h1 className="text-2xl font-bold text-text-primary">Користувачі</h1>
      </div>

      {isLoading ? (
        <PageSpinner />
      ) : (
        <div className="bg-white border border-border rounded overflow-hidden">
          <table className="w-full text-sm">
            <thead className="bg-bg-muted border-b border-border">
              <tr>
                <th className="text-left px-4 py-3 font-semibold text-text-secondary">Email</th>
                <th className="text-left px-4 py-3 font-semibold text-text-secondary">Роль</th>
                <th className="text-left px-4 py-3 font-semibold text-text-secondary hidden md:table-cell">Зареєстрований</th>
                <th className="px-4 py-3"></th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border">
              {users.map((u) => (
                <tr key={u.id} className="hover:bg-bg transition-colors">
                  <td className="px-4 py-3 text-text-primary font-medium">{u.email}</td>
                  <td className="px-4 py-3">
                    <Badge variant={badgeVariant(u.role)}>{ROLE_LABELS[u.role] ?? u.role}</Badge>
                  </td>
                  <td className="px-4 py-3 text-text-muted hidden md:table-cell">
                    {new Date((u as any).created_at).toLocaleDateString('uk-UA')}
                  </td>
                  <td className="px-4 py-3">
                    {u.id !== currentUser?.id && (
                      <div className="flex gap-1 justify-end flex-wrap">
                        {NEXT_ROLES[u.role]?.map(({ label, role }) => (
                          <button
                            key={role}
                            onClick={() => roleM.mutate({ userId: u.id, role })}
                            disabled={roleM.isPending}
                            className="text-xs px-2 py-1 rounded border border-border text-text-secondary hover:border-mundyr hover:text-mundyr transition-colors disabled:opacity-50"
                          >
                            {label}
                          </button>
                        ))}
                      </div>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}
