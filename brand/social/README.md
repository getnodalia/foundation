# Nodalia · Social identity

![Nodalia, Tecnología con oficio.](Portadas/X-Bluesky-Cristal.png)

Use the graphite avatar with the Cristal cover for company accounts. Keep the corner and the dot together. The square files leave enough room for a circular crop. Do not mask the image before uploading it. Nieve and Grafito work as a pair on light and dark surfaces. Menta, Lila, Oceano and Aurora are alternate backgrounds. Keep a single variant per account.

The wordmark and symbol follow the Arco masters in getnodalia/foundation#129. The four fields in the social pieces are software, engineering, hardware and aeronautics. The latter two describe the direction of the company. Product announcements should only feature shipped hardware or aircraft when they exist.

## Render

In this directory run `npm install --no-save --no-package-lock sharp@0.35.6` and `node Originales/redes.cjs` with Node 24. The 42 PNGs, 29 editable SVG compositions and the dimensions manifest are written locally. The six small avatars and the X cover are included here for quick use. Cristal covers use a raster background and are exported as PNG. All typography is outlined, so rendering does not consult the workstation's fonts.

| Use | Canvas in pixels |
|---|---|
| Avatar | 1024 × 1024 and 400 × 400 |
| X and Bluesky | 1500 × 500 |
| LinkedIn company and personal | 4200 × 700 and 1584 × 396 |
| Facebook | 1640 × 624 |
| YouTube | 2560 × 1440 with the text inside the centre band |
| GitHub and Open Graph | 1280 × 640 and 1200 × 630 |
| Post, portrait and story | 1080 × 1080, 1080 × 1350 and 1080 × 1920 |

## Sources

`Originales/marcas.json` holds the paths of the bare mark, the monochrome mark and the two wordmarks. `Originales/letras.json` holds the shaped outlines from Nodalia Arco 1.250, SIL OFL 1.1, from getnodalia/foundation#128. The artwork uses Graphite #0B0D13, Snow #F4F5F9, Aqua #8ADBE0 and Lilac #A79BFF. Only the abstract background in `Originales/Cristal.png` was generated with an image model. The type, symbol and placement use the original vectors.
