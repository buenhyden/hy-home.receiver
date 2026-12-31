// Apart from `markdown.ts`, so that only the worker loads the parser.

/** Starts the address of a link to a file beside the document: `#beside?path=…&at=…`. */
export const BESIDE = "#beside?";
/**
 * Starts the address of a link to the outside, which follows as one encoded value. With the real
 * address the browser could look its server up, or save it from the menu, before a person said yes.
 */
export const OUTSIDE = "#open?";

/** Whether each part is a name, so that the path cannot lead up or lose a part. */
export const isFile = (path: string): boolean =>
  !path.split("/").some((part) => /^\.{0,2}$/.test(part));

/** Where the files of a repository stand on GitHub at one commit, or `null`. */
export function rootOf(one: {
  source_kind: "git" | "document";
  repository: string;
  first_commit: string;
}): string | null {
  const good =
    one.source_kind === "git" &&
    /^[\w.-]+\/[\w.-]+$/.test(one.repository) &&
    isFile(one.repository) &&
    /^[0-9a-f]{40,64}$/.test(one.first_commit);
  return good
    ? `https://github.com/${one.repository}/blob/${one.first_commit}`
    : null;
}

export const fileOf = (root: string, path: string): string =>
  `${root}/${path.split("/").map(encodeURIComponent).join("/")}`;
