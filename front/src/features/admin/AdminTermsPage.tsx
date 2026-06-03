import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Pencil, Trash2, Plus, X, Check } from 'lucide-react'
import { searchTerms, createTerm, updateTerm, deleteTerm } from '../terms/termsApi'
import { Button } from '../../shared/components/ui/Button'
import { Input } from '../../shared/components/ui/Input'
import { PageSpinner } from '../../shared/components/ui/Spinner'
import { useDebounce } from '../../shared/hooks/useDebounce'
import { Term } from '../../shared/types'

interface TermForm { title: string; definition: string; topic_id: string }
const emptyForm = (): TermForm => ({ title: '', definition: '', topic_id: '' })

const toPayload = (f: TermForm) => ({
  title: f.title.trim(),
  definition: f.definition.trim(),
  topic_id: f.topic_id ? Number(f.topic_id) : undefined,
})

export const AdminTermsPage = () => {
  const qc = useQueryClient()
  const [query, setQuery] = useState('')
  const debouncedQuery = useDebounce(query, 400)
  const [editingId, setEditingId] = useState<number | null>(null)
  const [editForm, setEditForm] = useState<TermForm>(emptyForm())
  const [newForm, setNewForm] = useState<TermForm>(emptyForm())
  const [showNew, setShowNew] = useState(false)

  const { data: terms = [], isLoading } = useQuery({
    queryKey: ['terms', debouncedQuery],
    queryFn: () => searchTerms(debouncedQuery || undefined),
  })

  const createM = useMutation({
    mutationFn: () => createTerm(toPayload(newForm)),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['terms'] })
      setNewForm(emptyForm())
      setShowNew(false)
    },
  })

  const updateM = useMutation({
    mutationFn: (id: number) => updateTerm(id, toPayload(editForm)),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['terms'] })
      setEditingId(null)
    },
  })

  const deleteM = useMutation({
    mutationFn: deleteTerm,
    onSuccess: () => qc.invalidateQueries({ queryKey: ['terms'] }),
  })

  const startEdit = (term: Term) => {
    setEditingId(term.id)
    setEditForm({ title: term.title, definition: term.definition, topic_id: term.topic_id ? String(term.topic_id) : '' })
  }

  const textareaClass = 'w-full px-3 py-2 bg-white border border-border rounded text-sm text-text-primary placeholder:text-text-muted focus:outline-none focus:border-mundyr focus:ring-2 focus:ring-mundyr/15 resize-none transition-colors'

  return (
    <div className="max-w-[800px] mx-auto px-4 md:px-6 py-6">
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold text-text-primary">Управління термінами</h1>
        {!showNew && (
          <Button variant="accent" size="sm" onClick={() => setShowNew(true)}>
            <Plus size={14} /> Новий термін
          </Button>
        )}
      </div>

      {showNew && (
        <div className="bg-white border border-mundyr/30 rounded p-4 mb-5 space-y-3">
          <h3 className="font-semibold text-text-primary text-sm">Новий термін</h3>
          <Input
            placeholder="Термін *"
            value={newForm.title}
            onChange={(e) => setNewForm({ ...newForm, title: e.target.value })}
          />
          <textarea
            placeholder="Визначення *"
            rows={3}
            value={newForm.definition}
            onChange={(e) => setNewForm({ ...newForm, definition: e.target.value })}
            className={textareaClass}
          />
          <Input
            type="number"
            placeholder="ID теми (необов'язково)"
            value={newForm.topic_id}
            onChange={(e) => setNewForm({ ...newForm, topic_id: e.target.value })}
          />
          {createM.isError && <p className="text-sm text-marun">Помилка збереження</p>}
          <div className="flex gap-2">
            <Button
              variant="accent"
              size="sm"
              onClick={() => createM.mutate()}
              disabled={!newForm.title.trim() || !newForm.definition.trim() || createM.isPending}
            >
              {createM.isPending ? 'Збереження...' : 'Зберегти'}
            </Button>
            <Button variant="ghost" size="sm" onClick={() => { setShowNew(false); setNewForm(emptyForm()) }}>
              Скасувати
            </Button>
          </div>
        </div>
      )}

      <div className="relative mb-4">
        <Input
          placeholder="Пошук по термінах..."
          value={query}
          onChange={(e) => setQuery(e.target.value)}
        />
      </div>

      {isLoading ? (
        <PageSpinner />
      ) : terms.length === 0 ? (
        <p className="text-text-muted text-center py-12">
          {query ? 'Нічого не знайдено' : 'Терміни відсутні'}
        </p>
      ) : (
        <div className="space-y-2">
          {terms.map((term) =>
            editingId === term.id ? (
              <div key={term.id} className="bg-white border border-mundyr/30 rounded p-4 space-y-3">
                <Input
                  value={editForm.title}
                  onChange={(e) => setEditForm({ ...editForm, title: e.target.value })}
                  placeholder="Термін"
                />
                <textarea
                  rows={3}
                  value={editForm.definition}
                  onChange={(e) => setEditForm({ ...editForm, definition: e.target.value })}
                  className={textareaClass}
                />
                <Input
                  type="number"
                  placeholder="ID теми (необов'язково)"
                  value={editForm.topic_id}
                  onChange={(e) => setEditForm({ ...editForm, topic_id: e.target.value })}
                />
                <div className="flex gap-2">
                  <Button
                    variant="accent"
                    size="sm"
                    onClick={() => updateM.mutate(term.id)}
                    disabled={updateM.isPending}
                  >
                    <Check size={13} /> Зберегти
                  </Button>
                  <Button variant="ghost" size="sm" onClick={() => setEditingId(null)}>
                    <X size={13} /> Скасувати
                  </Button>
                </div>
              </div>
            ) : (
              <div key={term.id} className="bg-white border border-border rounded p-4 flex gap-4 items-start shadow-card">
                <div className="flex-1 min-w-0">
                  <h3 className="font-semibold text-text-primary mb-1">{term.title}</h3>
                  <p className="text-sm text-text-secondary leading-relaxed">{term.definition}</p>
                  {term.topic_id && (
                    <p className="text-xs text-text-muted mt-1">Тема #{term.topic_id}</p>
                  )}
                </div>
                <div className="flex gap-1 shrink-0">
                  <button
                    onClick={() => startEdit(term)}
                    className="p-1.5 text-text-muted hover:text-mundyr transition-colors"
                    title="Редагувати"
                  >
                    <Pencil size={15} />
                  </button>
                  <button
                    onClick={() => {
                      if (window.confirm(`Видалити термін "${term.title}"?`)) deleteM.mutate(term.id)
                    }}
                    className="p-1.5 text-text-muted hover:text-marun transition-colors"
                    title="Видалити"
                  >
                    <Trash2 size={15} />
                  </button>
                </div>
              </div>
            )
          )}
        </div>
      )}
    </div>
  )
}
