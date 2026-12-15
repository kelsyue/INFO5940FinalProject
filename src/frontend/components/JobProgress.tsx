export function JobProgress({
  state,
  cancel,
}: {
  state: string;
  cancel: () => void;
}) {
  return (
    <div role="status">
      {state && (
        <>
          Planning · {state}{" "}
          <button data-testid="job-cancel" onClick={cancel}>
            Cancel request
          </button>
        </>
      )}
    </div>
  );
}
