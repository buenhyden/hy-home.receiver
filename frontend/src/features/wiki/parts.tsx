import { ActionButton, FeedbackBanner } from "@buenhyden/design-system";
import type { Spot } from "./DocumentView";
import { inSettings, refused } from "./words";

export const CARD =
  "flex flex-col gap-3 rounded-xl border border-rim bg-surface p-4";
export const QUIET = "text-sm text-ink-secondary";
export const RAW =
  "rounded-lg border border-rim bg-canvas-subtle p-3 font-mono text-sm wrap-anywhere whitespace-pre-wrap text-ink";

/** Opens a passage beside the screen. `from` gets the focus back when it closes. */
export type OpenEvidence = (address: string, from: HTMLElement) => void;

/** Opens a document in the place of the search. `from` gets the focus back. */
export type OpenDocument = (spot: Spot, from: HTMLElement) => void;

export function Refused({
  title,
  code,
  explain = refused,
  openSettings,
}: {
  title: string;
  code: string;
  explain?: (code: string) => string;
  openSettings: () => void;
}) {
  return (
    <FeedbackBanner
      tone="danger"
      statusLabel="오류"
      title={title}
      description={`${explain(code)} (${code})`}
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
