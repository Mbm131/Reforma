import { HomeData } from "../api/client";

export default function ProfilePage({ data }: { data: HomeData }) {
  return (
    <>
      <header className="topbar">
        <strong>Profile</strong>
      </header>
      <section className="panel">
        <h2>Карта состояния</h2>
        <div className="profile-bars">
          <label>
            Energy <span>{data.profile.energy_level}/10</span>
            <meter min={1} max={10} value={data.profile.energy_level} />
          </label>
          <label>
            Stress <span>{data.profile.stress_level}/10</span>
            <meter min={1} max={10} value={data.profile.stress_level} />
          </label>
          <label>
            Mood <span>{data.profile.mood_level}/10</span>
            <meter min={1} max={10} value={data.profile.mood_level} />
          </label>
        </div>
      </section>
      <section className="panel">
        <h2>Сигналы</h2>
        <p className="muted">{data.profile.main_triggers.join(", ") || "Пока собираем первые наблюдения."}</p>
      </section>
    </>
  );
}
