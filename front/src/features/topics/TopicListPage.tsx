import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Plus, Search } from 'lucide-react'
import { Link } from 'react-router-dom'
import { getTopics, getCategories } from './topicsApi'
import { TopicCard } from './TopicCard'
import { Button } from '../../shared/components/ui/Button'
import { Badge } from '../../shared/components/ui/Badge'
import { PageSpinner } from '../../shared/components/ui/Spinner'
import { Tryzub } from '../../shared/components/Tryzub'
import { useAuth } from '../../shared/hooks/useAuth'
import { Topic } from '../../shared/types'

const STATUS_LABELS: Record<string, string> = {
  pending: 'На затвердженні',
  rejected: 'Відхилено',
}

export const TopicListPage = () => {
  const { isAdmin, isTeacher, isTeacherOrAdmin } = useAuth()
  const [category, setCategory] = useState<string | null>(null)

  const { data: categories = [] } = useQuery<string[]>({
    queryKey: ['topics', 'categories'],
    queryFn: getCategories,
  })

  const { data: topics = [], isLoading } = useQuery<Topic[]>({
    queryKey: ['topics', category],
    queryFn: () => getTopics({ category: category ?? undefined }),
  })

  const approvedTopics = topics.filter((t) => t.status === 'approved')
  const myPendingTopics = isTeacher
    ? topics.filter((t) => t.status !== 'approved')
    : []

  return (
    <>
      {/* Hero */}
      <div className="bg-mundyr py-6 px-4 md:px-6 flex items-center gap-4">
        <Tryzub className="w-10 h-10 text-gold shrink-0" />
        <div>
          <h1 className="text-2xl font-bold text-white">Тактичний довідник</h1>
          <p className="text-white/70 text-sm">Електронний довідник з тактичної підготовки</p>
        </div>
      </div>

      <div className="max-w-[1200px] mx-auto px-4 md:px-6 py-6">
        {/* Controls */}
        <div className="flex flex-wrap items-center gap-3 mb-6">
          <div className="flex flex-wrap gap-2 flex-1">
            <button
              onClick={() => setCategory(null)}
              className={`px-3 py-1.5 text-sm rounded border transition-colors ${
                category === null
                  ? 'bg-mundyr text-white border-mundyr'
                  : 'bg-white text-text-secondary border-border hover:border-mundyr'
              }`}
            >
              Усі
            </button>
            {categories.map((cat) => (
              <button
                key={cat}
                onClick={() => setCategory(cat)}
                className={`px-3 py-1.5 text-sm rounded border transition-colors ${
                  category === cat
                    ? 'bg-mundyr text-white border-mundyr'
                    : 'bg-white text-text-secondary border-border hover:border-mundyr'
                }`}
              >
                {cat}
              </button>
            ))}
          </div>

          <div className="flex gap-2">
            <Link to="/terms">
              <Button variant="outline" size="sm">
                <Search size={14} />
                Пошук термінів
              </Button>
            </Link>
            {isAdmin && (
              <Link to="/admin/topics/new">
                <Button variant="accent" size="sm">
                  <Plus size={14} />
                  Нова тема
                </Button>
              </Link>
            )}
            {isTeacher && (
              <Link to="/topics/new">
                <Button variant="accent" size="sm">
                  <Plus size={14} />
                  Запропонувати тему
                </Button>
              </Link>
            )}
          </div>
        </div>

        {/* Teacher's pending topics */}
        {myPendingTopics.length > 0 && (
          <div className="mb-6">
            <h2 className="text-sm font-semibold text-text-secondary uppercase tracking-wide mb-3">
              Мої теми на розгляді
            </h2>
            <div className="space-y-2">
              {myPendingTopics.map((topic) => (
                <Link
                  key={topic.id}
                  to={`/topics/${topic.id}`}
                  className="flex items-center justify-between p-3 bg-white border border-border rounded hover:border-mundyr transition-colors"
                >
                  <span className="text-sm font-medium text-text-primary">{topic.title}</span>
                  <Badge variant={topic.status as 'pending' | 'rejected'}>
                    {STATUS_LABELS[topic.status]}
                  </Badge>
                </Link>
              ))}
            </div>
          </div>
        )}

        {/* Grid */}
        {isLoading ? (
          <PageSpinner />
        ) : approvedTopics.length === 0 ? (
          <p className="text-text-muted text-center py-16">Теми не знайдено</p>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
            {approvedTopics.map((topic) => (
              <TopicCard key={topic.id} topic={topic} />
            ))}
          </div>
        )}
      </div>
    </>
  )
}
