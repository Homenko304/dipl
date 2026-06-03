import { Link, NavLink } from 'react-router-dom'
import { LogOut, Search, BookOpen, Clock, Users } from 'lucide-react'
import { useQuery } from '@tanstack/react-query'
import { Tryzub } from '../shared/components/Tryzub'
import { Badge } from '../shared/components/ui/Badge'
import { useAuth } from '../shared/hooks/useAuth'
import { getPendingTopics } from '../features/topics/topicsApi'

export const Navbar = () => {
  const { user, isAdmin, isTeacher, isTeacherOrAdmin, isAuthenticated, logout } = useAuth()

  const { data: pending = [] } = useQuery({
    queryKey: ['topics', 'pending'],
    queryFn: getPendingTopics,
    enabled: isAdmin,
    refetchInterval: 60_000,
  })

  const navLink = ({ isActive }: { isActive: boolean }) =>
    `px-3 py-1.5 text-sm font-medium transition-colors rounded ${
      isActive ? 'text-gold border-b-2 border-gold' : 'text-white/80 hover:text-white'
    }`

  return (
    <header className="bg-mundyr h-16 flex items-center px-4 md:px-6 gap-4 shadow-md">
      <Link to="/" className="flex items-center gap-2 shrink-0">
        <Tryzub className="w-7 h-7 text-gold" />
        <span className="text-white font-semibold text-base hidden sm:block">
          Тактичний довідник
        </span>
      </Link>

      <nav className="flex items-center gap-1 ml-4 overflow-x-auto">
        <NavLink to="/" end className={navLink}>
          Теми
        </NavLink>
        <NavLink to="/terms" className={navLink}>
          <Search size={14} className="inline mr-1 -mt-0.5" />
          Терміни
        </NavLink>

        {isAdmin && (
          <>
            <NavLink to="/admin/terms" className={navLink}>
              <BookOpen size={14} className="inline mr-1 -mt-0.5" />
              <span className="hidden md:inline">Термінологія</span>
              <span className="md:hidden">Термін.</span>
            </NavLink>
            <NavLink to="/admin/pending" className={navLink}>
              <Clock size={14} className="inline mr-1 -mt-0.5" />
              <span className="hidden md:inline">На затвердження</span>
              <span className="md:hidden">Черга</span>
              {pending.length > 0 && (
                <span className="ml-1 bg-gold text-text-primary text-[10px] font-bold rounded-full px-1.5 py-0.5">
                  {pending.length}
                </span>
              )}
            </NavLink>
            <NavLink to="/admin/users" className={navLink}>
              <Users size={14} className="inline mr-1 -mt-0.5" />
              <span className="hidden md:inline">Користувачі</span>
            </NavLink>
          </>
        )}
      </nav>

      <div className="ml-auto flex items-center gap-3 shrink-0">
        {isAdmin && <Badge variant="admin">ADMIN</Badge>}
        {isTeacher && <Badge variant="teacher">TEACHER</Badge>}
        {isAuthenticated && (
          <span className="text-white/60 text-xs hidden md:block">{user?.email}</span>
        )}
        {isAuthenticated ? (
          <button
            onClick={logout}
            className="flex items-center gap-1 text-white/80 hover:text-white text-sm transition-colors"
            title="Вийти"
          >
            <LogOut size={16} />
            <span className="hidden sm:block">Вийти</span>
          </button>
        ) : (
          <Link to="/login" className="text-white/80 hover:text-white text-sm">
            Увійти
          </Link>
        )}
      </div>
    </header>
  )
}
