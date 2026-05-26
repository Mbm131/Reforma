import { HomeData } from "../api/client";

export default function RewardsPage({ data }: { data: HomeData }) {
  return (
    <>
      <header className="topbar">
        <strong>Rewards</strong>
      </header>
      <section className="reward-hero">
        <span>Health Re:Forma</span>
        <strong>{data.user.hrf_balance} HRF</strong>
        <p>HRF — внутренняя мотивационная валюта MVP, не криптовалюта.</p>
      </section>
      <section className="panel">
        <h2>Начисления</h2>
        <p className="muted">Дыхание +5, растяжка +5, прогулка +5, микро-CBT +10, весь день +15.</p>
      </section>
    </>
  );
}
