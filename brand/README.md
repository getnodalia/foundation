# Nodalia brand

Everything that makes Nodalia look like Nodalia, in one place: the logo and wordmarks, the colours,
the typefaces, every app icon, the macOS DMG backgrounds and a snapshot of the Nodalia Design
Language (NDL) guide. The website (`nodalia-web`), `nodalia-design`, `nodalix-icon-theme` and each
app keep their own working copies; this folder is the reference set and the backup.

Collected on 2026-11-18 from `nodalia-web` (`assets/`), `nodalia-design` (`docs/`,
`packages/fonts`, `packages/tokens`, `packages/egui/crate/fonts`, `tools/`), `nodalix-icon-theme`
(`src/apps/scalable`) and each app's repository.

## Layout

| Path | What it is | Comes from |
|---|---|---|
| `logo/` | The mark, the wordmarks and the website icons, as SVG | `nodalia-web/assets` |
| `logo/png/` | PNG renders of the marks (512 px) and wordmarks (256 px high), for places that take no SVG | rendered here from `logo/*.svg` |
| `app-icons/*.svg`, `*.png` | Every app's icon: the drawing on its 512 tile as SVG, and a 512 px PNG with the margin and shadow of a Linux icon (Nodalix OS as SVG only) | `nodalia-design/packages/app-icon` |
| `app-icons/linux-theme/` | The same icons fitted to the Colloid tile, as Nodalix OS shows them (`dev.danielmiguelt.<App>.svg`) | `nodalix-icon-theme/src/apps/scalable` |
| `fonts/` | Sora, Inter, IBM Plex Sans and IBM Plex Mono, each with its `OFL.txt` | `nodalia-design` |
| `dmg-backgrounds/` | The Finder window background of every app's macOS DMG: SVG master and a 2× PNG (1320 × 800) | generated with `nodalia-design/tools/dmg-background` |
| `ndl/` | The NDL guide: design language, tokens, components, iconography, the Creator and Engineering suite specs, and the token JSON files | `nodalia-design/docs`, `packages/tokens/src` |

`nodalia-design` stays the source for NDL and the fonts, and each app's repository for its icon.
The two generators also live in `nodalia-design`: `packages/app-icon` for the app icons and
`tools/dmg-background` for the DMG windows. When one of them changes, refresh the copy here.

## Logo

The company logo comes in three forms: the **mark** (the `n` with its node), the **wordmark**
(mark and name, the full logo) and the **name** alone. Each has light, dark and monochrome
versions; the mark and the wordmark also come on a plate.

| File | Use |
|---|---|
| `logo/nodalia-mark.svg` | The mark on its dark tile: the default square logo (avatars, app stores, the GitHub organisation) |
| `logo/nodalia-mark-light.svg` | The mark on a light tile |
| `logo/nodalia-mark-bare.svg`, `nodalia-mark-bare-dark.svg` | The mark alone, light (for dark backgrounds) and dark (for light backgrounds) |
| `logo/nodalia-mark-mono-white.svg`, `nodalia-mark-mono-black.svg` | The mark in one colour, node included: engraving, stamps, single-ink print |
| `logo/nodalia-wordmark-white.svg`, `nodalia-wordmark-black.svg` | The full logo, light (for dark backgrounds) and dark (for light backgrounds) |
| `logo/nodalia-wordmark-mono-white.svg`, `nodalia-wordmark-mono-black.svg` | The full logo in one colour |
| `logo/nodalia-wordmark-badge.svg`, `nodalia-wordmark-badge-light.svg` | The full logo on a dark and on a light plate: README headers, slides |
| `logo/nodalia-name-white.svg`, `nodalia-name-black.svg` | The name alone, where the mark already appears nearby |
| `logo/nodalia-wordmark.svg`, `nodalia-logo.svg` | The wordmark and the mark exactly as the website header uses them |
| `logo/nodalia-social-card.svg` | 1200 × 630 card for link previews (Open Graph, social posts) |
| `logo/nodalia-placa-preview.png` | The plate on light and on dark, 1440 × 300: a reference, not a master |
| `logo/favicon.svg`, `favicon.ico`, `apple-touch-icon.png` | Browser and home-screen icons; the SVG favicon follows the system theme |
| `logo/png/<name>/` | PNG of every variant: marks at 16, 32, 48, 64, 128, 256, 512 and 1024 px, wordmarks, plates and name at 64, 128, 256 and 512 px high; `png/nodalia-social-card.png` |

