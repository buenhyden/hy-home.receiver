import { ActionButton, FeedbackBanner } from "@buenhyden/design-system";
import { inSettings, refused } from "./words";

export const CARD =
  "flex flex-col gap-3 rounded-xl border border-rim bg-surface p-4";
export const QUIET = "text-sm text-ink-secondary";

/** Opens a passage beside the screen. `from` gets the focus back when it closes. */
export type OpenEvidence = (address: string, from: HTMLElement) => void;

export function Refused({
  title,
  code,
  openSettings,
}: {
  title: string;
  code: string;
  openSettings: () => void;
}) {
  return (
    <FeedbackBanner
      tone="danger"
      statusLabel="오류"
      title={title}
      description={`${refused(code)} (${code})`}
      action={
        inSettings(code) && (
          <ActionButton variant="secondary" size="lg" onClick={openSettings}>
            설정 열기
          </ActionButton>
        )
      }
    />
  );
}

export function EvidenceButton({
  address,
  open,
  children,
}: {
  address: string;
  open: OpenEvidence;
  children: React.ReactNode;
}) {
  return (
    <ActionButton
      variant="secondary"
      size="lg"
      wrap
      className="self-start text-start wrap-anywhere"
      onClick={({ currentTarget }) => {
        open(address, currentTarget);
      }}
    >
      {children}
    </ActionButton>
  );
}
