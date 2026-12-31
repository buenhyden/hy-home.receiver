import { FeedbackBanner, TextViewer } from "@buenhyden/design-system";
import { useEffect, useState } from "react";
import { fileOf } from "./links";
import type { Rendered } from "./markdown";
import { QUIET, RAW } from "./parts";
import type { Work } from "./render.worker";
import { plain } from "./words";

const PATIENCE_MS = 5_000;

/** A Markdown document made readable, or its text as it is if that fails. */
export function Reader({
  text,
  path,
  root,
  follow,
  ready,
}: Work & {
  /** Gets the address of each link that a person uses. Nothing else follows one. */
  follow: (href: string) => void;
  /** Told once, when there is something to read. `null`: the raw text, where all signs are seen. */
  ready: (hidden: boolean | null) => void;
}) {
  const [made, setMade] = useState<Rendered | null | undefined>();
  useEffect(() => {
    const worker = new Worker(new URL("./render.worker.ts", import.meta.url), {
      type: "module",
    });
    const end = (result: Rendered | null) => {
      clearTimeout(timer);
      worker.terminate();
      setMade(result);
    };
    const timer = setTimeout(() => {
      end(null);
    }, PATIENCE_MS);
    worker.onmessage = ({ data }: MessageEvent<Rendered | null>) => {
      // A text of HTML alone leaves nothing, which would look like an empty document.
      end(data === null || data.html.trim() === "" ? null : data);
    };
    worker.onerror = () => {
      end(null);
    };
    const work: Work = { text, path, root };
    worker.postMessage(work);
    return () => {
      clearTimeout(timer);
      worker.terminate();
    };
  }, [text, path, root]);
  useEffect(() => {
    // A sign can also be written as `&#x200B;`, which only the finished text shows.
    if (made !== undefined)
      ready(made === null ? null : plain(made.html) !== made.html);
  }, [made, ready]);

  if (made === undefined)
    return <output className={QUIET}>글을 준비하고 있습니다.</output>;
  if (made === null)
    return (
      <>
        <FeedbackBanner
          tone="info"
          statusLabel="안내"
          title="보기 좋게 바꾸지 못해 원문을 보여 줍니다"
        />
        <pre className={RAW}>{plain(text)}</pre>
      </>
    );
  return (
    // Every link in it, those of the contents too, is a real link that the keyboard reaches.
    // oxlint-disable-next-line jsx-a11y/click-events-have-key-events, jsx-a11y/no-static-element-interactions
    <div
      className="flex flex-col gap-4"
      onClick={(event) => {
        const link = (event.target as Element).closest("a");
        if (!link) return;
        event.preventDefault();
        follow(link.getAttribute("href") ?? "");
      }}
    >
      {made.matter !== null && (
        <details className={QUIET}>
          <summary className="min-h-11 cursor-pointer py-3">문서 정보</summary>
          <pre className={RAW}>{plain(made.matter)}</pre>
        </details>
      )}
      <TextViewer
        html={made.html}
        sections={made.sections}
        labels={{
          contents: "차례",
          expandContents: (total) => `${total}개 모두 보기`,
          collapseContents: "접기",
          companion: "이 글의 차례",
        }}
        toolbarProps={{
          sizeGroupLabel: "글자 크기",
          sizeLabels: { sm: "작게", md: "보통", lg: "크게", xl: "아주 크게" },
          copyUrl: root === null ? path : fileOf(root, path),
          copyLabel: root === null ? "경로 복사" : "GitHub 주소 복사",
          copiedLabel: "복사됨",
          copyFailedLabel: "복사하지 못함",
        }}
        proseProps={{
          // The styles of the design system expect the title of a text above it.
          className:
            "[&>h1]:font-heading [&>h1]:text-3xl [&>h1]:font-semibold [&>h1]:text-ink",
          copyLabel: "복사",
          copiedLabel: "복사됨",
          copyFailedLabel: "복사하지 못함",
          codeLabels: {
            wrapLabel: "줄 바꿈",
            showAllLabel: "{count}줄 모두 보기",
            showLessLabel: "접기",
          },
        }}
      />
    </div>
  );
}
