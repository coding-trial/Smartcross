import Intersection from "./components/Intersection";

export default function App() {
  const signals = { north: "red", east: "green", south: "red", west: "red" };

  return (
    <main>
      <h1>SmartCross</h1>
      <Intersection signals={signals} />
    </main>
  );
}