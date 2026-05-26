export type HomeData = {
  user: { id: number; telegram_id: number; name: string; hrf_balance: number };
  profile: {
    energy_level: number;
    stress_level: number;
    mood_level: number;
    goals: string[];
    main_triggers: string[];
  };
  tasks: Task[];
  latest_checkin: {
    id: number;
    status: string;
    created_at: string;
    completed_at: string | null;
    result: {
      energy_level?: number;
      stress_level?: number;
      mood_level?: number;
      sleep_quality?: string;
      body_tension?: string;
      main_pressure?: string;
      burnout_risk?: "low" | "medium" | "high";
      recommended_protocol?: string;
    };
  } | null;
  progress: number;
  earned_today: number;
};

export type Task = {
  id: number;
  title: string;
  description: string;
  task_type: string;
  status: "pending" | "done" | "skipped";
  scheduled_at: string;
  hrf_reward: number;
};

const apiBase = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

function telegramInitData() {
  return window.Telegram?.WebApp?.initData ?? "";
}

export async function api<T>(path: string, options: RequestInit = {}): Promise<T> {
  const response = await fetch(`${apiBase}${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      "X-Telegram-Init-Data": telegramInitData(),
      ...(options.headers ?? {}),
    },
  });
  if (!response.ok) {
    throw new Error(`API ${response.status}: ${await response.text()}`);
  }
  return response.json();
}

export const getHome = () => api<HomeData>("/api/webapp/home");
export const markTaskDone = (taskId: number) => api<Task>(`/api/tasks/${taskId}/done`, { method: "POST" });
