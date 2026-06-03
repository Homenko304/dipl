export interface User {
  id: number
  email: string
  role: 'student' | 'teacher' | 'admin'
}

export interface Topic {
  id: number
  title: string
  description: string | null
  category: string | null
  cover_image_url: string | null
  created_by_id: number | null
  created_at: string
  status: 'pending' | 'approved' | 'rejected'
  rejection_reason: string | null
}

export interface SchemeShort {
  id: number
  title: string
  description: string | null
  created_at: string
}

export interface Attachment {
  id: number
  topic_id: number
  file_url: string
  file_name: string
  file_type: string
  created_at: string
}

export interface Presentation {
  id: number
  topic_id: number
  title: string
  file_url: string
  file_name: string
  file_type: string
  created_at: string
}

export interface TopicDetail extends Topic {
  schemes: SchemeShort[]
  terms_count: number
  attachments: Attachment[]
  presentations: Presentation[]
}

export type NodeSymbolType =
  // Legacy basic types
  | 'unit' | 'position' | 'action' | 'area'
  // Military unit types (140 наказ / NATO APP-6)
  | 'infantry' | 'mechanized' | 'armor' | 'artillery'
  | 'air_defense' | 'engineering' | 'medical' | 'command_post'
  | 'logistics' | 'reconnaissance' | 'observation_post'
  // Tactical markers
  | 'checkpoint' | 'fire_position' | 'minefield'
  | 'obstacle' | 'strongpoint' | 'assembly_area'
  // Weapon markers
  | 'mortar' | 'machine_gun' | 'antitank' | 'sniper'

export interface NodeData {
  id: string
  x: number
  y: number
  label: string
  type: NodeSymbolType
  description: string | null
  color: string | null
}

export interface EdgeData {
  id: string
  source: string
  target: string
  label: string | null
}

export interface Scheme {
  id: number
  topic_id: number
  title: string
  description: string | null
  nodes_data: { nodes: NodeData[]; edges: EdgeData[] }
  created_at: string
}

export interface Term {
  id: number
  title: string
  definition: string
  topic_id: number | null
  created_at: string
}
