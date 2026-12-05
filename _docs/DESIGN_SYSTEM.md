# Design system

An original identity inspired by the editorial calm of an earlier site by the author (generous spacing, cards, serif headings), with its own palette. It uses no Anthropic logos or brand assets.

## Tokens

Defined once per scheme in `shared/css/theme-light.scss` and `shared/css/theme-dark.scss`. They are exposed as CSS custom properties (`--cch-*`) and used by every component in `shared/css/site.css`.

| Token | Light | Dark | Use |
|---|---|---|---|
| `bg` | `#FBF8F3` warm white | `#1A1816` warm graphite | page |
| `surface` | `#FFFFFF` | `#23201D` | cards |
| `beige` | `#F3ECE2` | `#2B2723` | facts, tracks, footer |
| `border` | `#E4D9CA` | `#3D3731` | hairlines |
| `text` | `#29251F` graphite | `#EDE6DC` | body |
| `muted` | `#675E55` | `#B6AB9E` | secondary text |
| `accent` | `#A3452A` terracotta | `#E39272` | links, primary buttons, bars |
| `accent-strong` | `#84361F` | `#F0AE92` | hover, code |
| `accent-soft` | `#F6E4DA` | `#3A2920` | badges, icon tiles, status panels |

The contrast pairs (text, muted and accent on the backgrounds; text on accent buttons) are verified at WCAG AA by `tests/unit/test_design_tokens.py`. axe-core runs on 6 pages × 2 languages × 2 schemes in e2e.

## Typography

- Headings use a system serif stack (`Iowan Old Style`, `Palatino Linotype`, Palatino, Georgia). Body text uses the system sans stack, and code uses a system monospace stack.
- No web fonts are downloaded, for privacy, speed and offline use.
- Base line height is 1.65. Hero titles use `clamp()` sizing.

## Components

| Component | Class / hook | Notes |
|---|---|---|
| Hero | `.cch-hero`, `.cch-hero-title`, `.cch-motto`, `.cch-lead` | Holds the page `<h1>` on the home page (Quarto title block hidden there) |
| Card grid | `.cch-grid` > `.cch-card` | `auto-fit` / `minmax(min(100%,15.5rem),1fr)`; hover lift disabled under `prefers-reduced-motion` |
| Facts | `.cch-facts` | Key/value tiles from official exam facts |
| Blueprint bars | `data-cch="blueprint-bars"` | Rendered from `blueprint.json`; static table fallback without JS |
| Progress bar | `.cch-progress` | `role="progressbar"` with `aria-valuenow` |
| Certification card | `data-cch="cert-hub"` | Editable, locally stored fields with labelled controls |
| Status panel | `.cch-status-panel` | Marks planned or partial features honestly |
| Pills / codes / badges | `.cch-pill`, `.cch-code`, `.cch-badge` | |
| Language switcher | `.cch-lang-switch` | Segmented EN/ES control; `aria-current` on the active language |

## Layout and responsiveness

- The navbar collapses below `xl` (1200 px) because it has nine items. The language switcher and search stay visible at every width. Below 480 px the text title is hidden and the logo remains.
- Verified with no horizontal overflow at 375, 768, 1024, 1440 and 1920 px on all pages in both languages (e2e).

## Accessibility

- Visible focus ring (`:focus-visible`, 3 px accent outline) and native controls with explicit `<label>`s.
- Live regions announce saves, imports and resets.
- Navbar active state is corrected in JS so exactly one item is marked `aria-current="page"`.
