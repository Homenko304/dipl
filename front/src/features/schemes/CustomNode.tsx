import { Handle, Position, NodeProps } from 'reactflow'

// Colors per symbol type
const NODE_COLORS: Record<string, string> = {
  // Legacy basic types
  unit:            '#293757',
  position:        '#671318',
  action:          '#F39200',
  area:            '#035C6B',
  // Military unit types (NATO APP-6 / 140 наказ)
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
  // Tactical markers
  checkpoint:      '#4D4634',
  fire_position:   '#671318',
  minefield:       '#F39200',
  obstacle:        '#6A653A',
  strongpoint:     '#293757',
  assembly_area:   '#035C6B',
  // Weapon markers
  mortar:          '#4D4634',
  machine_gun:     '#293757',
  antitank:        '#671318',
  sniper:          '#293757',
}

const NODE_TEXT_DARK = new Set(['action', 'minefield'])

// Ukrainian labels for each type
export const NODE_TYPE_LABELS: Record<string, string> = {
  unit:            'Підрозділ',
  position:        'Позиція',
  action:          'Дія',
  area:            'Район',
  infantry:        'Піхота',
  mechanized:      'Мех. піхота',
  armor:           'Броньовані',
  artillery:       'Артилерія',
  air_defense:     'ПВО',
  engineering:     'Інженерні',
  medical:         'Медичний',
  command_post:    'КП',
  logistics:       'Тилові',
  reconnaissance:  'Розвідка',
  observation_post:'ПСП',
  checkpoint:      'КПП',
  fire_position:   'Вогн. позиція',
  minefield:       'Мінне поле',
  obstacle:        'Загородження',
  strongpoint:     'Опорний пункт',
  assembly_area:   'Р-н зосередження',
  mortar:          'Міномет',
  machine_gun:     'Кулемет',
  antitank:        'ПТРК / РПГ',
  sniper:          'Снайпер',
}

