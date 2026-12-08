# Shared component specs

Define these once in a shared stylesheet (e.g. `src/styles/components.css`) using tokens only. Then replace per-view equivalents.

| Class | Spec |
|---|---|
| `.page-header` | flex, space-between, wrap; title `--text-xl`/600, description `--text-sm` muted below, actions right; `margin-bottom: var(--space-6)` |
| `.card` | surface bg, 1px `--color-border`, `--radius-lg`, `--shadow-xs`, padding `--space-5`/`--space-6`; `.card-header` with title + optional actions, `--space-4` bottom margin |
| `.grid` | `display:grid; gap: var(--space-5)`; `.grid-4` = `repeat(auto-fit, minmax(220px, 1fr))` for stat tiles |
| `.stat-tile` | a card: label (`--text-sm` muted), value (`--text-2xl`/600, tabular), optional delta badge, optional icon chip (36px, accent-50 bg, `--radius-md`) |
| `.btn` | 36px tall, padding 0 `--space-4`, `--radius-md`, `--text-sm`/500, `transition`; `.btn-primary` accent-500 (hover 600) white text; `.btn-secondary` surface + border-strong; `.btn-ghost`; `.btn-danger`; disabled 50% opacity, no pointer events |
| `.input`, `.select` | 36px tall, border-strong, `--radius-md`, padding 0 `--space-3`, focus = `--focus-ring`; labels `--text-sm`/500 with `--space-1` gap |
| `.table` | wrapper with `overflow-x:auto` inside a `.card`; header row `--color-surface-muted`, uppercase `--text-xs` muted 600; cell padding `--space-3 --space-4`; row bottom border; row hover `--color-surface-muted`; numeric columns right-aligned + tabular |
| `.badge` | inline-flex, `--text-xs`/500, padding 2px `--space-2`, `--radius-full`; variants success/warning/danger/info/neutral use the semantic bg + text pair |
| `.modal` | backdrop `rgba(16,24,40,.5)` (optionally blur), panel surface, `--radius-lg`, `--shadow-lg`, max-width 560-720px, header/body/footer separated by borders, padding `--space-6`; close on Escape/backdrop if it already does |
| `.empty-state`, `.skeleton` | centered muted text with icon; shimmer blocks instead of bare "Loading..." text where cheap |

State patterns: loading, empty and error states should exist for every data view and use the same components.

Charts: use the accent for the primary series, a fixed categorical palette (define as `--chart-1..6` tokens) for multi-series, muted gridlines (`--color-border`), `--text-xs` axis labels in `--color-text-muted`.
