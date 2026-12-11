import type { App } from "@kumo-group/os-ui-core";
import { TerminalContent } from "./Terminal";
import { TerminalIcon } from "@kumo-group/os-ui-icons";
import { TerminalFluentIcon } from "@kumo-group/os-ui-icons";

export const terminalApp: App = {
  id: "terminal",
  name: "Terminal",
  tagline: "A small command shell",
  accent: "#06b6d4",
  icon: TerminalIcon,
  icons: { fluent: TerminalFluentIcon },
  // Where Windows files it in the Start Category view.
  category: "Productivity",
  // macOS Terminal opens at 80x24 characters; this is a roughly equivalent
  // landscape window for the monospace surface.
  defaultBounds: { w: 640, h: 420 },
  content: TerminalContent,
};
