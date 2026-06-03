import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Search, ChevronRight } from 'lucide-react'
import { Link } from 'react-router-dom'
import { searchTerms } from './termsApi'
import { Input } from '../../shared/components/ui/Input'
import { PageSpinner } from '../../shared/components/ui/Spinner'
import { useDebounce } from '../../shared/hooks/useDebounce'

export const TermSearchPage = () => {
  const [query, setQuery] = useState('')
  const debouncedQuery = useDebounce(query, 400)

  const { data: terms = [], isLoading } = useQuery({
    queryKey: ['terms', debouncedQuery],
    queryFn: () => searchTerms(debouncedQuery || undefined),
  })

  return (
    <div className="max-w-[800px] mx-auto px-4 md:px-6 py-6">
      <h1 className="text-2xl font-bold text-text-primary mb-6">Пошук термінів</h1>

      {/* Search input */}
      <div className="relative mb-6 sticky top-2 z-10">
        <Search
          size={16}
          className="absolute left-3 top-1/2 -translate-y-1/2 text-text-muted"
        />
        <Input
          className="pl-9"
          placeholder="Пошук по термінах..."
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          autoFocus
        />
      </div>

      {/* Results */}
      {isLoading ? (
        <PageSpinner />
      ) : !query && terms.length === 0 ? (
        <p className="text-text-muted text-center py-12">Почніть вводити термін</p>
      ) : terms.length === 0 ? (
        <p className="text-text-muted text-center py-12">Нічого не знайдено</p>
      ) : (
        <div className="space-y-3">
          {terms.map((term) => (
            <div
              key={term.id}
              className="bg-white border border-border rounded p-4 shadow-card"
            >
              <div className="flex items-start justify-between gap-4">
                <div className="flex-1 min-w-0">
                  <h3 className="font-semibold text-text-primary mb-1">{term.title}</h3>
                  <p className="text-sm text-text-secondary leading-relaxed">
                    {term.definition}
                  </p>
                </div>
                {term.topic_id && (
                  <Link
                    to={`/topics/${term.topic_id}`}
                    className="shrink-0 flex items-center gap-1 text-xs text-mundyr hover:underline whitespace-nowrap"
                  >
                    До теми <ChevronRight size={12} />
                  </Link>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
