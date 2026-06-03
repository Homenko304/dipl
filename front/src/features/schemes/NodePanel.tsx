import { X } from 'lucide-react'
import { NodeData } from '../../shared/types'
import { NODE_TYPE_LABELS } from './CustomNode'

interface Props {
  node: NodeData | null
  onClose: () => void
}

const TYPE_COLORS: Record<string, string> = {
  unit:            '#293757',
  position:        '#671318',
  action:          '#F39200',
  area:            '#035C6B',
  infantry:        '#293757',
  mechanized:      '#293757',
  armor:           '#293757',
  artillery:       '#4D4634',
  air_defense:     '#035C6B',
  engineering:     '#6A653A',
  medical:         '#671318',
  command_post:    '#4D4634',
  logistics:       '#6A653A',
  reconnaissance:  '#293757',
  observation_post:'#671318',
  checkpoint:      '#4D4634',
  fire_position:   '#671318',
  minefield:       '#F39200',
  obstacle:        '#6A653A',
  strongpoint:     '#293757',
  assembly_area:   '#035C6B',
  mortar:          '#4D4634',
  machine_gun:     '#293757',
  antitank:        '#671318',
  sniper:          '#293757',
}

export const NodePanel = ({ node, onClose }: Props) => {
  if (!node) return null

  const color = TYPE_COLORS[node.type] || '#4D4634'
  const label = NODE_TYPE_LABELS[node.type] || node.type

  return (
    <div
      className="w-[280px] bg-white border-l-[3px] flex flex-col shadow-card-hover"
      style={{ borderLeftColor: color, minHeight: 200 }}
    >
      <div className="flex items-center justify-between p-4 border-b border-border">
        <span
          className="inline-block text-[11px] font-semibold uppercase tracking-wider rounded-sm px-2 py-0.5 text-white"
          style={{ backgroundColor: color === '#F39200' ? color : color, color: color === '#F39200' ? '#1C1A14' : 'white' }}
        >
          {label}
        </span>
        <button
          onClick={onClose}
          className="text-text-muted hover:text-text-primary transition-colors"
          aria-label="Закрити"
        >
          <X size={18} />
        </button>
      </div>

      <div className="p-4 flex-1">
        <h3 className="font-bold text-text-primary text-base mb-3">{node.label}</h3>
        {node.description ? (
          <p className="text-sm text-text-secondary leading-relaxed">{node.description}</p>
        ) : (
          <p className="text-sm text-text-muted italic">Опис відсутній</p>
        )}
      </div>
    </div>
  )
}
