import ProgressRing from "./ProgressRing";

type Props = {
  name: string;
  progress: number;
  energy: number;
};

export default function AvatarCard({ name, progress, energy }: Props) {
  const initial = name.trim().slice(0, 1).toUpperCase() || "R";
  return (
    <section className="avatar-card">
      <div className="avatar">{initial}</div>
      <div className="avatar-copy">
        <p className="eyebrow">Сегодня</p>
        <h1>{name}, мягкий режим включён</h1>
        <p>Energy {energy}/10. Двигаемся маленькими шагами.</p>
      </div>
      <ProgressRing value={progress} />
    </section>
  );
}
