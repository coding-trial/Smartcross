const approaches = {
  north: { light: [265, 135], car: (i) => [218, 133 - i * 17], count: [280, 30] },
  east: { light: [265, 265], car: (i) => [253 + i * 17, 218], count: [370, 285] },
  south: { light: [135, 265], car: (i) => [168, 253 + i * 17], count: [120, 380] },
  west: { light: [135, 135], car: (i) => [133 - i * 17, 168], count: [30, 120] },
};

export default function Intersection({ signals, queues, emergency }) {
  return (
    <svg viewBox="0 0 400 400" width="400">
      <rect width="400" height="400" fill="#7cb376" />
      <rect x="150" width="100" height="400" fill="#555" />
      <rect y="150" width="400" height="100" fill="#555" />

      {Object.entries(approaches).map(([d, { light, car, count }]) => (
        <g key={d}>
          {Array.from({ length: Math.min(queues[d], 8) }, (_, i) => {
            const [x, y] = car(i);
            return <rect key={i} x={x} y={y} width="14" height="14" rx="3" fill="#4da3ff" />;
          })}
          {emergency?.direction === d && (
            <g transform={`translate(${car(0)[0]}, ${car(0)[1]})`}>
              <rect x="-3" y="-3" width="20" height="20" rx="4" fill="white" stroke="red" strokeWidth="2" />
              <text x="7" y="12" textAnchor="middle" fontSize="13" fill="red">
                {emergency.type === "ambulance" ? "A" : "F"}
              </text>
            </g>
          )}
          <circle cx={light[0]} cy={light[1]} r="12" fill={signals[d]} />
          <text x={count[0]} y={count[1]} textAnchor="middle">
            {d[0].toUpperCase()}: {queues[d]}
          </text>
        </g>
      ))}
    </svg>
  );
}