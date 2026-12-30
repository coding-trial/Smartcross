export const order = ["north", "east", "south", "west"];

export function fixedNext(current) {
  const direction = order[(order.indexOf(current) + 1) % order.length];
  return { direction, seconds: 8 };
}

export function getSignals({ direction, color }) {
  const signals = { north: "red", east: "red", south: "red", west: "red" };
  signals[direction] = color;
  return signals;
}