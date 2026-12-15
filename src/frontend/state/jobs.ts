import { Api } from "../api";
import { Candidate } from "../contracts";
export class Selection {
  n = 0;
  next() {
    return ++this.n;
  }
  current(n: number) {
    return n === this.n;
  }
}
export async function poll(
  api: Api,
  id: string,
  live: () => boolean,
  status: (s: string) => void,
) {
  const end = performance.now() + 151000;
  while (live() && performance.now() < end) {
    const r = await api<{ state: string; result?: Candidate }>("jobs/" + id);
    if (!live()) return;
    if (r.state === "succeeded") return r.result;
    if (!["queued", "running"].includes(r.state))
      throw Error("Request " + r.state + ". Check fields and retry.");
    status(r.state);
    await new Promise((resolve) => setTimeout(resolve, 700));
  }
  if (live()) throw Error("Time limit reached. Retry manually.");
}
