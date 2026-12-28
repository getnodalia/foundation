// Composiciones de Nodalia. Las curvas están incluidas y no dependen de fuentes instaladas.
const fs = require("node:fs"),
  path = require("node:path"),
  sharp = require("sharp");
const dir = path.resolve(__dirname, ".."),
  file = (...parts) => path.join(dir, ...parts);
const text = require("./letras.json"),
  ink = "#0B0D13",
  white = "#F4F5F9";
const outDir = file("Originales", "SVG");
fs.mkdirSync(outDir, { recursive: true });
const pics = [],
  aqua = "#8ADBE0",
  purple = "#A79BFF";
const paths = require("./marcas.json");
const source = (name) => paths[name];
const defs =
  '<defs><linearGradient id="g" x1="0" y1="1" x2="1" y2="0"><stop stop-color="' +
  aqua +
  '"/><stop offset="1" stop-color="' +
  purple +
  '"/></linearGradient><linearGradient id="a" x1="0" y1="0" x2="1" y2=".6"><stop stop-color="#98ECE9"/><stop offset="1" stop-color="#A79BFF"/></linearGradient></defs>';
const box = (x, y, w, h, body) =>
  '<g transform="translate(' +
  x +
  " " +
  y +
  ") scale(" +
  w +
  " " +
  h +
  ')">' +
  body +
  "</g>";
const solid = (w, h, fill) =>
  '<rect width="' + w + '" height="' + h + '" fill="' + fill + '"/>';
