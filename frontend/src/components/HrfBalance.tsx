type Props = {
  balance: number;
  earnedToday: number;
};

export default function HrfBalance({ balance, earnedToday }: Props) {
  return (
    <section className="hrf-band">
      <div>
        <span>HRF balance</span>
        <strong>{balance}</strong>
      </div>
      <p>Сегодня +{earnedToday} HRF</p>
    </section>
  );
}
