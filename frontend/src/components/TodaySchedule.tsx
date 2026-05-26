import { Task } from "../api/client";

type Props = {
  tasks: Task[];
  onDone: (taskId: number) => void;
};

export default function TodaySchedule({ tasks, onDone }: Props) {
  if (!tasks.length) {
    return (
      <section className="panel">
        <h2>План на сегодня</h2>
        <p className="muted">Пока задач нет. Напиши боту, как ты себя чувствуешь, и он предложит мягкий шаг.</p>
      </section>
    );
  }

  return (
    <section className="panel">
      <h2>План на сегодня</h2>
      <div className="task-list">
        {tasks.map((task) => (
          <article className="task-row" key={task.id}>
            <div>
              <span>{new Date(task.scheduled_at).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}</span>
              <strong>{task.title}</strong>
              <p>{task.description}</p>
            </div>
            {task.status === "done" ? (
              <span className="done-pill">Done</span>
            ) : (
              <button onClick={() => onDone(task.id)}>Done</button>
            )}
          </article>
        ))}
      </div>
    </section>
  );
}
