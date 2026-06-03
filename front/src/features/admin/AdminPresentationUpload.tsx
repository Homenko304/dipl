import { ChangeEvent, FormEvent, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { Upload, Trash2, FileText } from 'lucide-react'
import { uploadPresentation, deletePresentation, getPresentations } from '../presentations/presentationsApi'
import { Button } from '../../shared/components/ui/Button'
import { Input } from '../../shared/components/ui/Input'
import { useAuth } from '../../shared/hooks/useAuth'

const apiUrl = process.env.REACT_APP_API_URL ?? ''

export const AdminPresentationUpload = () => {
  const { id } = useParams<{ id: string }>()
  const topicId = Number(id)
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  const { isAdmin } = useAuth()

  const [title, setTitle] = useState('')
  const [file, setFile] = useState<File | null>(null)

  const { data: presentations = [] } = useQuery({
    queryKey: ['presentations', topicId],
    queryFn: () => getPresentations(topicId),
  })

  const uploadM = useMutation({
    mutationFn: () => uploadPresentation(topicId, title, file!),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['presentations', topicId] })
      queryClient.invalidateQueries({ queryKey: ['topic', topicId] })
      setTitle('')
      setFile(null)
    },
  })

  const deleteM = useMutation({
    mutationFn: (presentationId: number) => deletePresentation(presentationId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['presentations', topicId] })
      queryClient.invalidateQueries({ queryKey: ['topic', topicId] })
    },
  })

  return (
    <div className="max-w-[640px] mx-auto px-4 md:px-6 py-8">
      <p className="text-sm text-text-muted mb-1">
        <a href={`/topics/${topicId}`} className="hover:underline text-mundyr">← До теми</a>
      </p>
      <h1 className="text-2xl font-bold text-text-primary mb-6">Презентації</h1>

      {/* Upload form */}
      <form
        onSubmit={(e: FormEvent) => { e.preventDefault(); uploadM.mutate() }}
        className="space-y-4 mb-8"
      >
        <div>
          <label className="block text-sm font-medium text-text-primary mb-1">Назва презентації *</label>
          <Input
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            placeholder="Наприклад: Тактика наступу — лекція 1"
            required
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-text-primary mb-2">Файл (PDF або PPTX) *</label>
          <label className="flex items-center gap-3 px-4 py-3 border-2 border-dashed border-border rounded cursor-pointer hover:border-mundyr transition-colors bg-bg">
            <Upload size={18} className="text-steel" />
            <span className="text-sm text-text-secondary">
              {file ? file.name : 'Оберіть .pdf або .pptx файл'}
            </span>
            <input
              type="file"
              accept=".pdf,.ppt,.pptx,application/pdf,application/vnd.ms-powerpoint,application/vnd.openxmlformats-officedocument.presentationml.presentation"
              className="hidden"
              onChange={(e: ChangeEvent<HTMLInputElement>) => setFile(e.target.files?.[0] ?? null)}
            />
          </label>
        </div>

        {uploadM.isError && <p className="text-sm text-marun">Помилка завантаження. Спробуйте ще.</p>}

        <Button type="submit" variant="accent" disabled={!title || !file || uploadM.isPending}>
          {uploadM.isPending ? 'Завантаження...' : 'Завантажити'}
        </Button>
      </form>

      {/* Existing presentations */}
      {presentations.length > 0 && (
        <div>
          <h2 className="text-base font-semibold text-text-primary mb-3">Завантажені презентації</h2>
          <div className="space-y-2">
            {presentations.map((p) => (
              <div key={p.id} className="flex items-center gap-3 p-3 bg-white border border-border rounded">
                <FileText size={18} className="text-mundyr shrink-0" />
                <div className="flex-1 min-w-0">
                  <a
                    href={`${apiUrl}${p.file_url}`}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="text-sm font-medium text-mundyr hover:underline block truncate"
                  >
                    {p.title}
                  </a>
                  <p className="text-xs text-text-muted truncate">{p.file_name}</p>
                </div>
                {isAdmin && (
                  <Button
                    variant="danger"
                    size="sm"
                    onClick={() => deleteM.mutate(p.id)}
                    disabled={deleteM.isPending}
                  >
                    <Trash2 size={14} />
                  </Button>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      <div className="mt-6">
        <Button variant="ghost" onClick={() => navigate(-1)}>← Назад</Button>
      </div>
    </div>
  )
}
