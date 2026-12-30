import { order, fixedNext } from "../algorithms/fixedTime";
import { adaptiveNext } from "../algorithms/adaptiveControl";

const rates = { north: 0.15, east: 0.3, south: 0.1, west: 0.1 };
const zero = { north: 0, east: 0, south: 0, west: 0 };

export const initialState = {
  direction: "north", color: "green", left: 8,
  queues: zero, waited: zero, cleared: 0, totalWait: 0,
};

export function randomArrivals() {
  return order.filter((d) => Math.random() < rates[d]);
}

export function tick(state, arrivals, mode) {
  let { direction, color, left, cleared, totalWait } = state;
  const queues = { ...state.queues };
  const waited = { ...state.waited };
  arrivals.forEach((d) => queues[d]++);

  if (color === "green" && queues[direction] > 0) {
    queues[direction]--;
    cleared++;
  }

  order.forEach((d) => {
    totalWait += queues[d];
    const served = d === direction && color === "green";
    waited[d] = served || queues[d] === 0 ? 0 : waited[d] + 1;
  });

  left--;
  if (left === 0) {
    if (color === "green") {
      color = "yellow";
      left = 3;
    } else if (color === "yellow") {
      color = "red"; // all-red clearance
      left = 2;
    } else {
      const next = mode === "adaptive"
        ? adaptiveNext(direction, queues, waited)
        : fixedNext(direction);
      direction = next.direction;
      left = next.seconds;
      color = "green";
    }
  }
  return { direction, color, left, queues, waited, cleared, totalWait };
}