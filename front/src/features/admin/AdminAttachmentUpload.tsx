import { ChangeEvent, FormEvent, useRef, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { Image, Paperclip, Upload } from 'lucide-react'
import api from '../../shared/lib/axios'
import { Button } from '../../shared/components/ui/Button'

const uploadAttachment = async (topicId: number, file: File) => {
  const form = new FormData()
  form.append('file', file)
  const { data } = await api.post(`/topics/${topicId}/attachments`, form)
  return data
}

const uploadCover = async (topicId: number, file: File) => {
  const form = new FormData()
  form.append('file', file)
  const { data } = await api.post(`/topics/${topicId}/cover`, form)
  return data
}

export const AdminAttachmentUpload = () => {
  const { id } = useParams<{ id: string }>()
  const topicId = Number(id)
  const navigate = useNavigate()
  const queryClient = useQueryClient()

  const [attachFile, setAttachFile] = useState<File | null>(null)
  const [coverFile, setCoverFile] = useState<File | null>(null)
  const [coverPreview, setCoverPreview] = useState<string | null>(null)
  const coverInputRef = useRef<HTMLInputElement>(null)

  const handleCoverChange = (e: ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return
    setCoverFile(file)
    setCoverPreview(URL.createObjectURL(file))
  }

  const attachMutation = useMutation({
    mutationFn: () => uploadAttachment(topicId, attachFile!),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['topic', topicId] })
      setAttachFile(null)
    },
  })

  const coverMutation = useMutation({
    mutationFn: () => uploadCover(topicId, coverFile!),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['topic', topicId] })
      setCoverFile(null)
      setCoverPreview(null)
    },
  })

  const handleAttachSubmit = (e: FormEvent) => {
    e.preventDefault()
    if (attachFile) attachMutation.mutate()
  }

  const handleCoverSubmit = (e: FormEvent) => {
    e.preventDefault()
    if (coverFile) coverMutation.mutate()
  }

  return (
    <div className="max-w-[640px] mx-auto px-4 md:px-6 py-8 space-y-8">
      <div>
        <p className="text-sm text-text-muted mb-1">
          <a href={`/topics/${topicId}`} className="hover:underline text-mundyr">← До теми</a>
        </p>
        <h1 className="text-2xl font-bold text-text-primary">Файли теми</h1>
      </div>

      {/* Cover */}
      <section className="bg-white border border-border rounded p-5">
        <h2 className="font-semibold text-text-primary mb-4 flex items-center gap-2">
          <Image size={16} className="text-mundyr" /> Обкладинка
        </h2>

        {coverPreview && (
          <img
            src={coverPreview}
            alt="preview"
            className="w-full h-40 object-cover rounded mb-4 border border-border"
          />
        )}

        <form onSubmit={handleCoverSubmit} className="flex flex-col gap-3">
          <label className="flex items-center gap-3 px-4 py-3 border-2 border-dashed border-border rounded cursor-pointer hover:border-mundyr transition-colors bg-bg">
            <Upload size={16} className="text-steel" />
            <span className="text-sm text-text-secondary">
              {coverFile ? coverFile.name : 'Оберіть зображення (jpg, png, webp)'}
            </span>
            <input
              ref={coverInputRef}
              type="file"
              accept="image/*"
              className="hidden"
              onChange={handleCoverChange}
            />
          </label>

          {coverMutation.isError && (
            <p className="text-sm text-marun">Помилка завантаження</p>
          )}
          {coverMutation.isSuccess && (
            <p className="text-sm text-step">Обкладинку оновлено</p>
          )}

          <Button
            type="submit"
            variant="primary"
            size="sm"
            disabled={!coverFile || coverMutation.isPending}
            className="self-start"
          >
            {coverMutation.isPending ? 'Завантаження...' : 'Зберегти обкладинку'}
          </Button>
        </form>
      </section>

      {/* Attachments */}
      <section className="bg-white border border-border rounded p-5">
        <h2 className="font-semibold text-text-primary mb-4 flex items-center gap-2">
          <Paperclip size={16} className="text-mundyr" /> Вкладення
        </h2>

        <form onSubmit={handleAttachSubmit} className="flex flex-col gap-3">
          <label className="flex items-center gap-3 px-4 py-3 border-2 border-dashed border-border rounded cursor-pointer hover:border-mundyr transition-colors bg-bg">
            <Upload size={16} className="text-steel" />
            <span className="text-sm text-text-secondary">
              {attachFile ? attachFile.name : 'Оберіть файл'}
            </span>
            <input
              type="file"
              className="hidden"
              onChange={(e) => setAttachFile(e.target.files?.[0] ?? null)}
            />
          </label>

          {attachMutation.isError && (
            <p className="text-sm text-marun">Помилка завантаження</p>
          )}
          {attachMutation.isSuccess && (
            <p className="text-sm text-step">Файл додано</p>
          )}

          <Button
            type="submit"
            variant="primary"
            size="sm"
            disabled={!attachFile || attachMutation.isPending}
            className="self-start"
          >
            {attachMutation.isPending ? 'Завантаження...' : 'Завантажити файл'}
          </Button>
        </form>
      </section>

      <Button variant="ghost" onClick={() => navigate(-1)}>
        ← Назад
      </Button>
    </div>
  )
}
