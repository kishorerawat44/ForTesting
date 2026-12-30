# jn-brand-design — Jasoda Nandan Studio Brand & UI Skill

> Custom skill authored for JN MailPilot. Consumed by the coding agent when building UI
> features and mirrored in code as Tailwind tokens (`frontend/tailwind.config.js`,
> `frontend/src/styles/index.css`) so the running application also respects the brand.

## 1. Official Brand Palette (solid colours only)

| Token | Hex | Role |
|---|---|---|
| Midnight | `#07131C` | **Primary canvas** — page backgrounds, sidebar, table headers |
| Champagne Gold | `#C28A2A` | **Signature accent** — primary buttons, active nav, key highlights |
| Peacock Teal | `#047E75` | Supporting accent — success states, secondary metrics |
| Feather Green | `#347F2D` | Supporting accent — positive/approved states |
| Feather Blue | `#071B70` | Supporting accent — informational/links |
| Warm Ivory | `#F3F0E7` | Light surfaces and readable body text on Midnight |

Derived dark surfaces (from Midnight): `#0B1D29` (cards), `#102A3A` (inputs),
`#16384C` (hover/borders). Gold hover: `#D9A94A`.

## 2. Brand Rules

1. **Midnight is the primary canvas.** Dark theme is default; light theme is secondary
   and uses Warm Ivory surfaces with Midnight text.
2. **Champagne Gold is the signature accent.** Use sparingly: primary actions, active
   states, one accent per view area.
3. **Teal / Green / Blue are supporting accents** — statuses and data accents only.
4. **Solid brand colours.** Never create gradients from official swatches.
5. **Accessible contrast.** Ivory text on Midnight surfaces; Midnight text on Gold
   buttons. Don't place gold text on teal/green.
6. **Never distort or modify the studio logo.**

## 3. Typography

- Sans-serif stack: `Inter, system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif`.
- Page title: 2xl bold, tight tracking. Section title: sm semibold, ivory/80.
- Body: sm; meta text: xs, ivory/40–60 opacity.
- Numeric stats: 3xl bold in ivory with a 16–18px icon accent.

## 4. Component Principles

- **Cards**: `rounded-lg border border-midnight-600 bg-midnight-800`, 20px padding.
- **Buttons**: two variants only —
  - Primary: solid Gold, Midnight text, semibold.
  - Ghost: transparent, midnight-600 border, hover border/text Gold.
- **Inputs**: midnight-700 background, midnight-600 border, gold focus border.
- **Tables**: `th` = xs uppercase ivory/50; `td` = sm ivory/90; 700-series row dividers;
  no zebra striping.
- **Badges**: pill, tinted translucent background of a brand colour (e.g. `teal/20`).
- **Status colours**: draft/archived = neutral midnight; active = teal; paused/pending
  = gold; approved = feather-green; failed = red-400.

## 5. Layout & Motion

- Left sidebar 256px: brand header (gold dot + "JN MailPilot"), 12-section nav,
  version footer. Active item: midnight-700 background + gold text.
- Main column max-width 1152px, 32px page padding.
- Restrained animations only: `transition` on hover states. No glows, no bouncing,
  no decorative gradients, no oversized rounded corners.
- Density: professional SaaS. Generous spacing (mb-8 between sections), no clutter.

## 6. Voice (for any UI copy)

Minimal, professional, factual. No exclamation marks, no marketing hype. Label things
by what they do ("Import contacts", not "Supercharge your outreach!").

## 7. Do / Don't

| Do | Don't |
|---|---|
| Solid Midnight canvas + Gold accent | Rainbow gradients, glowing edges |
| Ivory text at calibrated opacities | Pure white text on pure black |
| Consistent card and table patterns | Mixed border radii or shadows |
| Honest empty states ("No campaigns yet") | Fake placeholder data or metrics |
| Phase-honest labels ("Planned for Phase 3") | Dead buttons claiming to work |
