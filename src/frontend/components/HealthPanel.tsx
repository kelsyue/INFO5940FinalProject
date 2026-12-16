export type Health = {
  model: boolean;
  protected: boolean;
  feed: boolean;
  backup: boolean;
  alerts: string[];
  queue: number;
  reset: string;
};
export function HealthPanel({
  h,
  refresh,
}: {
  h?: Health;
  refresh: () => void;
}) {
  return (
    <details>
      <summary data-testid="health-toggle">
        System · {h?.protected ? "Protected" : "Checking"}
      </summary>
      <p>
        Service {h ? "online" : "checking"} · AI assistant{" "}
        {h?.model ? "ready" : "unavailable"} · TCAT{" "}
        {h?.feed ? "imported" : "unavailable"} · Backup{" "}
        {h?.backup ? "pending" : "no warning"} · Requests in progress {h?.queue}
      </p>
      {h?.alerts.map((a) => (
        <p key={a}>{a}</p>
      ))}
      <button data-testid="health-refresh" onClick={refresh}>
        Refresh status
      </button>
    </details>
  );
}
