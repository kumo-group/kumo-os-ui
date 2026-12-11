import type { App } from "@kumo-group/os-ui-core";
import { CalculatorContent } from "./Calculator";
import { CalculatorIcon } from "@kumo-group/os-ui-icons";
import { CalculatorFluentIcon } from "@kumo-group/os-ui-icons";

export const calculatorApp: App = {
  id: "calculator",
  name: "Calculator",
  tagline: "Arithmetic and conversions",
  accent: "#22c55e",
  icon: CalculatorIcon,
  icons: { fluent: CalculatorFluentIcon },
  // Where Windows files it in the Start Category view.
  category: "Utilities & Tools",
  // macOS Calculator basic mode is tall and narrow.
  defaultBounds: { w: 300, h: 440 },
  content: CalculatorContent,
};
