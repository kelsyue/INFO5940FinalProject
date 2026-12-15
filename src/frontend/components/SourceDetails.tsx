import { Source } from "../contracts";
export function SourceDetails({ s, name }: { s: Source; name: string }) {
  return (
    <p className="source">
      <a
        data-testid={"source-" + name}
        href={s.url}
        target="_blank"
        rel="noreferrer"
      >
        {name} ↗
      </a>{" "}
      · {s.status} · checked {s.checked}
    </p>
  );
}
