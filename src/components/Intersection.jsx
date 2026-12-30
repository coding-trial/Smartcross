const lights = {
  north: { x: 135, y: 135, label: "N" },
  east: { x: 265, y: 135, label: "E" },
  south: { x: 265, y: 265, label: "S" },
  west: { x: 135, y: 265, label: "W" },
};

export default function Intersection({ signals }) {
  return (
    <svg viewBox="0 0 400 400" width="400">
      <rect width="400" height="400" fill="#7cb376" />
      <rect x="150" width="100" height="400" fill="#555" />
      <rect y="150" width="400" height="100" fill="#555" />

      {Object.entries(lights).map(([direction, { x, y, label }]) => (
        <g key={direction}>
          <circle cx={x} cy={y} r="12" fill={signals[direction]} />
          <text x={x} y={y + 28} textAnchor="middle">{label}</text>
        </g>
      ))}
    </svg>
  );
}