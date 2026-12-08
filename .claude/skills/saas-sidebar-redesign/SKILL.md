---
name: saas-sidebar-redesign
description: Redesign a Vue 3 application's UI into a modern, polished SaaS-style interface with a vertical left sidebar navigation (replacing a top nav bar), a consistent spacing/type/color system built on CSS variables, and professional cards, tables, buttons and forms. Use this skill whenever the user wants to modernize, restyle, refresh, or "make more professional" a Vue app's look and feel, move navigation from the top bar to a left sidebar, add an app shell or dashboard layout, or fix inconsistent spacing and styling across views, even if they don't say "SaaS" or "sidebar" explicitly.
---

# SaaS Sidebar Redesign (Vue 3)

Turn a Vue 3 app with a top navigation bar and ad-hoc per-view styling into a cohesive SaaS-style product UI: a fixed left sidebar, a slim top bar for page-level controls, a shared design-token system, and consistent components.

The goal is **visual and structural change without behavior change**. Routes, data fetching, props/emits, i18n keys and business logic stay as they are. If a redesign breaks a feature, it failed, however good it looks.

## Workflow: audit, plan, apply, verify

Work in this order. The audit keeps you from restyling blind; the plan gives the user a chance to redirect before dozens of files change.

### 1. Audit (read-only)

Find out what exists before deciding anything:

- **Shell**: read `App.vue` (or the layout component). Note the nav items, how active state is computed, what lives in the header (logo, language switcher, profile menu, notifications), and any global bars below it (e.g. filter bars).
- **Router**: read the router setup to get the real route list, names and any `meta` (titles, icons, auth). Nav items must come from the real routes.
- **Styling approach**: check `package.json` and the source for Tailwind, a component library (Vuetify, Element Plus, PrimeVue...), SCSS, or plain scoped CSS. The default path in this skill is plain CSS variables. If a component library is in use, theme it through its own token mechanism rather than fighting it, and tell the user.
- **Hard-coded values**: grep for colors (`#[0-9a-f]{3,8}`), `px`/`rem` spacing, `border-radius`, `box-shadow` to see how inconsistent things are and how much each view owns its styling (`wc -l` on views shows where the effort goes).
- **Shared patterns**: list recurring UI: cards, stat tiles, tables, buttons, badges, modals, form inputs, filters, charts. These become the shared classes.
- **Project rules**: read `CLAUDE.md` (root and client). Projects often mandate things like delegating `.vue` edits to a specific subagent, which test tools to use, or constraints on dependencies. Follow them.
- **Anything dependent on layout**: sticky headers, `100vh` heights, `position: fixed` modals, chart sizing, and `max-width` containers. These break when a sidebar takes horizontal space.

### 2. Plan (show the user before editing)

Present a short plan and wait for a go-ahead: the nav items and grouping, the icon approach, the palette direction (default: keep the app's existing brand color as the accent, otherwise indigo/blue), where the header controls move to, the list of files you'll touch in each phase, and any risks found in the audit. Keep it to a screen of text. If the user already said "just do it", state the plan in a few lines and proceed.

### 3. Apply in phases

Make each phase leave the app working, so a failure is easy to localize.

**Phase A: tokens.** Copy `assets/tokens.css` into the app's styles (e.g. `src/styles/tokens.css`) and import it once in `main.js`. Adjust the accent color and sidebar width to the app. Include a small base layer (reset, body font, headings, focus ring). Read the file; it defines the spacing scale, type scale, radii, shadows, and semantic colors everything else uses.

**Phase B: app shell.** Replace the top nav with the sidebar layout described in `references/shell.md` (structure, responsive behavior, accessibility, active state, collapse). Create `AppSidebar.vue` (and `PageHeader.vue`/top bar if useful) rather than growing `App.vue`. Move existing header controls (profile menu, language switcher) to the sidebar footer or top bar; reuse the existing components untouched where possible. Keep global bars like filters, but restyle them as a toolbar inside the content area.

**Phase C: shared component styles.** Put reusable classes (`.card`, `.stat-tile`, `.btn`, `.btn-primary`, `.table`, `.badge`, `.input`, `.page-header`, `.grid`) in a shared stylesheet built from the tokens. See `references/components.md` for the specs. Shared classes are what make the app consistent; per-view CSS is what made it inconsistent.

**Phase D: views and modals.** Go view by view. Swap hard-coded colors/spacing for tokens, adopt the shared classes, and delete per-view CSS that the shared layer replaces. Do not restructure template logic, rename props, or touch `<script>` unless a layout fix requires it. If you use bulk find-and-replace (sed, scripts) to swap values for tokens, count the matches before and after: macOS `sed` silently rejects some patterns, and a half-applied sweep leaves views looking inconsistent. Cover radii, spacing and overlay colors as well as colors, and grep for leftover hard-coded values at the end. Large views (1000+ lines) are worth doing in passes. Keep chart colors legible against the new palette.

### 4. Verify

A redesign isn't done until you've seen it run:

1. `npm run build` passes with no new warnings.
2. Start the dev server and visit **every route** at desktop width (~1440px) and a narrow width (~820px and ~390px). If a browser tool such as Playwright MCP is available (and the project prefers it), take screenshots and actually look at them. Otherwise say plainly that visual verification wasn't possible.
3. Check: sidebar highlights the right item on each route (including nested routes), no horizontal page scroll, no content hidden under fixed elements, modals centered over the whole viewport, tables scroll inside their container, and keyboard Tab order reaches the nav.
4. Check any language/locale switch still works and longer labels (e.g. Japanese, German) don't break the sidebar.
5. Report what changed, what you verified, and what you couldn't.

## Design principles

These matter more than any single rule below. When something is ambiguous, pick the option that follows them.

- **One scale for everything.** Spacing comes from a 4px-based scale (`--space-1` ... `--space-12`); never invent `13px` or `1.3rem`. Consistent rhythm is most of what reads as "professional".
- **Quiet chrome, clear content.** Neutral surfaces, thin 1px borders, soft shadows reserved for overlays and hover. Use the accent color for primary actions and the active nav item, not decoration.
- **Hierarchy through type, not color.** Page title (24px/600), section title (16-18px/600), body (14px), caption (12px, muted). Numbers in stat tiles are the largest text on the page, with tabular figures.
- **Semantic colors only where they carry meaning.** Success/warning/danger/info for statuses (stock levels, order states), always paired with text or icon, never color alone.
- **Familiar SaaS layout.** Sidebar 240-260px, content max-width ~1400px with consistent page padding, page header (title + description + actions) at the top of every view.
- **Don't add dependencies without asking.** Use inline SVG icons (see `references/shell.md`) instead of pulling in an icon package, unless one is already installed. Use system/Inter font stacks already in use rather than adding web fonts.

## Common pitfalls

- Forgetting `min-width: 0` on flex/grid children, which makes charts and tables overflow the content area.
- `height: 100vh` layouts that leave double scrollbars; let the main area scroll, not the body, only if the shell requires it (see shell reference).
- Sticky elements keeping their old `top` offset from the former 70px top nav.
- Modals styled `position: fixed` inside a transformed ancestor (a `transform` on the shell breaks them); never put `transform` on shell wrappers.
- Hard-coded colors inside chart/canvas code that don't follow the new palette.
- Redesigning copy or restructuring features. Out of scope; mention suggestions at the end instead.
- Editing a file you haven't read; large views contain subtle styling coupled to the template.
