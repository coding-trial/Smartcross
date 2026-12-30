import { useEffect, useState } from "react";
import Intersection from "./components/Intersection";
import { phases, getSignals } from "./algorithms/fixedTime";
import { initialState, randomArrivals, tick } from "./simulation/trafficEngine";

export default function App() {
  const [sim, setSim] = useState(initialState);
  const [running, setRunning] = useState(false);

  useEffect(() => {
    if (!running) return;
    const timer = setInterval(() => {
      const arrivals = randomArrivals();
      setSim((s) => tick(s, arrivals));
    }, 1000);
    return () => clearInterval(timer);
  }, [running]);

  function addVehicle(d) {
    setSim((s) => ({ ...s, queues: { ...s.queues, [d]: s.queues[d] + 1 } }));
  }

  function reset() {
    setRunning(false);
    setSim(initialState);
  }

  const phase = phases[sim.index];

  return (
    <main>
      <h1>SmartCross</h1>
      <Intersection signals={getSignals(phase)} queues={sim.queues} />
      <p>
        {phase.direction ?? "all"} {phase.color}: {sim.left}s | Cleared: {sim.cleared}
      </p>
      <button onClick={() => setRunning(!running)}>
        {running ? "Pause" : "Start"}
      </button>
      <button onClick={reset}>Reset</button>
      <p>
        {Object.keys(sim.queues).map((d) => (
          <button key={d} onClick={() => addVehicle(d)}>Add {d}</button>
        ))}
      </p>
    </main>
  );
}