import React, { useEffect, useState } from 'react'
import ReactFlow, { type Node, type Edge, Background, Controls, MiniMap } from 'reactflow'
import 'reactflow/dist/style.css'
import { getGraph } from '../services/api'

interface GraphData {
  node_count: number
  edge_count: number
  graph: {
    nodes: [string, Record<string, unknown>][]
    edges: { source: string; target: string; transformation_name?: string; confidence?: number }[]
  }
}

export const Graph: React.FC = () => {
  const [nodes, setNodes] = useState<Node[]>([])
  const [edges, setEdges] = useState<Edge[]>([])
  const [loading, setLoading] = useState(true)
  const [info, setInfo] = useState({ node_count: 0, edge_count: 0 })

  useEffect(() => {
    getGraph()
      .then((data: GraphData) => {
        setInfo({ node_count: data.node_count, edge_count: data.edge_count })

        const flowNodes: Node[] = (data.graph.nodes || []).map(
          ([id]: [string, Record<string, unknown>], i: number) => ({
            id,
            position: { x: (i % 10) * 160, y: Math.floor(i / 10) * 110 },
            data: { label: id.length > 12 ? id.slice(0, 12) + '…' : id },
            type: 'default',
          })
        )

        const flowEdges: Edge[] = (data.graph.edges || []).map(
          (
            e: { source: string; target: string; transformation_name?: string; confidence?: number },
            i: number
          ) => ({
            id: `${e.source}-${e.target}-${i}`,
            source: e.source,
            target: e.target,
            label: (e.transformation_name ?? '').slice(0, 10),
            animated: (e.confidence ?? 0) > 0.7,
          })
        )

        setNodes(flowNodes)
        setEdges(flowEdges)
      })
      .catch(console.error)
      .finally(() => setLoading(false))
  }, [])

  if (loading) return <p className="text-gray-500">Loading graph...</p>

  return (
    <div>
      <h1 className="text-3xl font-bold text-gray-900 mb-2">Evolution Graph</h1>
      <p className="text-gray-600 mb-6">
        Visualize transformation paths ({info.node_count} nodes, {info.edge_count} edges)
      </p>

      {nodes.length === 0 ? (
        <div className="bg-white rounded-xl shadow-sm border p-12 text-center text-gray-400">
          No transformation graph data yet. Lemmatize some words to populate the graph.
        </div>
      ) : (
        <div className="bg-white rounded-xl shadow-sm border" style={{ height: '600px' }}>
          <ReactFlow nodes={nodes} edges={edges} fitView>
            <Background />
            <Controls />
            <MiniMap />
          </ReactFlow>
        </div>
      )}
    </div>
  )
}
