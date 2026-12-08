# App shell: sidebar + content

## Structure

```vue
<div class="app-shell">
  <AppSidebar :open="sidebarOpen" @close="sidebarOpen = false" />
  <div class="app-main">
    <header class="topbar">   <!-- hamburger (mobile), page title/breadcrumb, quick actions -->
    <main class="app-content"><div class="app-content-inner"><router-view /></div></main>
  </div>
</div>
```

```css
.app-shell { display: grid; grid-template-columns: var(--sidebar-width) minmax(0, 1fr); min-height: 100vh; }
.app-sidebar { position: sticky; top: 0; height: 100vh; overflow-y: auto; background: var(--sidebar-bg); }
.app-main { min-width: 0; display: flex; flex-direction: column; }
.app-content-inner { max-width: var(--content-max-width); margin: 0 auto; padding: var(--page-padding); }
```

Let the page (not an inner wrapper) scroll by default: it keeps modals, sticky toolbars and browser find working. No `transform` on `.app-shell`/`.app-main` (breaks `position: fixed` descendants).

## Sidebar contents (top to bottom)

1. **Brand**: logo mark + app name (+ optional subtitle), ~64px tall, bottom border.
2. **Nav groups**: build from the real router. Group related routes under small uppercase labels (e.g. Operations / Finance / Insights) when there are 6+ items; otherwise a single flat list.
3. **Footer**: pinned to bottom (`margin-top: auto`): language switcher, profile menu/user chip. Reuse the existing components; if their dropdowns open downward they must open upward here (check and adjust placement/CSS).

## Nav item

- Use `<router-link>` with `active-class`/`exact-active-class` rather than manual `$route.path` comparisons, so nested routes highlight their parent (`exact` only for `/`).
- 40px tall, `--space-3` horizontal padding, 20px icon + label, `--radius-md`, hover `--sidebar-item-hover`, active `--sidebar-item-active` with white text and a 3px accent bar on the left or an accent icon.
- Add `aria-current="page"` on the active link (vue-router does this for exact-active). Wrap in `<nav aria-label="Main">`.
- Keep labels from the existing i18n (`t('nav.*')`); never hard-code new strings in only one language. If you add labels (group names), add them to every locale file.
- Truncate long labels with ellipsis and `title` attribute.

## Icons

Inline SVG, 20x20, `stroke="currentColor"`, `stroke-width="1.75"`, round caps/joins (Lucide/Feather style). Keep them in one `icons.js` map or a tiny `<AppIcon name="...">` component, so no dependency is needed. Pick by meaning: overview=grid/home, inventory=box, orders=clipboard/cart, finance=wallet/currency, forecast=trending-up, reports=file-text, settings=gear.

## Responsive

- `>= 1025px`: fixed sidebar visible.
- `<= 1024px`: sidebar becomes an off-canvas drawer (`position: fixed; transform: translateX(-100%)`, slide in when open) with a backdrop; hamburger in the top bar; close on route change, backdrop click and Escape. Apply the transform only to the sidebar itself.
- Optional: collapsed icon-only mode (`--sidebar-width-collapsed`) with a toggle persisted in `localStorage`; show labels in tooltips when collapsed.

## Global bars (e.g. filters)

If the old layout had a bar below the nav, move it to the top of the content area as a toolbar card (`.toolbar`: surface background, border, radius, padding `--space-4`, controls in a wrapping flex row with `--space-3` gap). If it's sticky, set `top` to the new top bar height, not the old nav height.
