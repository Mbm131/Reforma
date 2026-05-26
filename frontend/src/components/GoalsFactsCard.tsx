type Props = {
  label: string;
  fact: number;
  goal: number;
  tone: "energy" | "stress" | "mood";
};

export default function GoalsFactsCard({ label, fact, goal, tone }: Props) {
  return (
    <article className={`metric-card ${tone}`}>
      <div>
        <span>{label}</span>
        <strong>{fact}/10</strong>
      </div>
      <p>Цель: {goal}/10</p>
    </article>
  );
}
