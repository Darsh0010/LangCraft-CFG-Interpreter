import './App.css'

export default function AstGraph({ ast }) {

  const nodes = []
  const edges = []

  let leafIndex = 0
  let nextId = 0
  let maxDepth = 0

  function visit(value, depth, parent = null, role = '') {

    const node = {
      id: nextId++,
      label: value.type || 'Node',
      details: [],
      role,
      depth,
      x: 0,
      y: 50 + depth * 110
    }

    nodes.push(node)

    maxDepth = Math.max(maxDepth, depth)

    if (parent !== null) {
      edges.push({
        from: parent,
        to: node.id
      })
    }

    const children = []

    Object.entries(value).forEach(([key, child]) => {

      if (key === 'type' || child === null) return

      if (Array.isArray(child)) {

        child.forEach((item, index) => {

          if (item && typeof item === 'object') {
            children.push(
              visit(
                item,
                depth + 1,
                node.id,
                `${key}[${index}]`
              )
            )
          }
        })

      } else if (typeof child === 'object') {

        children.push(
          visit(child, depth + 1, node.id, key)
        )

      } else {

        node.details.push(`${key}: ${child}`)
      }
    })

    if (children.length === 0) {

      node.x = 100 + leafIndex * 190

      leafIndex++

    } else {

      node.x =
        children.reduce((sum, child) => {
          return sum + child.x
        }, 0) / children.length
    }

    return node
  }

  if (!ast) {
    return <p>No AST generated yet.</p>
  }

  visit(ast, 0)

  if (nodes.length > 250) {
    return (
      <p>
        This program is too large for the graphical
        view. Use the detailed tree instead.
      </p>
    )
  }

  const width = Math.max(400, leafIndex * 190 + 40)
  const height = Math.max(220, maxDepth * 110 + 110)

  return (
    <div className="ast-graph">

      <svg width={width} height={height}>

        {edges.map((edge, index) => {

          const from = nodes[edge.from]
          const to = nodes[edge.to]

          return (
            <path
              key={index}
              d={`M ${from.x} ${from.y + 27}
                  L ${to.x} ${to.y - 27}`}
              stroke="#64748b"
              strokeWidth="2"
              fill="none"
            />
          )
        })}

        {nodes.map(node => (

          <g key={node.id}>

            <rect
              x={node.x - 80}
              y={node.y - 27}
              width="160"
              height="54"
              rx="10"
              fill="#1e293b"
              stroke="#5eead4"
              strokeWidth="1.5"
            />

            <text
              x={node.x}
              y={node.y - 5}
              fill="#5eead4"
              textAnchor="middle"
              fontSize="12"
              fontWeight="bold"
            >
              {node.label}
            </text>

            <text
              x={node.x}
              y={node.y + 14}
              fill="#cbd5e1"
              textAnchor="middle"
              fontSize="11"
            >
              {(node.details.join(' ') || node.role)
                .slice(0, 24)}
            </text>

            <title>
              {node.details.join(' ') || node.role}
            </title>

          </g>

        ))}

      </svg>

    </div>
  )
}