// NATO APP-6 / 140 наказ simplified SVG symbols (40×24 viewBox)
const MilSymbol = ({ type }: { type: string }) => {
  const c = 'currentColor'
  const s = { stroke: c, fill: 'none', strokeWidth: 2 }
  const sf = { ...s, strokeWidth: 1.5 }

  switch (type) {
    // Піхота — прямокутник з діагональним X
    case 'infantry':
      return (
        <svg viewBox="0 0 40 24" width={36} height={22}>
          <rect x="1" y="1" width="38" height="22" {...s} />
          <line x1="1" y1="1" x2="39" y2="23" {...sf} />
          <line x1="39" y1="1" x2="1" y2="23" {...sf} />
        </svg>
      )
    // Механізована піхота — прямокутник з X + овал (гусениця) впритул знизу
    case 'mechanized':
      return (
        <svg viewBox="0 0 40 28" width={36} height={25}>
          <rect x="1" y="1" width="38" height="20" {...s} />
          <line x1="1" y1="1" x2="39" y2="21" {...sf} />
          <line x1="39" y1="1" x2="1" y2="21" {...sf} />
          <ellipse cx="20" cy="24" rx="10" ry="3.5" stroke={c} strokeWidth={1.5} fill="none" />
        </svg>
      )
    // Броньовані — прямокутник з овалом всередині
    case 'armor':
      return (
        <svg viewBox="0 0 40 24" width={36} height={22}>
          <rect x="1" y="1" width="38" height="22" {...s} />
          <ellipse cx="20" cy="12" rx="13" ry="7" stroke={c} strokeWidth={1.5} fill="none" />
        </svg>
      )
    // Артилерія — прямокутник із заповненим колом (NATO APP-6: filled circle inside rect)
    case 'artillery':
      return (
        <svg viewBox="0 0 40 24" width={36} height={22}>
          <rect x="1" y="1" width="38" height="22" {...s} />
          <circle cx="20" cy="12" r="7" stroke={c} strokeWidth={1.5} fill={c} />
        </svg>
      )
    // ПВО — прямокутник (рамка наземного підрозділу) + арки вгору всередині (зенітний вогонь)
    case 'air_defense':
      return (
        <svg viewBox="0 0 40 24" width={36} height={22}>
          <rect x="1" y="1" width="38" height="22" {...s} />
          <path d="M 6 20 Q 13 4 20 3 Q 27 4 34 20" stroke={c} strokeWidth={1.5} fill="none" />
          <circle cx="20" cy="20" r="2" fill={c} />
        </svg>
      )
    // Інженерні — прямокутник з косим штрихуванням
    case 'engineering':
      return (
        <svg viewBox="0 0 40 24" width={36} height={22}>
          <rect x="1" y="1" width="38" height="22" {...s} />
          <line x1="1" y1="12" x2="14" y2="1" {...sf} />
          <line x1="1" y1="23" x2="27" y2="1" {...sf} />
          <line x1="13" y1="23" x2="39" y2="1" {...sf} />
          <line x1="26" y1="23" x2="39" y2="10" {...sf} />
        </svg>
      )
    // Медичний пункт — хрест
    case 'medical':
      return (
        <svg viewBox="0 0 40 24" width={36} height={22}>
          <rect x="15" y="1" width="10" height="22" stroke={c} strokeWidth={1.5} fill="none" />
          <rect x="1" y="8" width="38" height="8" stroke={c} strokeWidth={1.5} fill="none" />
        </svg>
      )
    // Командний пункт — прямокутник з флагштоком
    case 'command_post':
      return (
        <svg viewBox="0 0 40 28" width={36} height={25}>
          <rect x="1" y="8" width="38" height="20" {...s} />
          <line x1="20" y1="1" x2="20" y2="8" stroke={c} strokeWidth={2} />
          <polyline points="20,1 36,4 20,7" stroke={c} strokeWidth={1.5} fill="none" />
        </svg>
      )
    // Тилові — прямокутник з колесами знизу (wheeled transport, NATO CSS символ)
    case 'logistics':
      return (
        <svg viewBox="0 0 40 30" width={36} height={27}>
          <rect x="1" y="1" width="38" height="18" {...s} />
          <circle cx="13" cy="25" r="4" stroke={c} strokeWidth={1.5} fill="none" />
          <circle cx="27" cy="25" r="4" stroke={c} strokeWidth={1.5} fill="none" />
          <line x1="1" y1="19" x2="39" y2="19" stroke={c} strokeWidth={1} />
        </svg>
      )
    // Розвідка — прямокутник з косою рискою (кавалерійський символ NATO APP-6)
    case 'reconnaissance':
      return (
        <svg viewBox="0 0 40 24" width={36} height={22}>
          <rect x="1" y="1" width="38" height="22" {...s} />
          <line x1="6" y1="20" x2="34" y2="4" stroke={c} strokeWidth={2.5} />
        </svg>
      )
    // Пункт спостереження — кола (біноклі)
    case 'observation_post':
      return (
        <svg viewBox="0 0 40 24" width={36} height={22}>
          <circle cx="13" cy="12" r="8" {...sf} />
          <circle cx="27" cy="12" r="8" {...sf} />
          <line x1="21" y1="12" x2="19" y2="12" stroke={c} strokeWidth={2} />
        </svg>
      )
    // Контрольно-пропускний пункт — шлагбаум
    case 'checkpoint':
      return (
        <svg viewBox="0 0 40 24" width={36} height={22}>
          <line x1="8" y1="1" x2="8" y2="23" stroke={c} strokeWidth={2} />
          <line x1="8" y1="8" x2="36" y2="8" stroke={c} strokeWidth={2} />
          <line x1="8" y1="8" x2="16" y2="16" stroke={c} strokeWidth={1.5} />
          <line x1="16" y1="8" x2="24" y2="16" stroke={c} strokeWidth={1.5} />
          <line x1="24" y1="8" x2="32" y2="16" stroke={c} strokeWidth={1.5} />
        </svg>
      )
    // Вогнева позиція — дуги/промені
    case 'fire_position':
      return (
        <svg viewBox="0 0 40 24" width={36} height={22}>
          <path d="M 8 22 Q 20 2 32 22" stroke={c} strokeWidth={2} fill="none" />
          <path d="M 12 22 Q 20 8 28 22" stroke={c} strokeWidth={1.5} fill="none" />
          <circle cx="20" cy="21" r="2" fill={c} />
        </svg>
      )
    // Мінне поле — ряд мін (коло з хрестиком, NATO APP-6 mine symbol) над базовою лінією
    case 'minefield':
      return (
        <svg viewBox="0 0 40 24" width={36} height={22}>
          <line x1="1" y1="20" x2="39" y2="20" stroke={c} strokeWidth={1.5} />
          {/* три міни: коло + хрестик всередині */}
          {[8, 20, 32].map((cx) => (
            <g key={cx}>
              <circle cx={cx} cy="11" r="5" stroke={c} strokeWidth={1.5} fill="none" />
              <line x1={cx} y1="6" x2={cx} y2="16" stroke={c} strokeWidth={1} />
              <line x1={cx - 5} y1="11" x2={cx + 5} y2="11" stroke={c} strokeWidth={1} />
            </g>
          ))}
        </svg>
      )
    // Загородження — зиґзаґ
    case 'obstacle':
      return (
        <svg viewBox="0 0 40 24" width={36} height={22}>
          <polyline points="0,18 8,6 16,18 24,6 32,18 40,6" stroke={c} strokeWidth={2.5} fill="none" />
        </svg>
      )
    // Опорний пункт — прямокутник з кутовими мітками
    case 'strongpoint':
      return (
        <svg viewBox="0 0 40 24" width={36} height={22}>
          <rect x="8" y="5" width="24" height="14" {...s} />
          <polyline points="0,0 10,0 10,5" stroke={c} strokeWidth={1.5} fill="none" />
          <polyline points="40,0 30,0 30,5" stroke={c} strokeWidth={1.5} fill="none" />
          <polyline points="0,24 10,24 10,19" stroke={c} strokeWidth={1.5} fill="none" />
          <polyline points="40,24 30,24 30,19" stroke={c} strokeWidth={1.5} fill="none" />
        </svg>
      )
    // Район зосередження — пунктирний прямокутник
    case 'assembly_area':
      return (
        <svg viewBox="0 0 40 24" width={36} height={22}>
          <rect x="1" y="1" width="38" height="22" stroke={c} strokeWidth={1.5} fill="none" strokeDasharray="5 3" />
          <line x1="10" y1="12" x2="30" y2="12" stroke={c} strokeWidth={1} strokeDasharray="3 2" />
        </svg>
      )
    // Міномет — NATO APP-6 equipment symbol: вертикальний ствол, V-зріз зверху,
    // одна перекладина (двонога), коло знизу (опорна плита)
    case 'mortar':
      return (
        <svg viewBox="0 0 40 34" width={32} height={27}>
          {/* V-подібний дульний зріз */}
          <polyline points="13,8 20,2 27,8" stroke={c} strokeWidth={2} fill="none" />
          {/* ствол (вертикальний) */}
          <line x1="20" y1="2" x2="20" y2="22" stroke={c} strokeWidth={2} />
          {/* двонога — одна горизонтальна перекладина */}
          <line x1="10" y1="16" x2="30" y2="16" stroke={c} strokeWidth={1.5} />
          {/* опорна плита — коло знизу */}
          <circle cx="20" cy="29" r="4" stroke={c} strokeWidth={1.5} fill="none" />
        </svg>
      )
    // Кулемет — NATO APP-6 equipment symbol: ідентично міномету але
    // дві горизонтальні перекладини замість одної + кола
    case 'machine_gun':
      return (
        <svg viewBox="0 0 40 30" width={32} height={24}>
          {/* V-подібний дульний зріз */}
          <polyline points="13,7 20,2 27,7" stroke={c} strokeWidth={2} fill="none" />
          {/* ствол (вертикальний) */}
          <line x1="20" y1="2" x2="20" y2="26" stroke={c} strokeWidth={2} />
          {/* верхня перекладина */}
          <line x1="10" y1="13" x2="30" y2="13" stroke={c} strokeWidth={1.5} />
          {/* нижня перекладина */}
          <line x1="10" y1="23" x2="30" y2="23" stroke={c} strokeWidth={1.5} />
        </svg>
      )
    // ПТРК — NATO APP-6 unit symbol: прямокутник + великий трикутник вгору всередині
    // (офіційний символ Anti-Tank Missiles за APP-6)
    case 'antitank':
      return (
        <svg viewBox="0 0 40 24" width={36} height={22}>
          <rect x="1" y="1" width="38" height="22" {...s} />
          {/* великий трикутник вгору — офіційний NATO AT Missiles символ */}
          <polyline points="3,22 20,3 37,22" stroke={c} strokeWidth={1.5} fill="none" />
          {/* центральна вертикальна лінія вздовж трикутника */}
          <line x1="20" y1="3" x2="20" y2="22" stroke={c} strokeWidth={1} />
        </svg>
      )
    // Снайпер — NATO APP-6B unit symbol: піхотна рамка (прямокутник + X)
    // + два короткі горизонтальні штрихи вгорі (оптичний приціл/scope modifier)
    case 'sniper':
      return (
        <svg viewBox="0 0 40 24" width={36} height={22}>
          <rect x="1" y="1" width="38" height="22" {...s} />
          {/* X — базовий піхотний символ */}
          <line x1="1" y1="1" x2="39" y2="23" stroke={c} strokeWidth={1.5} />
          <line x1="39" y1="1" x2="1" y2="23" stroke={c} strokeWidth={1.5} />
          {/* два короткі штрихи зверху — scope modifier (sniper identifier) */}
          <line x1="9" y1="4" x2="17" y2="4" stroke={c} strokeWidth={2} />
          <line x1="23" y1="4" x2="31" y2="4" stroke={c} strokeWidth={2} />
          {/* коротка вертикальна лінія між штрихами */}
          <line x1="20" y1="4" x2="20" y2="9" stroke={c} strokeWidth={1.5} />
        </svg>
      )
    // Legacy: generic unit
    case 'unit':
      return <span style={{ fontSize: 16 }}>👥</span>
    case 'position':
      return <span style={{ fontSize: 16 }}>📍</span>
    case 'action':
      return <span style={{ fontSize: 16 }}>⚡</span>
    case 'area':
      return <span style={{ fontSize: 16 }}>🗺️</span>
    default:
      return <span style={{ fontSize: 16 }}>■</span>
  }
}

export const CustomNode = ({ data, selected }: NodeProps) => {
  const type: string = data.type || 'unit'
  const bg = data.color || NODE_COLORS[type] || '#4D4634'
  const isDark = !NODE_TEXT_DARK.has(type)
  const textColor = isDark ? '#FFFFFF' : '#1C1A14'

  return (
    <>
      <Handle type="target" position={Position.Top} style={{ background: bg }} />
      <div
        style={{
          backgroundColor: bg,
          color: textColor,
          minWidth: 140,
          borderRadius: 4,
          padding: '8px 12px',
          fontSize: 12,
          fontWeight: 600,
          fontFamily: 'Inter, sans-serif',
          border: selected ? '2px solid #F39200' : '2px solid transparent',
          cursor: 'pointer',
          boxShadow: '0 1px 4px rgba(0,0,0,0.25)',
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          gap: 4,
        }}
      >
        <div style={{ opacity: 0.9 }}>
          <MilSymbol type={type} />
        </div>
        <div style={{ textAlign: 'center', lineHeight: 1.3 }}>{data.label}</div>
      </div>
      <Handle type="source" position={Position.Bottom} style={{ background: bg }} />
    </>
  )
}
