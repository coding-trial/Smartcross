import { useEffect, useState } from "react";
import Intersection from "./components/Intersection";
import { phases, getSignals } from "./algorithms/fixedTime";

export default function App() {
  const [time, setTime] = useState({ index: 0, left: phases[0].seconds });
  const [running, setRunning] = useState(false);

  useEffect(() => {
    if (!running) return;
    const timer = setInterval(() => {
      setTime(({ index, left }) => {
        if (left > 1) return { index, left: left - 1 };
        const next = (index + 1) % phases.length;
        return { index: next, left: phases[next].seconds };
      });
    }, 1000);
    return () => clearInterval(timer);
  }, [running]);

  function reset() {
    setRunning(false);
    setTime({ index: 0, left: phases[0].seconds });
  }

  const phase = phases[time.index];

  return (
    <main>
      <h1>SmartCross</h1>
      <Intersection signals={getSignals(phase)} />
      <p>
        {phase.direction ?? "all"} {phase.color}: {time.left}s
      </p>
      <button onClick={() => setRunning(!running)}>
        {running ? "Pause" : "Start"}
      </button>
      <button onClick={reset}>Reset</button>
    </main>
  );
}