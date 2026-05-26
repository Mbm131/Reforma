export default function MenuPage() {
  return (
    <>
      <header className="topbar">
        <strong>Menu</strong>
      </header>
      <section className="panel menu-list">
        <a href="/privacy">Privacy Policy</a>
        <span>Re:Forma MVP</span>
        <p className="muted">
          Практики и напоминания в приложении являются wellness-поддержкой и не заменяют консультацию специалиста.
        </p>
      </section>
    </>
  );
}
