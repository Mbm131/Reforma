import { HomeData } from "../api/client";

const sleepLabels: Record<string, string> = {
  good: "нормальный",
  bad: "плохой",
  very_bad: "почти не спал",
};

const riskLabels: Record<string, string> = {
  low: "мягкий режим",
  medium: "восстановление",
  high: "бережный режим",
};

export default function CheckInCard({ checkin }: { checkin: HomeData["latest_checkin"] }) {
  if (!checkin || !checkin.result || Object.keys(checkin.result).length === 0) {
    return (
      <section className="panel checkin-card">
        <h2>Check-in</h2>
        <p className="muted">Последней оценки пока нет. Запусти /checkin в боте, чтобы точнее собрать состояние.</p>
      </section>
    );
  }

  const result = checkin.result;
  return (
    <section className="panel checkin-card">
      <div className="section-head">
        <h2>Последний check-in</h2>
        <span>{riskLabels[result.burnout_risk ?? "low"]}</span>
      </div>
      <div className="checkin-grid">
        <div>
          <span>Energy</span>
          <strong>{result.energy_level ?? "-"}/10</strong>
        </div>
        <div>
          <span>Stress</span>
          <strong>{result.stress_level ?? "-"}/10</strong>
        </div>
        <div>
          <span>Sleep</span>
          <strong>{sleepLabels[result.sleep_quality ?? ""] ?? "-"}</strong>
        </div>
      </div>
    </section>
  );
}
