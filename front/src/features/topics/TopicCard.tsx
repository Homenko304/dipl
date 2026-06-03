import { useNavigate } from 'react-router-dom'
import { Map } from 'lucide-react'
import { Badge } from '../../shared/components/ui/Badge'
import { Topic } from '../../shared/types'

interface Props { topic: Topic & { schemes_count?: number } }

export const TopicCard = ({ topic }: Props) => {
  const navigate = useNavigate()

  return (
    <div
      onClick={() => navigate(`/topics/${topic.id}`)}
      className="bg-surface border border-border rounded shadow-card hover:shadow-card-hover hover:-translate-y-0.5 transition-all duration-200 cursor-pointer overflow-hidden"
    >
      <div className="h-40 bg-bg-muted flex items-center justify-center overflow-hidden">
        {topic.cover_image_url ? (
          <img
            src={`${process.env.REACT_APP_API_URL ?? ''}${topic.cover_image_url}`}
            alt={topic.title}
            className="w-full h-full object-cover"
          />
        ) : (
          <Map size={40} className="text-steel/40" />
        )}
      </div>

      <div className="p-4">
        {topic.category && (
          <Badge variant="category" className="mb-2">
            {topic.category}
          </Badge>
        )}
        <h3 className="text-[18px] font-bold text-text-primary leading-snug mb-1 line-clamp-2">
          {topic.title}
        </h3>
        {topic.description && (
          <p className="text-sm text-text-secondary line-clamp-2 mb-3">
            {topic.description}
          </p>
        )}
        {topic.schemes_count !== undefined && (
          <p className="text-xs text-text-muted">
            {topic.schemes_count} {topic.schemes_count === 1 ? 'схема' : 'схеми'}
          </p>
        )}
      </div>
    </div>
  )
}
