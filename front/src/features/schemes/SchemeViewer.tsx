import { useState, useCallback } from 'react'
import { useQuery } from '@tanstack/react-query'
import ReactFlow, {
  Background,
  Controls,
  MiniMap,
  Node,
  Edge,
  NodeMouseHandler,
} from 'reactflow'
import 'reactflow/dist/style.css'
import { getScheme } from './schemesApi'
import { CustomNode } from './CustomNode'
import { NodePanel } from './NodePanel'
import { NodeData, Scheme } from '../../shared/types'
import { PageSpinner } from '../../shared/components/ui/Spinner'

const nodeTypes = { custom: CustomNode }

interface Props { schemeId: number }

const buildNodes = (scheme: Scheme): Node[] =>
  scheme.nodes_data.nodes.map((n) => ({
    id: n.id,
    position: { x: n.x, y: n.y },
    data: { label: n.label, type: n.type, description: n.description, color: n.color },
    type: 'custom',
  }))

const buildEdges = (scheme: Scheme): Edge[] =>
  scheme.nodes_data.edges.map((e) => ({
    id: e.id,
    source: e.source,
    target: e.target,
    label: e.label ?? undefined,
    style: { stroke: '#4D4634', strokeWidth: 2 },
    labelStyle: { fontSize: 11, fill: '#5C5A52' },
  }))

const FlowCanvas = ({ scheme }: { scheme: Scheme }) => {
  const [selectedNode, setSelectedNode] = useState<NodeData | null>(null)

  const onNodeClick: NodeMouseHandler = useCallback((_, node) => {
    setSelectedNode(node.data as NodeData)
  }, [])

  return (
    <div className="flex" style={{ height: 'calc(100% - 40px)' }}>
      <div className="flex-1 relative" style={{ background: '#F7F6F2' }}>
        <ReactFlow
          defaultNodes={buildNodes(scheme)}
          defaultEdges={buildEdges(scheme)}
          onNodeClick={onNodeClick}
          nodeTypes={nodeTypes}
          fitView
          fitViewOptions={{ padding: 0.2 }}
          proOptions={{ hideAttribution: true }}
        >
          <Background color="rgba(77,70,52,0.05)" gap={20} />
          <Controls />
          <MiniMap nodeColor={(n) => n.data?.color || '#4D4634'} />
        </ReactFlow>
      </div>

      {selectedNode && (
        <NodePanel node={selectedNode} onClose={() => setSelectedNode(null)} />
      )}
    </div>
  )
}

export const SchemeViewer = ({ schemeId }: Props) => {
  const { data: scheme, isLoading } = useQuery({
    queryKey: ['scheme', schemeId],
    queryFn: () => getScheme(schemeId),
  })

  if (isLoading) return <PageSpinner />
  if (!scheme) return null

  return (
    <div className="border border-border rounded overflow-hidden" style={{ height: 560 }}>
      <div className="bg-bg-muted px-4 py-2 border-b border-border flex items-center gap-2">
        <span className="font-semibold text-text-primary text-sm">{scheme.title}</span>
        {scheme.description && (
          <span className="text-text-muted text-xs">— {scheme.description}</span>
        )}
      </div>
      <FlowCanvas key={schemeId} scheme={scheme} />
    </div>
  )
}
