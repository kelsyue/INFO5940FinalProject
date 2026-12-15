import { useEffect, useState } from "react";
import { client } from "../api";
export function Skyline() {
  return (
    <svg viewBox="0 0 500 210" aria-hidden="true" className="sky">
      <circle cx="337" cy="87" r="65" fill="#ffba73" />
      <path fill="#b34840" d="M0 140Q80 70 180 140T380 130T520 120V210H0" />
      <path
        fill="#692734"
        d="M0 160H54V98H78V138H98V80H105V62H115L120 19L125 62H135V80H142V159H175V110H201V146H232V129H253V157H295V105H324V152H352V140H369Q376 102 398 98V80H405V98Q430 105 435 140H449V158H500V210H0"
      />
      <path
        fill="none"
        stroke="#f8d5ae"
        strokeWidth="4"
        strokeDasharray="5 7"
        d="M0 184Q160 108 227 167T498 172"
      />
      <g fill="#fff1d4">
        {[70, 120, 190, 308, 400].map((x) => (
          <circle key={x} cx={x} cy="164" r="4" />
        ))}
      </g>
    </svg>
  );
}
export function SessionGate({ open }: { open: (s: string) => void }) {
  const [error, set] = useState("");
  useEffect(() => {
    const params = new URLSearchParams(window.location.hash.slice(1));
    const code = params.get("launch");
    if (window.location.hash) {
      window.history.replaceState(null, "", window.location.pathname + window.location.search);
    }
    const api = client("", () => {});
    const request = code
      ? api<{ csrf: string }>("session/bootstrap", "POST", { code })
      : api<{ csrf: string }>("session");
    request
      .then((session) => open(session.csrf))
      .catch(() => set("Open BigRedRoutes from its launcher to start a session."));
  }, []);
  return (
    <main className="gate">
      <section className="poster">
        <b>BigRedRoutes</b>
        <h1>
          From Ithaca,
          <br />
          with a plan.
        </h1>
        <p>New York City &nbsp; / &nbsp; Washington, DC</p>
        <Skyline />
      </section>
      <section className="login">
        <small>Private workspace</small>
        <h2>Welcome back</h2>
        <p>Opening your private workspace…</p>
        <p role="alert">{error}</p>
      </section>
    </main>
  );
}
