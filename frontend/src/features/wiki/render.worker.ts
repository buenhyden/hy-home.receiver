import { render } from "./markdown";

export interface Work {
  text: string;
  path: string;
  root: string | null;
}

// Some texts keep the parser busy for a long time. Here it can be stopped.
self.onmessage = ({ data }: MessageEvent<Work>) => {
  try {
    self.postMessage(render(data.text, data.path, data.root));
  } catch {
    // Quotes in quotes in quotes can use up the stack.
    self.postMessage(null);
  }
};
