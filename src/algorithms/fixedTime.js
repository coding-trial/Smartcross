const order = ["north", "east", "south", "west"];

// Short durations so you can watch it; change them later
export const phases = order.flatMap((direction) => [
  { direction, color: "green", seconds: 8 },
  { direction, color: "yellow", seconds: 3 },
  { direction: null, color: "red", seconds: 2 }, // all-red
]);

export function getSignals(phase) {
  const signals = { north: "red", east: "red", south: "red", west: "red" };
  if (phase.direction) signals[phase.direction] = phase.color;
  return signals;
}