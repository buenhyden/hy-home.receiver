/** A question before something that cannot be taken back. */
export interface Question {
  title: string;
  text: string;
  yes: string;
  act: () => void;
}

export function Section({
  id,
  title,
  hint,
  error,
  children,
}: {
  id: string;
  title: string;
  hint?: string;
  /** What is wrong with the section as a whole. */
  error?: string | undefined;
  children: React.ReactNode;
}) {
  return (
    <section aria-labelledby={id} className="space-y-4">
      <h2
        id={id}
        tabIndex={-1}
        aria-describedby={error && `${id}-error`}
        className="font-heading text-lg font-semibold text-ink"
      >
        {title}
      </h2>
      {hint && <p className="text-sm text-ink-secondary">{hint}</p>}
      {error && (
        <p id={`${id}-error`} className="text-sm text-danger">
          {error}
        </p>
      )}
      {children}
    </section>
  );
}
