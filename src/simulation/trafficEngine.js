import { phases } from "../algorithms/fixedTime";

// Chance of a new vehicle each second (East is deliberately busier)
const rates = { north: 0.15, east: 0.3, south: 0.1, west: 0.1 };

export const initialState = {
  index: 0,
  left: phases[0].seconds,
  queues: { north: 0, east: 0, south: 0, west: 0 },
  cleared: 0,
};

export function randomArrivals() {
  return Object.keys(rates).filter((d) => Math.random() < rates[d]);
}

export function tick(state, arrivals) {
  const queues = { ...state.queues };
  let { index, left, cleared } = state;
  arrivals.forEach((d) => queues[d]++);

  const { direction, color } = phases[index];
  if (color === "green" && queues[direction] > 0) {
    queues[direction]--;
    cleared++;
  }

  left--;
  if (left === 0) {
    index = (index + 1) % phases.length;
    left = phases[index].seconds;
  }
  return { index, left, queues, cleared };
}