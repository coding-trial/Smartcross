import { useEffect, useState } from "react";
import Intersection from "./components/Intersection";
import { getSignals } from "./algorithms/fixedTime";
import { initialState, randomArrivals, tick } from "./simulation/trafficEngine";

export default function App() {
  const [sim, setSim] = useState(initialState);
  const [running, setRunning] = useState(false);
  const [mode, setMode] = useState("fixed");

  useEffect(() => {
    if (!running) return;
    const timer = setInterval(() => {
      const arrivals = randomArrivals();
      setSim((s) => tick(s, arrivals, mode));
    }, 1000);
    return () => clearInterval(timer);
  }, [running, mode]);

  function addVehicle(d) {
    setSim((s) => ({ ...s, queues: { ...s.queues, [d]: s.queues[d] + 1 } }));
  }

  function reset() {
    setRunning(false);
    setSim(initialState);
  }

  function switchMode() {
    reset();
    setMode(mode === "fixed" ? "adaptive" : "fixed");
  }

  const waiting = Object.values(sim.queues).reduce((a, b) => a + b, 0);
  const total = sim.cleared + waiting;
  const avgWait = total ? (sim.totalWait / total).toFixed(1) : "0.0";

  return (
    <main>
      <h1>SmartCross</h1>
      <Intersection signals={getSignals(sim)} queues={sim.queues} />
      <p>
        {sim.direction} {sim.color}: {sim.left}s | Cleared: {sim.cleared} | Avg wait: {avgWait}s
      </p>
      <button onClick={() => setRunning(!running)}>
        {running ? "Pause" : "Start"}
      </button>
      <button onClick={reset}>Reset</button>
      <button onClick={switchMode}>Mode: {mode}</button>
      <p>
        {Object.keys(sim.queues).map((d) => (
          <button key={d} onClick={() => addVehicle(d)}>Add {d}</button>
        ))}
      </p>
    </main>
  );
}