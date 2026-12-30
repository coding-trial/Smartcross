import { order } from "./fixedTime";

export function adaptiveNext(current, queues, waited) {
  // priority = vehicles waiting + 0.5 × seconds waited
  const score = (d) => queues[d] + 0.5 * waited[d];
  const start = order.indexOf(current);
  const others = [1, 2, 3].map((i) => order[(start + i) % 4]);
  const direction = others.reduce((best, d) => (score(d) > score(best) ? d : best));
  const seconds = Math.min(20, Math.max(5, queues[direction] + 3));
  return { direction, seconds };
}