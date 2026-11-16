# @platform/config

The only TypeScript reader of `config/` (ADR-0005, `docs/04-specs/config/README.md`). It validates the config at load, gives it types, and builds the design tokens.

## Use

```ts
import { brand, theme, features } from "@platform/config"; // the config of this build, validated when the module loads
import { loadConfigFromDir } from "@platform/config/load"; // Node only: read and validate a folder (tests and build scripts)
```

`loadConfigFromDir()` reads `APP_CONFIG_DIR` if it is set, otherwise `config/` at the repository root, found from this file's location and never from the current working directory. A bad config throws `ConfigError` with every problem listed. The web app reads the files at build time through static imports, so a rename takes effect at the next build and deploy.

`make tokens` regenerates everything in `generated/` (committed, and CI fails if it is stale). Never edit those files by hand.

| Generated file | Content |
| --- | --- |
| `generated/tokens.css` | CSS variables in a Tailwind 4 `@theme` block, used by Tailwind and shadcn/ui |
| `generated/tokens.ts` | React Native theme (`theme.color.brand[600]`) |
| `generated/email.css` | Resolved literal values for email and PDF templates (email clients do not support CSS variables) |
| `generated/schema-types.ts` | Types generated from `config/schema/*.schema.json` |

## Token naming rules

The config spec gives colour examples only (`bg-brand-600`, `var(--color-brand-600)`, `theme.color.brand[600]`) and does not define the other names. These rules were approved by the founder on 16 November 2026. This is a spec gap to close in a later docs sync.

| Token (theme.json) | CSS variable | React Native |
| --- | --- | --- |
| `modes.light.color.<group>.<step>` | `--color-<group>-<step>` (underscores become hyphens), for example `--color-brand-600`, `--color-on-brand` | `theme.color.<group>[<step>]` (camelCase), for example `theme.color.onBrand` |
| `space_px` (each value) | `--space-<n>` where n is the pixel value, for example `--space-8` | `theme.space[<n>]` (a number) |
| `radius_px.<name>` | `--radius-<name>` | `theme.radius.<name>` |
| `typography.size_px.<name>` | `--font-size-<name>` | `theme.fontSize.<name>` |
| `typography.line_height.<name>` | `--line-height-<name>` | `theme.lineHeight.<name>` |
| `typography.weight.<name>` | `--font-weight-<name>` | `theme.fontWeight.<name>` |
| `typography.font_family` | `--font-family-latin`, `--font-family-indic-<code>`, `--font-numeric` | `theme.fontFamily` |
| `elevation.<name>` | `--shadow-<name>` | `theme.shadow.<name>` |
| `breakpoints_px.<name>` | `--breakpoint-<name>` | `theme.breakpoint.<name>` |
| `touch_target_min_px` | `--touch-target-min` | `theme.touchTargetMin` |

- Light colours go in the `@theme` block. Dark colours are written under `[data-theme="dark"]` (and as `themeDark` for React Native) only when `modes.dark.enabled` is true.
- Names with underscores become hyphens in CSS (`on_brand` to `on-brand`, `body_small` to `body-small`) and camelCase in TypeScript.

## New dependencies and why (approved 16 November 2026)

| Package | Kind | Reason |
| --- | --- | --- |
| `ajv` and `ajv-formats` | runtime | Validate the config at load against the same JSON Schemas that CI uses |
| `json-schema-to-typescript` | dev | Generate `generated/schema-types.ts` from those schemas ("typed from the schemas") |

All three are MIT and were at least 7 days old when added. No `tsx` is needed: Node 26 runs the TypeScript build scripts directly.
