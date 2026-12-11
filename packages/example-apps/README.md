# @kumo-group/os-ui-example-apps

The default app suite shipped in the playground and the docs demo: Notes,
Calculator, Clock, Calendar, Reminders, Sketch, and Terminal. Each is a real
`App` object built on `@kumo-group/os-ui-core` and `@kumo-group/os-ui-desktop`, kept in
one place so both surfaces show the same apps.

```tsx
import { exampleApps } from "@kumo-group/os-ui-example-apps";

<Desktop apps={[helloApp, ...exampleApps]} theme={theme} />;
```

The `Hello` intro is intentionally not part of this package: each surface keeps
its own welcome window.
