import {
  type MarkdownSection,
  renderMarkdown,
} from "@buenhyden/design-system/markdown";
import { BESIDE, fileOf, isFile, OUTSIDE } from "./links";

export interface Rendered {
  /** The YAML between two `---` at the start, which is no part of the text. */
  matter: string | null;
  html: string;
  sections: MarkdownSection[];
}

// Every tag as the renderer writes it, its attributes and their values included. In the text "<"
// is escaped but in a value it is not, so tags are only sought from the start on, one after the
// other: whatever looks like a tag in a value is passed over with its tag.
const TAG = /<(\/?)([a-z][a-z0-9]*)((?:"[^"]*"|[^">])*)>/g;
const attribute = (name: string) => new RegExp(` ${name}="([^"]*)"`);
/** Stands for the place of a document that is in no repository. Nothing ever asks it. */
const NOWHERE = "https://document.invalid";

/** A Markdown text as safe HTML, whose links the screen has to follow itself. */
export function render(
  text: string,
  path: string,
  root: string | null,
): Rendered {
  const matter = /^---\r?\n([\s\S]*?)\r?\n---(?:\r?\n|$)/.exec(text);
  const { html, sections } = renderMarkdown(
    matter ? text.slice(matter[0].length) : text,
    {
      alertLabels: {
        note: "참고",
        tip: "도움말",
        important: "중요",
        warning: "경고",
        caution: "주의",
      },
      taskLabels: { done: "끝남", open: "남음" },
      footnotesLabel: "각주",
      footnoteBackLabel: (number) => `각주 ${number}의 본문으로`,
    },
  );
  // For each open <a>, whether it was kept. An address can stand in the text of a link.
  const open: boolean[] = [];
  return {
    matter: matter?.[1] ?? null,
    sections,
    html: html.replace(
      TAG,
      (tag: string, end: string, name: string, attributes: string) => {
        if (name === "img") return picture(attributes);
        if (name !== "a") return tag;
        if (end !== "") return open.pop() === true ? tag : "";
        const kept = link(tag, attributes, path, root);
        open.push(kept !== null);
        return kept ?? "";
      },
    ),
  };
}

/** A picture would tell its server who reads what, and a relative one is not here. */
function picture(attributes: string): string {
  // From a value into the text, where these two would begin and end a tag.
  const name = attribute("alt")
    .exec(attributes)?.[1]
    ?.replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;");
  return `<em>[그림${name !== undefined && name !== "" ? `: ${name}` : ""}]</em>`;
}

/** The tag of a link that the screen can follow, or `null` for one that stays text. */
function link(
  tag: string,
  attributes: string,
  path: string,
  root: string | null,
): string | null {
  const href = attribute("href").exec(attributes)?.[1];
  if (href === undefined || href === "") return null;
  if (href.startsWith("#")) return tag;
  const meant = href.replace(/&#x([0-9A-F]+);/g, (_, code: string) =>
    String.fromCodePoint(Number.parseInt(code, 16)),
  );
  const top = root ?? NOWHERE;
  // "/x" is meant from the top of the repository, as GitHub reads it.
  const address = URL.parse(
    /^\/(?!\/)/.test(meant) ? top + meant : meant,
    fileOf(top, path),
  );
  if (address?.protocol !== "https:") return null;
  const to =
    beside(address, top) ??
    (address.origin === NOWHERE
      ? null
      : OUTSIDE + encodeURIComponent(address.href));
  return to === null
    ? null
    : tag.replace(` href="${href}"`, () => ` href="${to}"`);
}

function beside(address: URL, top: string): string | null {
  // A folder stands under "tree" on GitHub.
  const tops = [top, top.replace(/\/blob\/([0-9a-f]+)$/, "/tree/$1")];
  if (!tops.some((one) => address.href.startsWith(`${one}/`))) return null;
  try {
    // Of a folder without its last "/", and of the one that holds all its README.
    const path =
      decodeURIComponent(
        address.pathname.slice(
          new URL(top).pathname.replace(/\/$/, "").length + 1,
        ),
      ).replace(/\/$/, "") || "README.md";
    if (!isFile(path)) return null;
    const at = decodeURIComponent(address.hash.slice(1));
    const asked = new URLSearchParams(at === "" ? { path } : { path, at });
    return `${BESIDE}${asked.toString().replaceAll("&", "&amp;")}`;
  } catch {
    // Not everything after a "%" is a sign.
    return null;
  }
}
