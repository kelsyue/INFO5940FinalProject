import { useEffect, useRef } from "react";
export function ConfirmationDialog({
  label,
  done,
}: {
  label: string;
  done: (yes: boolean) => void;
}) {
  const ref = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    const d = ref.current!,
      prev = document.activeElement as HTMLElement;
    d.showModal();
    d.querySelector("button")?.focus();
    return () => {
      d.close();
      prev?.focus();
    };
  }, []);
  return (
    <dialog
      ref={ref}
      aria-label={label}
      onCancel={(e) => {
        e.preventDefault();
        done(false);
      }}
    >
      <h2>{label}</h2>
      <button data-testid="dialog-cancel" onClick={() => done(false)}>
        Cancel
      </button>
      <button
        className="primary"
        data-testid="dialog-accept"
        onClick={() => done(true)}
      >
        Confirm
      </button>
    </dialog>
  );
}
