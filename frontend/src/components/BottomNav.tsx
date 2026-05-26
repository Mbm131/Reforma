type Tab = "home" | "profile" | "rewards" | "menu";

type Props = {
  active: Tab;
  onChange: (tab: Tab) => void;
};

const tabs: { id: Tab; label: string }[] = [
  { id: "home", label: "Home" },
  { id: "profile", label: "Profile" },
  { id: "rewards", label: "Rewards" },
  { id: "menu", label: "Menu" },
];

export default function BottomNav({ active, onChange }: Props) {
  return (
    <nav className="bottom-nav">
      {tabs.map((tab) => (
        <button className={active === tab.id ? "active" : ""} key={tab.id} onClick={() => onChange(tab.id)}>
          {tab.label}
        </button>
      ))}
    </nav>
  );
}
