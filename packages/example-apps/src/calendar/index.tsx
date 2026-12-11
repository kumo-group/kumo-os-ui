import type { App, AppContentProps } from "@kumo-group/os-ui-core";
import { CalendarIcon } from "@kumo-group/os-ui-icons";
import { CalendarFluentIcon } from "@kumo-group/os-ui-icons";
import { CalendarContent } from "./CalendarContent";

function Content({ appId }: AppContentProps) {
  return <CalendarContent appId={appId} />;
}

export const calendarApp: App = {
  id: "calendar",
  name: "Calendar",
  tagline: "Month at a glance",
  accent: "#ef4444",
  icon: CalendarIcon,
  icons: { fluent: CalendarFluentIcon },
  // Where Windows files it in the Start Category view.
  category: "Productivity",
  defaultBounds: { w: 720, h: 600 },
  content: Content,
};

export { CALENDAR_STORAGE_KEY } from "./calendar-store";