The logo masters use [Arco 1.250](https://github.com/getnodalia/foundation/tree/230b07dc968cd1d6dcfa50edc93f8310b3ea815a/fonts/nodalia-arco), ExtraBold for the mark and Bold for the name. The last part of the right stem is replaced by the original gradient node. Rebuild with `node brand/logo/arco.cjs` using Node and sharp. The paths in `arco-paths.json` are extracted from Arco 1.250. To refresh them, place NodaliaArco-Bold.ttf and NodaliaArco-ExtraBold.ttf in a temporary `brand/logo/masters/` folder and run `python3 brand/logo/render.py` with fontTools before running Node. The command writes all SVG variants and all fixed-size exports. They are self-contained and use no external fonts.

The mark is an `n` built from one bar and one arch, with a small square at its foot, the node,
filled with the only gradient the brand uses. It is drawn on a 64 × 64 grid. The wordmark is lower
case: `nodalia`.

In a README that follows GitHub's theme:

```html
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/getnodalia/foundation/main/brand/logo/nodalia-wordmark-white.svg">
  <img src="https://raw.githubusercontent.com/getnodalia/foundation/main/brand/logo/nodalia-wordmark-black.svg" width="150" alt="Nodalia">
</picture>
```

## Colour

| Role | Value |
|---|---|
| Ink (tile, text on light) | `#0B0D13` |
| Paper (mark and text on dark) | `#F4F5F9` |
| Node gradient | `#8ADBE0` → `#A79BFF` |
| Website background, surfaces | `#07080C`, `#11131B`, `#171A24` |

The gradient lives only in the node of the mark. Nothing else in the identity or the interfaces
uses a gradient or a glow. Inside the apps every colour comes from the NDL tokens (`ndl/tokens.md`,
`ndl/tokens/*.json`); each app adds a single accent, the colour of its icon
(`ndl/tokens/accents.json`):

| App | Accent | Suite | Icon portrait |
|---|---|---|---|
| Ábaco | `#A23B72` | Engineering | Carl Friedrich Gauss |
| Ágora | `#0F7C80` | Enterprise | Alexander Graham Bell |
| Ánima | `#6B4CE8` | Creator | Émile Cohl |
| Brújula | `#0C9A58` | Browser | Juan Sebastián Elcano |
| Buzón | `#D4241B` | Communication | Rowland Hill |
| Celdas | `#1D6B3B` | Office | Blaise Pascal |
| Circuito | `#C06A4F` | Engineering | Gustav Kirchhoff |
| Código | `#0B9A80` | Engineering | Alan Turing |
| Forja | `#96501F` | Engineering | Gustave Eiffel |
| Hito | `#3D9A2B` | Enterprise | Lillian Moller Gilbreth |
| Lámina | `#7C1F41` | Office | Cicero |
| Letra | `#1C86D2` | Office | Miguel de Cervantes |
| Lienzo | `#EE3B6B` | Creator | Diego Velázquez |
| Luz | `#F59300` | Creator | Louis Daguerre |
| Nodalix OS | `#0A93B8` | Operating system | (Nodalix mark) |
| Orbe | `#DDA10A` | Creator | John von Neumann |
| Papel | `#68778F` | Office | Aldus Manutius |
| Pliego | `#3340D0` | Creator | Benjamin Franklin |
| Pluma | `#EE5A14` | Creator | René Descartes |
| Pulso | `#6FB312` | Creator | Eadweard Muybridge |
| Toma | `#C2188F` | Creator | Georges Méliès |
| Torno | `#8C7419` | Engineering | Henry Maudslay |
| Trama | `#8B2FD6` | Creator | Charles Babbage |
| Vinilo | `#5A27D6` | Music | Ludwig van Beethoven |
| Vortia | `#0B55DB` | Engineering | Daniel Bernoulli |

## Type

| Typeface | Use | Licence |
|---|---|---|
| Sora | Titles and the bold display type of NDL; the wordmark and the DMG backgrounds | SIL OFL 1.1 |
| Inter | Interface and body text | SIL OFL 1.1 |
| IBM Plex Sans, IBM Plex Mono | The Engineering suite (Torno, Vortia, Forja): panels, values, coordinates | SIL OFL 1.1 |

The licence travels with each font in `fonts/<family>/OFL.txt`. Apps take their fonts from
`nodalia-design` or the `vendor/craft-fonts/main` branch of this repository, not from here.

## App icons

Every Nodalia app icon is a historical figure tied to what the app does, drawn by Nodalia in code,
in flat colours on a 512 tile with a 112 radius. The files here are the official set, **the face**:
the tile is the figure's face, and one feature is a piece of what the app does. A person can switch
an app to one of two other icons in its Preferences: **the work** the figure is known for, or **the
piece**, the object of the trade. The suite shows at a glance:

| Suite | Look |
|---|---|
| Creator | The whole face in the app's colour, very saturated |
| Office | Half the face white, half in the app's colour, with a touch of yellow |
| Engineering | Half the face lit, half in graphite, with a thin edge |
| Enterprise | One deep tone |
| Day to day | One strong colour |

Faces look kind, never sad or angry. The three sets and the control that switches them are in
`nodalia-design/packages/app-icon`; `tools/app-icon/apply.py` there puts the official icon in a
repository, this one included. The rule and the list of figures are in `ndl/iconography.md`.
Relieve, Onda and Atlas have their icons ready before their first version.

`nodalix-icon-theme` keeps the icons of third-party applications as they are; only Nodalia's own
apps use the figures.

## DMG backgrounds

Each app's DMG opens on its own Finder window: a coloured island on the left with a drawing of
what the app does, the app and Applications icons on a white island, and an arrow in the app's
colour. Flat colours, no gradients, text in outlined Sora. Apps keep the generated SVG in
`packaging/macos/dmg/` and convert it there; to change a drawing, edit
`tools/dmg-background/draw_background.py` in `nodalia-design` and regenerate.

## Using the brand

- Light marks on dark backgrounds, dark ones on light. Do not recolour, outline, shadow, rotate,
  stretch or redraw them.
- Leave clear space around a logo of at least the height of the node, and do not show the mark
  below 16 px or the wordmark below 80 px wide.
- An app's icon is its own; the Nodalia mark never replaces it and is never put inside it.
- The files are original Nodalia work published in this repository, the fonts excepted (OFL). The
  Nodalia name, the mark and the app icons identify Nodalia and its apps: use them unmodified to
  refer to Nodalia or one of its apps, and do not combine them with another name.

Brand changes are decided by Daniel. A change here goes with the same change in
`nodalia-web/assets` and `nodalia-design`, so the copies do not drift.
