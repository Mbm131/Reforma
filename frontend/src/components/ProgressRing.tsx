type Props = {
  value: number;
};

export default function ProgressRing({ value }: Props) {
  const radius = 34;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference - (value / 100) * circumference;
  return (
    <div className="ring-wrap" aria-label={`Progress ${value}%`}>
      <svg viewBox="0 0 86 86">
        <circle cx="43" cy="43" r={radius} className="ring-bg" />
        <circle
          cx="43"
          cy="43"
          r={radius}
          className="ring-value"
          strokeDasharray={circumference}
          strokeDashoffset={offset}
        />
      </svg>
      <strong>{value}%</strong>
    </div>
  );
}
