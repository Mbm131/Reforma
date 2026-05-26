import { useEffect, useState } from "react";

import BottomNav from "./components/BottomNav";
import { getHome, HomeData, markTaskDone } from "./api/client";
import HomePage from "./pages/HomePage";
import MenuPage from "./pages/MenuPage";
import ProfilePage from "./pages/ProfilePage";
import RewardsPage from "./pages/RewardsPage";

type Tab = "home" | "profile" | "rewards" | "menu";

export default function App() {
  const [tab, setTab] = useState<Tab>("home");
  const [data, setData] = useState<HomeData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  async function refresh() {
    try {
      setError("");
      setData(await getHome());
    } catch (err) {
      setError(err instanceof Error ? err.message : "Не удалось загрузить данные");
    } finally {
      setLoading(false);
    }
  }

  async function onDone(taskId: number) {
    await markTaskDone(taskId);
    window.Telegram?.WebApp?.HapticFeedback?.impactOccurred("light");
    await refresh();
  }

  useEffect(() => {
    refresh();
  }, []);

  if (loading) return <main className="app-shell center">Re:Forma</main>;
  if (error) return <main className="app-shell center error">{error}</main>;
  if (!data) return null;

  return (
    <main className="app-shell">
      {tab === "home" && <HomePage data={data} onDone={onDone} />}
      {tab === "profile" && <ProfilePage data={data} />}
      {tab === "rewards" && <RewardsPage data={data} />}
      {tab === "menu" && <MenuPage />}
      <BottomNav active={tab} onChange={setTab} />
    </main>
  );
}
