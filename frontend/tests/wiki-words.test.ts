import { expect, test } from "vitest";
import {
  answerNotice,
  dollars,
  leaving,
  moment,
  NAMES,
  plain,
  plainLine,
  searchNotices,
} from "../src/features/wiki/words";
import type { Answer, Found } from "../src/lib/wiki";

const found: Found = {
  status: "FOUND",
  meaning: "USED",
  complete: true,
  results: [],
  gaps: [],
  sources: [{ source: "s", repository: "a/b" }],
  knowledge: { meaning: "USED", complete: true, pages: [] },
  time_scope: { requested: null, resolved: null },
};
const titles = (change: Partial<Found>) =>
  searchNotices({ ...found, ...change }).map((one) => one.title);

test("a full search needs no notice, and a lacking one says what lacks", () => {
  expect(titles({})).toEqual([]);
  expect(titles({ meaning: "UNAVAILABLE", complete: false })).toEqual([
    "단어로만 찾았습니다",
  ]);
  expect(titles({ meaning: "OFF" })).toEqual(["단어로만 찾았습니다"]);
  expect(titles({ status: "WEAK_EVIDENCE" })).toEqual([
    "질문과 거리가 먼 결과입니다",
  ]);
  expect(titles({ status: "NO_EVIDENCE" })).toEqual([
    "맞는 근거를 찾지 못했습니다",
  ]);
  expect(titles({ status: "TIME_SCOPE_UNRESOLVED" })).toEqual([
    "질문의 시점을 정하지 못했습니다",
  ]);
  expect(titles({ status: "UNKNOWN" })).toEqual([
    "이 앱이 모르는 상태가 있습니다",
  ]);
  expect(titles({ complete: false })).toEqual([
    "모든 자료를 비교하지는 못했습니다",
  ]);
  const [gap] = searchNotices({
    ...found,
    complete: false,
    gaps: [{ source: "s", reason: "BEHIND" }],
  });
  expect(gap?.description).toBe("a/b: 최신 판본이 아님");
});

test("pages that were not all compared are told apart from documents that were", () => {
  const pages = (change: Partial<Found["knowledge"]>) =>
    titles({ knowledge: { ...found.knowledge, complete: false, ...change } });
  const lacking = ["지식 페이지를 모두 비교하지는 못했습니다"];
  expect(pages({})).toEqual(lacking);
  expect(pages({ meaning: "UNAVAILABLE" })).toEqual(lacking);
  expect(pages({ meaning: "NOT_ASKED" })).toEqual([]);
});

test("a search of a time before says so, and that pages are left out", () => {
  const resolved = "2026-12-20T15:00:00Z";
  const [notice] = searchNotices({
    ...found,
    time_scope: { requested: "2026-12-20", resolved },
  });
  expect(notice?.title).toContain("까지 위키가 본 내용입니다");
  expect(notice?.description).toContain("지식 페이지");
  // A time that cannot be read must not take the screen away.
  expect(moment("no time")).toBe("알 수 없는 때");
});

const answer: Answer = {
  status: "ANSWERED",
  excerpts: [],
  evidence: [],
  model: "synthetic",
  cost_usd: null,
  generation: { attempted: true },
  cost_is_most: false,
  gaps: [],
  sources: [],
};

test("before it is sent one is told that the question leaves too", () => {
  for (const company of ["anthropic", "openai", "google"] as const) {
    const said = leaving(company);
    expect(said.title).toContain(NAMES[company]);
    expect(said.description).toContain("공개로 등록한 자료에서만");
  }
  expect(leaving("anthropic").description).toContain("30일");
  expect(leaving("openai").description).toContain("30일");
  expect(leaving("google").description).toContain("55일");
});

test("an answer that nobody checked says so", () => {
  const excerpt = {
    text: "",
    table_head: null,
    first_line: 1,
    last_line: 1,
    evidence: "",
  };
  const by = (doubted: boolean | null) =>
    answerNotice({ ...answer, excerpts: [{ ...excerpt, doubted }] }, "local");
  expect(by(false)).toBeNull();
  expect(by(null)?.title).toBe("다시 확인하지 않은 답입니다");
  expect(answerNotice(answer, "openai")?.title).toBe(
    "다시 확인하지 않은 답입니다",
  );
});

test("each way to end is told, and what a company searched", () => {
  const ends = [
    "NO_EVIDENCE",
    "ANSWER_REJECTED",
    "TIME_SCOPE_UNRESOLVED",
    "MODEL_UNAVAILABLE",
    "GENERATION_ERROR",
    "EXTERNAL_LIMIT",
    "UNKNOWN",
  ] as const;
  const told = ends.map(
    (status) => answerNotice({ ...answer, status }, "local")?.title,
  );
  expect(new Set(told).size).toBe(ends.length);
  const none = answerNotice(
    {
      ...answer,
      status: "NO_EVIDENCE",
      gaps: [{ source: "1", reason: "BEHIND" }],
      sources: [{ source: "1", repository: "o/r" }],
    },
    "google",
  );
  expect(none?.description).toContain("공개된 자료에서만");
  expect(none?.description).toContain("o/r: 최신 판본이 아님");
});

test("small amounts are not told as nothing", () => {
  expect(dollars(0)).toBe("$0");
  expect(dollars(0.0042)).toBe("$0.0042");
  expect(dollars(0.00001)).toBe("$0.0001 미만");
  expect(dollars(1.2)).toBe("$1.2");
});

test("signs that cannot be seen are shown as what they are", () => {
  for (const [sign, name] of [
    ["\u202E", "U+202E"],
    ["\u061C", "U+061C"],
    ["\u00AD", "U+00AD"],
    ["\u180E", "U+180E"],
    ["\u2062", "U+2062"],
    ["\u2800", "U+2800"],
    ["\u3164", "U+3164"],
    ["\u200C", "U+200C"],
    ["\u0007", "U+0007"],
    ["\u{E0041}", "U+E0041"],
    ["\u2028", "U+2028"],
    ["\u00A0", "U+00A0"],
    ["\u3000", "U+3000"],
    // Without a picture beside them these two hide in a word.
    ["\u200D", "U+200D"],
    ["\uFE0F", "U+FE0F"],
  ] as const)
    expect(plain(`a${sign}b`)).toBe(`a[${name}]b`);
  expect(plain("줄\r\n줄\t칸 ❤️ 👍🏽 👨‍👩‍👧")).toBe("줄\r\n줄\t칸 ❤️ 👍🏽 👨‍👩‍👧");
});

test("a name of one line shows its breaks and a space at an end", () => {
  expect(plainLine("docs/private/ ")).toBe("docs/private/[U+0020]");
  expect(plainLine(" a\nb")).toBe("[U+0020]a[U+000A]b");
});
