import { useState } from "react";
import { Plan } from "../contracts";

export function AssistantRevision({ plan, ready, run }: { plan: Plan; ready?: boolean; run: (data: object) => void }) {
  const [day, setDay] = useState(1);
  const [text, setText] = useState("");
  return <section className="assistant-card assistant-revision" aria-labelledby="revision-assistant-title">
    <div className="assistant-card-heading"><div><span className="assistant-kicker">YOUR LOCAL AI TRIP ASSISTANT</span><h2 id="revision-assistant-title">Make this trip your own</h2></div><span className="assistant-status">{ready === undefined ? "Checking model" : ready ? "Local model ready" : "Local model offline"}</span></div>
    <p>Ask Qwen to make this day fuller or add a place already in this trip or the city catalog. Qwen can review up to 12 places per lookup. Name the place or select it directly in trip details.</p>
    <form onSubmit={(e) => { e.preventDefault(); if (text.trim()) run({ day, text: text.trim() }); }}>
      <label>Day to revise<select aria-label="Day to revise with Qwen" value={day} onChange={(e) => setDay(Number(e.target.value))}>{plan.days.map((d, i) => <option key={d.date} value={i + 1}>Day {i + 1} · {d.date}</option>)}</select></label>
      <label htmlFor="revision-assistant-request">What would you like to change?</label>
      <textarea id="revision-assistant-request" required maxLength={2000} value={text} onChange={(e) => setText(e.target.value)} placeholder="Make the afternoon fuller, keeping my existing stops." />
      <button className="primary" disabled={ready === false}>Ask Qwen to preview</button>
      <button type="button" onClick={() => run({ day, fill: true })}>Preview a fuller day using trip options</button>
    </form>
    <p className="assistant-note">Only a preview is created. Hours, budget and protected stops are checked; you decide whether to save. Use trip details for structured changes.</p>
  </section>;
}
