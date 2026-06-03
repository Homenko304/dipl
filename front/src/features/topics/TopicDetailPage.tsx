import { useState } from 'react'
import { useParams, Link, useNavigate } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Edit, Trash2, Upload, FileText, Map, BookOpen, ChevronRight, Presentation, AlertTriangle, Clock, XCircle } from 'lucide-react'
import { getTopic, deleteTopic } from './topicsApi'
import { SchemeViewer } from '../schemes/SchemeViewer'
import { Button } from '../../shared/components/ui/Button'
import { Badge } from '../../shared/components/ui/Badge'
import { PageSpinner } from '../../shared/components/ui/Spinner'
import { useAuth } from '../../shared/hooks/useAuth'

const apiUrl = process.env.REACT_APP_API_URL ?? ''

const STATUS_CONFIG = {
  pending: {
    icon: Clock,
    label: 'Тема очікує затвердження головним адміністратором',
    className: 'bg-gold/10 border-gold/30 text-[#7a4900]',
  },
  rejected: {
    icon: XCircle,
    label: 'Тему відхилено',
    className: 'bg-marun/10 border-marun/30 text-marun',
  },
}

export const TopicDetailPage = () => {
  const { id } = useParams<{ id: string }>()
  const topicId = Number(id)
  const { isAdmin, isTeacherOrAdmin } = useAuth()
  const queryClient = useQueryClient()
  const navigate = useNavigate()
  const [activeSchemeId, setActiveSchemeId] = useState<number | null>(null)

  const { data: topic, isLoading } = useQuery({
    queryKey: ['topic', topicId],
    queryFn: () => getTopic(topicId),
  })

  const deleteM = useMutation({
    mutationFn: () => deleteTopic(topicId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['topics'] })
      navigate('/')
    },
  })

  if (isLoading) return <PageSpinner />
  if (!topic) return <p className="text-center py-20 text-text-muted">Тему не знайдено</p>

  const coverStyle = topic.cover_image_url
    ? { backgroundImage: `url(${apiUrl}${topic.cover_image_url})`, backgroundSize: 'cover', backgroundPosition: 'center' }
    : { background: 'linear-gradient(135deg, #4D4634 0%, #444A38 100%)' }

  const statusCfg = topic.status !== 'approved' ? STATUS_CONFIG[topic.status] : null

  return (
    <>
      {/* Status banner for pending/rejected */}
      {statusCfg && (
        <div className={`border-b px-4 md:px-6 py-3 flex items-start gap-3 ${statusCfg.className}`}>
          <statusCfg.icon size={16} className="mt-0.5 shrink-0" />
          <div>
            <span className="text-sm font-medium">{statusCfg.label}</span>
            {topic.status === 'rejected' && topic.rejection_reason && (
              <p className="text-sm mt-0.5 opacity-80">Причина: {topic.rejection_reason}</p>
            )}
          </div>
        </div>
      )}

      {/* Hero */}
      <div className="relative h-60 flex items-end" style={coverStyle}>
        <div className="absolute inset-0 bg-black/40" />
        <div className="relative z-10 px-4 md:px-6 pb-5 w-full">
          {topic.category && (
            <Badge variant="category" className="mb-2">{topic.category}</Badge>
          )}
          <h1 className="text-2xl md:text-3xl font-bold text-white">{topic.title}</h1>
          <p className="text-white/60 text-sm mt-1">
            <BookOpen size={13} className="inline mr-1" />
            Термінів у темі: {topic.terms_count}
          </p>
        </div>
      </div>

      <div className="max-w-[1200px] mx-auto px-4 md:px-6 py-6">
        <div className="flex flex-col lg:flex-row gap-6">
          {/* Main */}
          <div className="flex-1 min-w-0">
            {topic.description && (
              <p className="text-text-secondary leading-relaxed mb-6">{topic.description}</p>
            )}

            {/* Schemes */}
            {topic.schemes.length > 0 && (
              <div className="mb-6">
                <h2 className="text-lg font-bold text-text-primary mb-3 flex items-center gap-2">
                  <Map size={18} className="text-mundyr" />
                  Схеми ({topic.schemes.length})
                </h2>
                <div className="flex flex-wrap gap-2 mb-4">
                  {topic.schemes.map((s) => (
                    <button
                      key={s.id}
                      onClick={() => setActiveSchemeId(s.id === activeSchemeId ? null : s.id)}
                      className={`px-3 py-1.5 text-sm rounded border transition-colors ${
                        activeSchemeId === s.id
                          ? 'bg-mundyr text-white border-mundyr'
                          : 'bg-white text-text-secondary border-border hover:border-mundyr'
                      }`}
                    >
                      {s.title}
                    </button>
                  ))}
                </div>
                {activeSchemeId && <SchemeViewer schemeId={activeSchemeId} />}
              </div>
            )}

            {/* Presentations */}
            {topic.presentations?.length > 0 && (
              <div className="mb-6">
                <h2 className="text-lg font-bold text-text-primary mb-3 flex items-center gap-2">
                  <Presentation size={18} className="text-mundyr" />
                  Презентації ({topic.presentations.length})
                </h2>
                <div className="space-y-2">
                  {topic.presentations.map((p) => (
                    <a
                      key={p.id}
                      href={`${apiUrl}${p.file_url}`}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="flex items-center gap-3 p-3 bg-white border border-border rounded hover:border-mundyr hover:shadow-sm transition-all"
                    >
                      <FileText size={18} className="text-mundyr shrink-0" />
                      <div className="min-w-0">
                        <p className="text-sm font-medium text-text-primary truncate">{p.title}</p>
                        <p className="text-xs text-text-muted truncate">{p.file_name}</p>
                      </div>
                    </a>
                  ))}
                </div>
              </div>
            )}
          </div>

          {/* Sidebar */}
          <div className="lg:w-72 shrink-0 space-y-4">
            {/* Attachments */}
            {topic.attachments?.length > 0 && (
              <div className="bg-white border border-border rounded p-4">
                <h3 className="font-semibold text-text-primary mb-3 text-sm">Вкладення</h3>
                <div className="space-y-2">
                  {topic.attachments.map((a) => (
                    <a
                      key={a.id}
                      href={`${apiUrl}${a.file_url}`}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="flex items-center gap-2 text-sm text-mundyr hover:underline"
                    >
                      <FileText size={14} />
                      {a.file_name}
                    </a>
                  ))}
                </div>
              </div>
            )}

            {/* Admin actions */}
            {isAdmin && (
              <div className="bg-white border border-border rounded p-4 space-y-2">
                <h3 className="font-semibold text-text-primary mb-3 text-sm">Адмін</h3>
                <Link to={`/admin/topics/${topicId}/edit`} className="block">
                  <Button variant="outline" size="sm" className="w-full justify-start">
                    <Edit size={14} /> Редагувати
                  </Button>
                </Link>
                <Link to={`/admin/topics/${topicId}/schemes`} className="block">
                  <Button variant="outline" size="sm" className="w-full justify-start">
                    <Map size={14} /> Завантажити схему
                  </Button>
                </Link>
                <Link to={`/admin/topics/${topicId}/attachments`} className="block">
                  <Button variant="outline" size="sm" className="w-full justify-start">
                    <Upload size={14} /> Вкладення
                  </Button>
                </Link>
                <Link to={`/admin/topics/${topicId}/presentations`} className="block">
                  <Button variant="outline" size="sm" className="w-full justify-start">
                    <Presentation size={14} /> Презентації
                  </Button>
                </Link>
                <Button
                  variant="danger"
                  size="sm"
                  className="w-full justify-start"
                  onClick={() => {
                    if (window.confirm('Видалити тему?')) deleteM.mutate()
                  }}
                >
                  <Trash2 size={14} /> Видалити
                </Button>
              </div>
            )}

            {/* Teacher content actions (for approved topics) */}
            {!isAdmin && isTeacherOrAdmin && topic.status === 'approved' && (
              <div className="bg-white border border-border rounded p-4 space-y-2">
                <h3 className="font-semibold text-text-primary mb-3 text-sm">Матеріали</h3>
                <Link to={`/admin/topics/${topicId}/schemes`} className="block">
                  <Button variant="outline" size="sm" className="w-full justify-start">
                    <Map size={14} /> Додати схему
                  </Button>
                </Link>
                <Link to={`/admin/topics/${topicId}/presentations`} className="block">
                  <Button variant="outline" size="sm" className="w-full justify-start">
                    <Presentation size={14} /> Додати презентацію
                  </Button>
                </Link>
                <Link to={`/admin/topics/${topicId}/attachments`} className="block">
                  <Button variant="outline" size="sm" className="w-full justify-start">
                    <Upload size={14} /> Вкладення
                  </Button>
                </Link>
              </div>
            )}

            <Link to="/" className="flex items-center gap-1 text-sm text-mundyr hover:underline">
              <ChevronRight size={14} /> Усі теми
            </Link>
          </div>
        </div>
      </div>
    </>
  )
}
