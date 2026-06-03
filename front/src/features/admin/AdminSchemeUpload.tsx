import { ChangeEvent, FormEvent, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { Upload, ChevronDown, ChevronUp } from 'lucide-react'
import { createScheme } from '../schemes/schemesApi'
import { Button } from '../../shared/components/ui/Button'
import { Input } from '../../shared/components/ui/Input'
import { NODE_TYPE_LABELS } from '../schemes/CustomNode'

interface NodesData {
  nodes: unknown[]
  edges: unknown[]
}

const SYMBOL_COLORS: Record<string, string> = {
  unit:'#293757', position:'#671318', action:'#F39200', area:'#035C6B',
  infantry:'#293757', mechanized:'#293757', armor:'#293757', artillery:'#4D4634',
  air_defense:'#035C6B', engineering:'#6A653A', medical:'#671318', command_post:'#4D4634',
  logistics:'#6A653A', reconnaissance:'#293757', observation_post:'#671318',
  checkpoint:'#4D4634', fire_position:'#671318', minefield:'#F39200',
  obstacle:'#6A653A', strongpoint:'#293757', assembly_area:'#035C6B',
  mortar:'#4D4634', machine_gun:'#293757', antitank:'#671318', sniper:'#293757',
}

const SymbolLegend = () => {
  const [open, setOpen] = useState(false)
  return (
    <div className="border border-border rounded overflow-hidden">
      <button
        type="button"
        onClick={() => setOpen((v) => !v)}
        className="w-full flex items-center justify-between px-4 py-2.5 bg-bg-muted text-sm font-medium text-text-primary hover:bg-bg transition-colors"
      >
        <span>Типи вузлів (символи 140 наказу / NATO)</span>
        {open ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
      </button>
      {open && (
        <div className="p-3 grid grid-cols-2 sm:grid-cols-3 gap-1.5">
          {Object.entries(NODE_TYPE_LABELS).map(([type, label]) => (
            <div key={type} className="flex items-center gap-2 py-1">
              <span
                className="w-3 h-3 rounded-sm shrink-0"
                style={{ backgroundColor: SYMBOL_COLORS[type] || '#4D4634' }}
              />
              <span className="text-xs text-text-secondary">
                <code className="font-mono text-[10px] bg-bg-muted px-0.5 rounded">{type}</code>
                {' '}{label}
              </span>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

export const AdminSchemeUpload = () => {
  const { id } = useParams<{ id: string }>()
  const topicId = Number(id)
  const navigate = useNavigate()
  const queryClient = useQueryClient()

  const [title, setTitle] = useState('')
  const [description, setDescription] = useState('')
  const [nodesData, setNodesData] = useState<NodesData | null>(null)
  const [jsonError, setJsonError] = useState('')
  const [fileName, setFileName] = useState('')

  const handleFile = (e: ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return
    setFileName(file.name)
    setJsonError('')
    const reader = new FileReader()
    reader.onload = (ev) => {
      try {
        const parsed = JSON.parse(ev.target?.result as string)
        if (!parsed.nodes || !parsed.edges) {
          setJsonError('JSON повинен містити поля "nodes" та "edges"')
          setNodesData(null)
          return
        }
        setNodesData(parsed)
      } catch {
        setJsonError('Невалідний JSON файл')
        setNodesData(null)
      }
    }
    reader.readAsText(file)
  }

  const handleJson = (e: ChangeEvent<HTMLTextAreaElement>) => {
    setJsonError('')
    setFileName('')
    try {
      const parsed = JSON.parse(e.target.value)
      if (!parsed.nodes || !parsed.edges) {
        setJsonError('JSON повинен містити поля "nodes" та "edges"')
        setNodesData(null)
        return
      }
      setNodesData(parsed)
    } catch {
      if (e.target.value.trim()) setJsonError('Невалідний JSON')
      setNodesData(null)
    }
  }

  const mutation = useMutation({
    mutationFn: () => createScheme(topicId, { title, description, nodes_data: nodesData! }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['topic', topicId] })
      navigate(`/topics/${topicId}`)
    },
  })

  return (
    <div className="max-w-[640px] mx-auto px-4 md:px-6 py-8">
      <p className="text-sm text-text-muted mb-1">
        <a href={`/topics/${topicId}`} className="hover:underline text-mundyr">← До теми</a>
      </p>
      <h1 className="text-2xl font-bold text-text-primary mb-6">Завантажити схему</h1>

      <form
        onSubmit={(e: FormEvent) => { e.preventDefault(); mutation.mutate() }}
        className="space-y-5"
      >
        <div>
          <label className="block text-sm font-medium text-text-primary mb-1">Назва *</label>
          <Input
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            placeholder="Назва схеми"
            required
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-text-primary mb-1">Опис</label>
          <Input
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            placeholder="Короткий опис схеми"
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-text-primary mb-2">
            JSON файл схеми
          </label>
          <label className="flex items-center gap-3 px-4 py-3 border-2 border-dashed border-border rounded cursor-pointer hover:border-mundyr transition-colors bg-bg">
            <Upload size={18} className="text-steel" />
            <span className="text-sm text-text-secondary">
              {fileName || 'Оберіть .json файл'}
            </span>
            <input
              type="file"
              accept=".json,application/json"
              className="hidden"
              onChange={handleFile}
            />
          </label>
        </div>

        <div>
          <label className="block text-sm font-medium text-text-primary mb-1">
            або вставте JSON вручну
          </label>
          <textarea
            onChange={handleJson}
            placeholder={'{\n  "nodes": [],\n  "edges": []\n}'}
            rows={6}
            className="w-full px-3 py-2 bg-white border border-border rounded text-sm font-mono text-text-primary placeholder:text-text-muted focus:outline-none focus:border-mundyr focus:ring-2 focus:ring-mundyr/15 resize-y transition-colors"
          />
        </div>

        {jsonError && <p className="text-sm text-marun">{jsonError}</p>}

        {nodesData && (
          <div className="bg-bg-muted border border-border rounded px-4 py-3 text-sm text-text-secondary">
            ✓ Вузлів: <strong>{nodesData.nodes.length}</strong> · Зв'язків:{' '}
            <strong>{nodesData.edges.length}</strong>
          </div>
        )}

        <SymbolLegend />

        {mutation.isError && (
          <p className="text-sm text-marun">Помилка збереження. Спробуйте ще.</p>
        )}

        <div className="flex gap-3 pt-2">
          <Button
            type="submit"
            variant="accent"
            disabled={!nodesData || !title || mutation.isPending}
          >
            {mutation.isPending ? 'Збереження...' : 'Зберегти схему'}
          </Button>
          <Button type="button" variant="ghost" onClick={() => navigate(-1)}>
            Скасувати
          </Button>
        </div>
      </form>
    </div>
  )
}
