import {
  ActionButton,
  FeedbackBanner,
  FieldInput,
} from "@buenhyden/design-system";
import { useState } from "react";
import {
  type AppState,
  codeOf,
  deleteToken,
  saveToken,
  type TokenKind,
} from "../../lib/app";
import { explain, nameOf } from "../../lib/words";
import { type Question, Section } from "./parts";

const KINDS: TokenKind[] = ["read", "ack", "signal", "wiki", "wiki_send"];

interface Shared {
  state: AppState;
  refresh: () => Promise<void>;
  wrong: (setting: string) => string | undefined;
  ask: (question: Question) => void;
  focus: (id: string) => void;
}

/** They go to the store of Windows at once and never come back to the window. */
export function Tokens(shared: Shared) {
  return (
    <Section id="tokens" title="토큰">
      <p className="text-sm text-ink-secondary">
        위의 저장과 상관없이 바로 적용됩니다. Windows 자격 증명 저장소에 두며,
        넣은 토큰은 다시 보이지 않습니다. 토큰은 공백 없는 영문, 숫자, 기호
        16자에서 512자입니다.
      </p>
      {KINDS.map((kind) => (
        <TokenField key={kind} kind={kind} {...shared} />
      ))}
    </Section>
  );
}

function TokenField({
  kind,
  state,
  refresh,
  wrong,
  ask,
  focus,
}: Shared & { kind: TokenKind }) {
  const [token, setToken] = useState("");
  const [refused, setRefused] = useState<string | null>(null);
  const id = `${kind}_token`;
  const name = nameOf(id);
  const there = state.tokens[kind];
  const run = async (action: Promise<void>) => {
    const code = await action.then(() => null, codeOf);
    // What was typed meanwhile stays.
    if (code === null) setToken((now) => (now === token ? "" : now));
    setRefused(code);
    await refresh();
  };
  return (
    <form
      noValidate
      className="space-y-3"
      onSubmit={(event) => {
        event.preventDefault();
        void run(saveToken(kind, token));
      }}
    >
      <div className="flex flex-wrap items-end gap-3">
        <FieldInput
          id={id}
          type="password"
          label={name}
          hint={
            there === "set"
              ? "설정됨"
              : there === "missing"
                ? "없음"
                : explain(there)
          }
          error={token === "" ? wrong(id) : undefined}
          value={token}
          autoComplete="off"
          fieldClassName="min-w-0 flex-1"
          className="md:min-h-11"
          onChange={({ target }) => {
            setToken(target.value);
          }}
        />
        <ActionButton
          type="submit"
          variant="secondary"
          size="lg"
          aria-label={`${name} ${there === "set" ? "바꾸기" : "넣기"}`}
        >
          {there === "set" ? "바꾸기" : "넣기"}
        </ActionButton>
        {there !== "missing" && (
          <ActionButton
            variant="secondary"
            size="lg"
            aria-label={`${name} 지우기`}
            onClick={() => {
              ask({
                title: `${name}을 지울까요?`,
                text: "지우면 되돌릴 수 없습니다. 다시 쓰려면 토큰을 새로 넣어야 합니다.",
                yes: "지우기",
                act: () => {
                  void run(deleteToken(kind));
                  focus(id);
                },
              });
            }}
          >
            지우기
          </ActionButton>
        )}
      </div>
      {refused !== null && (
        <FeedbackBanner
          tone="danger"
          statusLabel="오류"
          title="토큰을 바꾸지 못했습니다"
          description={explain(refused)}
        />
      )}
    </form>
  );
}
