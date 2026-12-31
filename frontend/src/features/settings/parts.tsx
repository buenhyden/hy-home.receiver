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
  children,
}: {
  id: string;
  title: string;
  children: React.ReactNode;
}) {
  return (
    <section aria-labelledby={id} className="space-y-4">
      <h2
        id={id}
        tabIndex={-1}
        className="font-heading text-lg font-semibold text-ink"
      >
        {title}
      </h2>
      {children}
    </section>
  );
}
