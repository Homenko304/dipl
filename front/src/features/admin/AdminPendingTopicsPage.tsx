import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { CheckCircle, XCircle, Clock, ExternalLink } from 'lucide-react'
import { getPendingTopics, approveTopic, rejectTopic } from '../topics/topicsApi'
import { Button } from '../../shared/components/ui/Button'
import { PageSpinner } from '../../shared/components/ui/Spinner'

export const AdminPendingTopicsPage = () => {
  const queryClient = useQueryClient()
  const [rejectingId, setRejectingId] = useState<number | null>(null)
  const [rejectReason, setRejectReason] = useState('')

  const { data: topics = [], isLoading } = useQuery({
    queryKey: ['topics', 'pending'],
    queryFn: getPendingTopics,
  })

  const approveM = useMutation({
    mutationFn: (id: number) => approveTopic(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['topics', 'pending'] })
      queryClient.invalidateQueries({ queryKey: ['topics'] })
    },
  })

  const rejectM = useMutation({
    mutationFn: ({ id, reason }: { id: number; reason: string }) => rejectTopic(id, reason || undefined),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['topics', 'pending'] })
      queryClient.invalidateQueries({ queryKey: ['topics'] })
      setRejectingId(null)
      setRejectReason('')
    },
  })

  return (
    <div className="max-w-[900px] mx-auto px-4 md:px-6 py-8">
      <div className="flex items-center gap-3 mb-6">
        <Clock size={24} className="text-mundyr" />
        <h1 className="text-2xl font-bold text-text-primary">Теми на затвердження</h1>
      </div>

      {isLoading ? (
        <PageSpinner />
      ) : topics.length === 0 ? (
        <div className="text-center py-16 text-text-muted">
          <Clock size={40} className="mx-auto mb-3 opacity-30" />
          <p>Немає тем, що очікують затвердження</p>
        </div>
      ) : (
        <div className="space-y-4">
          {topics.map((topic) => (
            <div key={topic.id} className="bg-white border border-border rounded p-5">
              <div className="flex items-start justify-between gap-4 mb-3">
                <div className="flex-1 min-w-0">
                  <h2 className="text-lg font-semibold text-text-primary">{topic.title}</h2>
                  {topic.category && (
                    <span className="text-xs text-text-muted uppercase tracking-wide">{topic.category}</span>
                  )}
                  {topic.description && (
                    <p className="text-sm text-text-secondary mt-1 line-clamp-2">{topic.description}</p>
                  )}
                  <p className="text-xs text-text-muted mt-2">
                    Додано: {new Date(topic.created_at).toLocaleDateString('uk-UA')}
                  </p>
                </div>
                <Link
                  to={`/topics/${topic.id}`}
                  className="text-mundyr hover:underline flex items-center gap-1 text-sm shrink-0"
                >
                  <ExternalLink size={14} />
                  Перегляд
                </Link>
              </div>

              {/* Reject reason form */}
              {rejectingId === topic.id && (
                <div className="mb-3 p-3 bg-marun/5 border border-marun/20 rounded">
                  <label className="block text-sm font-medium text-text-primary mb-1">
                    Причина відхилення (необов'язково)
                  </label>
                  <textarea
                    value={rejectReason}
                    onChange={(e) => setRejectReason(e.target.value)}
                    placeholder="Вкажіть причину відхилення..."
                    rows={3}
                    className="w-full px-3 py-2 bg-white border border-border rounded text-sm text-text-primary placeholder:text-text-muted focus:outline-none focus:border-mundyr resize-none"
                  />
                  <div className="flex gap-2 mt-2">
                    <Button
                      variant="danger"
                      size="sm"
                      onClick={() => rejectM.mutate({ id: topic.id, reason: rejectReason })}
                      disabled={rejectM.isPending}
                    >
                      Підтвердити відхилення
                    </Button>
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={() => { setRejectingId(null); setRejectReason('') }}
                    >
                      Скасувати
                    </Button>
                  </div>
                </div>
              )}

              <div className="flex gap-2">
                <Button
                  variant="accent"
                  size="sm"
                  onClick={() => approveM.mutate(topic.id)}
                  disabled={approveM.isPending}
                >
                  <CheckCircle size={14} />
                  Затвердити
                </Button>
                {rejectingId !== topic.id && (
                  <Button
                    variant="danger"
                    size="sm"
                    onClick={() => setRejectingId(topic.id)}
                  >
                    <XCircle size={14} />
                    Відхилити
                  </Button>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
