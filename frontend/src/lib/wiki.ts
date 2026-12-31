/** What the app reads from the wiki for the window. The texts are those of others: show them with `plain`. */
import { invoke } from "@tauri-apps/api/core";

/** The whole wiki is a value of its own, so that a lost project never widens a question. */
export type Place = "everything" | { project: string };

export interface Ask {
  text: string;
  project: Place;
  /** `YYYY-MM-DD`, or `null` for now. */
  day: string | null;
}

export type Company = "anthropic" | "openai" | "google";
export type Choice = "local" | Company;

export interface Passage {
  /** `/v1/evidence/<document>/<ordinal>` */
  evidence: string;
  project: string;
  source_kind: "git" | "document" | "unknown";
  repository: string;
  path: string;
  first_line: number;
  last_line: number;
  heading: string;
  /** Set when this is an earlier version. */
  observed_to: string | null;
}

export type Standing = "SUPPORTED" | "DISPUTED" | "UNSUPPORTED" | "UNKNOWN";
type Meaning = "USED" | "OFF" | "UNAVAILABLE" | "NOT_ASKED" | "UNKNOWN";

export interface Gaps {
  gaps: {
    source: string;
    reason:
      | "NOT_COLLECTED"
      | "BEHIND"
      | "NOT_OBSERVED_YET"
      | "NOT_EMBEDDED"
      | "UNKNOWN";
  }[];
  sources: { source: string; repository: string }[];
}

export interface Page {
  page: string;
  project: string;
  title: string;
  approved_at: string;
  claim: string;
  claim_cut: boolean;
  standing: Standing;
}

export interface Found extends Gaps {
  status:
    | "FOUND"
    | "WEAK_EVIDENCE"
    | "NO_EVIDENCE"
    | "TIME_SCOPE_UNRESOLVED"
    | "UNKNOWN";
  meaning: Meaning;
  complete: boolean;
  results: (Passage & { text: string; text_cut: boolean })[];
  knowledge: { meaning: Meaning; complete: boolean; pages: Page[] };
  time_scope: { requested: string | null; resolved: string | null };
}

export interface Answer extends Gaps {
  status:
    | "ANSWERED"
    | "NO_EVIDENCE"
    | "ANSWER_REJECTED"
    | "TIME_SCOPE_UNRESOLVED"
    | "MODEL_UNAVAILABLE"
    | "GENERATION_ERROR"
    | "EXTERNAL_LIMIT"
    | "UNKNOWN";
  excerpts: {
    text: string;
    table_head: string | null;
    first_line: number;
    last_line: number;
    evidence: string;
    /** `null`: nobody checked it again. */
    doubted: boolean | null;
  }[];
  evidence: { evidence: string; repository: string; path: string }[];
  model: string;
  /** `null`: nothing was sent to another company. */
  cost_usd: number | null;
  /** Whether that is only the most it can have cost. */
  cost_is_most: boolean;
  generation: { attempted: boolean };
}

export interface Models {
  models: { company: string; model: string }[];
  spent_usd: number | null;
  limit_usd: number | null;
}

export const projects = (): Promise<string[]> => invoke("wiki_projects");

export const search = (ask: Ask): Promise<Found> =>
  invoke("wiki_search", { ask });

export const answerModels = (): Promise<Models> => invoke("wiki_answer_models");

/** For the model of a company the app asks the person first, in a dialog of Windows. */
export const answer = (ask: Ask, model: Choice): Promise<Answer> =>
  invoke("wiki_answer", { ask, model });

export const evidence = (
  document: string,
  ordinal: number,
): Promise<Passage & { body: string }> =>
  invoke("wiki_evidence", { document, ordinal });

/** Opens the lines on GitHub, in the browser. */
export const openSource = (
  document: string,
  firstLine: number,
  lastLine: number,
): Promise<void> =>
  invoke("wiki_open_source", { document, firstLine, lastLine });

export interface SourceDocument {
  document: string;
  project: string;
  source_kind: "git" | "document";
  repository: string;
  path: string;
  first_commit: string;
  /** `null`: the source still has this version. */
  observed_to: string | null;
  body: string;
}

export const document = (id: string): Promise<SourceDocument> =>
  invoke("wiki_document", { document: id });

/** The document that a link of this one leads to. `null`: the wiki does not have it. */
export const beside = (
  id: string,
  path: string,
): Promise<
  Pick<SourceDocument, "source_kind" | "repository" | "first_commit"> & {
    document: string | null;
  }
> => invoke("wiki_beside", { document: id, path });

/** The app shows the address in a dialog of Windows, and opens it only after a yes. */
export const openLink = (address: string): Promise<void> =>
  invoke("open_link", { address });
