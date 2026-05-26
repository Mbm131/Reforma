import AvatarCard from "../components/AvatarCard";
import GoalsFactsCard from "../components/GoalsFactsCard";
import HrfBalance from "../components/HrfBalance";
import TodaySchedule from "../components/TodaySchedule";
import { HomeData } from "../api/client";
import CheckInCard from "../components/CheckInCard";

type Props = {
  data: HomeData;
  onDone: (taskId: number) => void;
};

export default function HomePage({ data, onDone }: Props) {
  return (
    <>
      <header className="topbar">
        <strong>Re:Forma</strong>
        <button aria-label="Menu">•••</button>
      </header>
      <AvatarCard name={data.user.name} progress={data.progress} energy={data.profile.energy_level} />
      <div className="metric-grid">
        <GoalsFactsCard label="Energy" fact={data.profile.energy_level} goal={7} tone="energy" />
        <GoalsFactsCard label="Stress" fact={data.profile.stress_level} goal={3} tone="stress" />
        <GoalsFactsCard label="Mood" fact={data.profile.mood_level} goal={7} tone="mood" />
      </div>
      <CheckInCard checkin={data.latest_checkin} />
      <HrfBalance balance={data.user.hrf_balance} earnedToday={data.earned_today} />
      <TodaySchedule tasks={data.tasks} onDone={onDone} />
    </>
  );
}