function mark(color) {
  return source("nodalia-mark-bare").replaceAll(white, color);
}
function identity(x, y, w, dark) {
  const scale = w / 251;
  return box(
    x,
    y - scale * 32,
    scale,
    scale,
    source("nodalia-wordmark-" + (dark ? "white" : "black")),
  );
}
function label(key, x, y, w, c) {
  const {
      box: [l, t, b, h],
      paths,
    } = text[key],
    s = w / b;
  return box(
    x - l * s,
    y + (t - h / 2) * s,
    s,
    -s,
    '<g fill="' +
      c +
      '">' +
      paths
        .map(
          ([dx, dy, p]) =>
            '<path transform="translate(' +
            dx +
            " " +
            dy +
            ')" d="' +
            p +
            '"/>',
        )
        .join("") +
      "</g>",
  );
}
function emblem(x, y, w, c) {
  return box(x - w / 6, y - w / 6, w / 48, w / 48, mark(c));
}
let glass;
function crystal(w, h) {
  const sw = Math.max(w, 3 * h),
    sh = sw / 3;
  return (
    '<image x="' +
    (w - sw) * 0.715 +
    '" y="' +
    (h - sh) * 0.5 +
    '" width="' +
    sw +
    '" height="' +
    sh +
    '" xlink:href="data:image/jpeg;base64,' +
    glass +
    '"/>'
  );
}
function lineArt(w, h, light) {
  const span = Math.min(w * 0.53, h * 1.7),
    scale = span / 48;
  return box(
    w - span * 0.79,
    h * 0.5 - span * 0.48,
    scale,
    scale,
    '<g opacity="' +
      (light ? ".15" : ".36") +
      '">' +
      source("nodalia-mark-mono-black").replaceAll(
        ink,
        light ? "#6E69D7" : "url(#a)",
      ) +
      "</g>",
  );
}
async function art(folder, name, w, h, body, svg = true) {
  const s =
    '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" role="img" aria-label="Nodalia" width="' +
    w +
    '" height="' +
    h +
    '" viewBox="0 0 ' +
    w +
    " " +
    h +
    '">' +
    defs +
    body +
    "</svg>";
  if (svg) fs.writeFileSync(path.join(outDir, name + ".svg"), s);
  const dest = file(folder, name + ".png");
  fs.mkdirSync(path.dirname(dest), { recursive: true });
  const img = await sharp(Buffer.from(s), { limitInputPixels: 30000000 })
    .png({ compressionLevel: 8 })
    .toFile(dest);
  if (img.width !== w || img.height !== h) throw Error(name);
  pics.push([folder, name, w, h]);
}
(async () => {
  glass = (
    await sharp(file("Originales", "Cristal.png"))
      .jpeg({ quality: 96, chromaSubsampling: "4:4:4" })
      .toBuffer()
  ).toString("base64");
  for (const [color, bg, fg] of [
    ["Grafito", ink, white],
    ["Nieve", white, ink],
    ["Menta", "#9BE6E2", ink],
    ["Lila", "#BEB2FF", ink],
    ["Oceano", "#003137", white],
    ["Aurora", "url(#a)", ink],
  ]) {
    let symbol = emblem(224, 224, 576, fg);
    if (["Menta", "Lila", "Aurora"].includes(color))
      symbol = symbol.replace("url(#g)", fg);
    for (const size of [1024, 400])
      await art(
        "Perfiles",
        "Nodalia-" + color + "-" + size,
        size,
        size,
        solid(size, size, bg) + box(0, 0, size / 1024, size / 1024, symbol),
        size === 1024,
      );
  }
  for (const [use, w, h] of [
    ["X-Bluesky", 1500, 500],
    ["LinkedIn-Empresa", 4200, 700],
    ["LinkedIn-Personal", 1584, 396],
    ["Facebook", 1640, 624],
    ["YouTube", 2560, 1440],
    ["GitHub", 1280, 640],
    ["OpenGraph", 1200, 630],
  ]) {
    for (const variant of ["Cristal", "Clara", "Grafito"]) {
      const dark = variant !== "Clara",
        fg = dark ? white : ink,
        isGlass = variant === "Cristal",
        yt = use === "YouTube",
        li = use.startsWith("LinkedIn"),
        compact = h / w > 0.48;
      let bg = isGlass
        ? crystal(w, h)
        : solid(w, h, dark ? ink : white) + lineArt(w, h, !dark);
      const len =
        w *
        (yt
          ? 0.315
          : compact
            ? 0.432
            : use === "LinkedIn-Empresa"
              ? 0.26
              : li
                ? 0.31
                : 0.33);
      const x =
        w *
        (yt
          ? 0.253
          : compact
            ? 0.071
            : li
              ? 0.286
              : use === "Facebook"
                ? 0.224
                : 0.21);
      const lock = identity(x, h * 0.5 - len * 0.076, len, dark);
      const tagline = label(
        "line",
        x + 0.033 * len,
        h * 0.5 + len * 0.131,
        len * 0.928,
        fg,
      );
      if (yt && isGlass) {
        const dt = (h - w / 3) / 2;
        const fade =
          '<defs><linearGradient id="fade" x1="0" x2="0" y1="0" y2="1"><stop stop-color="#03060B"/><stop offset=".23" stop-color="#03060B" stop-opacity="0"/><stop offset=".77" stop-color="#03060B" stop-opacity="0"/><stop offset="1" stop-color="#03060B"/></linearGradient></defs>';
        bg =
          solid(w, h, "#03060B") +
          box(
            0,
            dt,
            1,
            1,
            crystal(w, w / 3) + fade + solid(w, w / 3, "url(#fade)"),
          );
      }
      await art(
        "Portadas",
        use + "-" + variant,
        w,
        h,
        bg + lock + tagline,
        !isGlass,
      );
    }
  }
  for (const [style, w, h] of [
    ["Post", 1080, 1080],
    ["Retrato", 1080, 1350],
    ["Historia", 1080, 1920],
  ]) {
    for (const [variant, bg, fg] of [
      ["Grafito", ink, white],
      ["Clara", white, ink],
      ["Menta", "#A1E7E1", ink],
    ]) {
      const dark = fg === white,
        story = h === 1920,
        x = 88,
        yt = story ? 272 : 90,
        yb = story ? 1630 : h - 96;
      let body = solid(w, h, bg) + identity(x - 10, yt + 24, 302, dark);
      const lh = (yb - yt) * 0.45;
      body +=
        label("tech", x, yt + lh, 877, fg) +
        label("craft", x, yt + lh + 156, 805, fg);
      body += label("areas", x, yb, 794, fg);
      body +=
        '<rect x="88" y="' +
        (yb - 63) +
        '" width="904" height="2" fill="' +
        fg +
        '" opacity=".22"/>';
      if (story) body += label("domain", x, yb - 134, 285, fg);
      await art("Publicaciones", style + "-" + variant, w, h, body);
    }
  }
  fs.writeFileSync(
    file("Originales", "medidas.json"),
    JSON.stringify(pics, null, 1),
  );
  console.log("PNG", pics.length);
})().catch((err) => {
  console.error(err);
  process.exitCode = 1;
});
