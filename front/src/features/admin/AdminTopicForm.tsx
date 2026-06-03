import { FormEvent, useEffect, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { getTopic, createTopic, updateTopic } from '../topics/topicsApi'
import { Button } from '../../shared/components/ui/Button'
import { Input } from '../../shared/components/ui/Input'
import { PageSpinner } from '../../shared/components/ui/Spinner'
import { useAuth } from '../../shared/hooks/useAuth'

export const AdminTopicForm = () => {
  const { id } = useParams<{ id: string }>()
  const topicId = id ? Number(id) : null
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  const { isAdmin, isTeacher } = useAuth()
  const isEdit = !!topicId

  const [title, setTitle] = useState('')
  const [description, setDescription] = useState('')
  const [category, setCategory] = useState('')

  const { data: topic, isLoading } = useQuery({
    queryKey: ['topic', topicId],
    queryFn: () => getTopic(topicId!),
    enabled: isEdit,
  })

  useEffect(() => {
    if (topic) {
      setTitle(topic.title)
      setDescription(topic.description ?? '')
      setCategory(topic.category ?? '')
    }
  }, [topic])

  const mutation = useMutation({
    mutationFn: () =>
      isEdit
        ? updateTopic(topicId!, { title, description, category })
        : createTopic({ title, description, category }),
    onSuccess: (data) => {
      queryClient.invalidateQueries({ queryKey: ['topics'] })
      if (isEdit) queryClient.invalidateQueries({ queryKey: ['topic', topicId] })
      navigate(data.status === 'pending' ? '/' : `/topics/${data.id}`)
    },
  })

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault()
    mutation.mutate()
  }

  if (isEdit && isLoading) return <PageSpinner />

  const submitLabel = isTeacher && !isEdit
    ? 'Надіслати на затвердження'
    : isEdit ? 'Зберегти' : 'Опублікувати'

  return (
    <div className="max-w-[640px] mx-auto px-4 md:px-6 py-8">
      <p className="text-sm text-text-muted mb-1">
        <a href="/" className="hover:underline text-mundyr">Теми</a>
        {' / '}
        {isEdit ? 'Редагувати' : 'Нова тема'}
      </p>
      <h1 className="text-2xl font-bold text-text-primary mb-2">
        {isEdit ? 'Редагувати тему' : 'Нова тема'}
      </h1>

      {isTeacher && !isEdit && (
        <div className="mb-5 px-4 py-3 bg-gold/10 border border-gold/30 rounded text-sm text-[#7a4900]">
          Після збереження тема буде надіслана головному адміністратору на затвердження. Поки тема очікує на затвердження, вона не буде видна курсантам.
        </div>
      )}

      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label className="block text-sm font-medium text-text-primary mb-1">Назва *</label>
          <Input
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            placeholder="Назва теми"
            required
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-text-primary mb-1">Категорія</label>
          <Input
            value={category}
            onChange={(e) => setCategory(e.target.value)}
            placeholder="Тактика, Стрільба, Медицина..."
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-text-primary mb-1">Опис</label>
          <textarea
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            placeholder="Короткий опис теми..."
            rows={5}
            className="w-full px-3 py-2 bg-white border border-border rounded text-sm text-text-primary placeholder:text-text-muted focus:outline-none focus:border-mundyr focus:ring-2 focus:ring-mundyr/15 resize-none transition-colors"
          />
        </div>

        {mutation.isError && (
          <p className="text-sm text-marun">Помилка збереження. Спробуйте ще.</p>
        )}

        <div className="flex gap-3 pt-2">
          <Button type="submit" variant="accent" disabled={mutation.isPending}>
            {mutation.isPending ? 'Збереження...' : submitLabel}
          </Button>
          <Button type="button" variant="ghost" onClick={() => navigate(-1)}>
            Скасувати
          </Button>
        </div>
      </form>
    </div>
  )
}
