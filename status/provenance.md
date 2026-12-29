# Código heredado: estado y plan

Objetivo: **0 % de código heredado** en los repositorios de getnodalia, sustituyéndolo poco a poco por
código propio y mejor. Este documento es el estado vivo del programa. Las tablas entre marcas las
genera `scripts/provenance.py`; el resto se edita a mano y se actualiza en el mismo cambio que mueve
una cifra.

Detalle por módulo: [provenance/modules.md](provenance/modules.md). Cifras en JSON:
[provenance/figures.json](provenance/figures.json). Qué se mide y con qué base:
[provenance/components.toml](provenance/components.toml).

## Cómo se mide

Cada fichero se lee como una secuencia de tokens. Se quitan comentarios y espacios, todos los
nombres que no son palabras clave cuentan como el mismo y se ignoran las comas finales. Un token es
heredado si forma parte de una racha de 50 tokens que también está en la base de la app, en una
librería heredada o en un motor externo. Por eso **renombrar, reformatear o reescribir comentarios no
baja la cifra**.

Límites, para no engañarse:

- Código escrito desde cero coincide por casualidad en menos del 1 % (medido con Ábaco, Circuito y
  Vortia contra las bases de Forja y Pliego). La cifra nunca llegará a cero exacto por medida; el
  objetivo real es que no quede ningún módulo de la base.
- Las librerías escritas de nuevo (`crates/` de Foundation, versión 1.0.0: codepage, docpath,
  fonts-build, i18n, web-api, web-host y xml) no cuentan enteras como heredadas: se miden contra las
  que sustituyen y cuenta lo que aún coincida, incluidas tablas públicas y firmas de la API. La
  cifra de una app no baja hasta que cambia a ellas.
- Parafrasear a mano línea a línea sí puede bajarla. No está permitido: cada módulo se reescribe en
  limpio, como se explica abajo, y eso se revisa, no se mide.
- No cuentan `vendor/` (salvo `vendor/craft-ui` de Lienzo), `thirdparty/`, el fork de winit ni las
  librerías abiertas de uso general (entre las que se copian en `nodalia/libs`: hayro, krilla,
  linesweeper y la impresión de Windows).
- El total suma las apps con base heredada, las librerías y los motores. Las apps que nacieron
  propias no entran en el total, así que la cifra no queda maquillada por ellas.
- `indd`, el lector de archivos de InDesign (de un tercero, aiongg/indd-utils), se cuenta como motor.
- La auditoría del 23-12-2026 contaba líneas iguales. Daba cifras parecidas, pero bastaba con
  reformatear para bajarlas.

## Estado

<!-- summary -->
| Grupo | Tokens | Heredados | % heredado |
|---|--:|--:|--:|
| Apps (bases e interfaz) | 98.667.983 | 95.064.054 | 96,3 % |
| Librerías compartidas | 9.985.624 | 9.985.624 | 100,0 % |
| Motores externos | 16.252.349 | 16.252.349 | 100,0 % |
| **Total** | 124.905.956 | 121.302.027 | 97,1 % |

| App | Tokens | Heredados | % heredado | Commit |
|---|--:|--:|--:|---|
| pluma | 16.082.687 | 16.020.667 | 99,6 % | `35fb5245` |
| torno | 15.899.905 | 15.619.276 | 98,2 % | `8f453788` |
| lienzo | 10.683.688 | 10.632.331 | 99,5 % | `ae750da2` |
| orbe | 10.960.967 | 10.435.218 | 95,2 % | `5d91060d` |
| pulso | 6.272.642 | 6.173.744 | 98,4 % | `b1ccffa0` |
| papel | 5.731.127 | 5.687.043 | 99,2 % | `56502e87` |
| trama | 4.167.480 | 4.111.740 | 98,7 % | `b9c7fd08` |
| luz | 4.066.536 | 4.049.195 | 99,6 % | `a57431d9` |
| toma | 3.751.691 | 3.690.952 | 98,4 % | `c08df7a1` |
| letra | 3.467.768 | 3.326.007 | 95,9 % | `a5417028` |
| pliego | 3.292.905 | 3.159.268 | 95,9 % | `0aa8fb3b` |
| forja | 3.300.872 | 2.728.532 | 82,7 % | `b766807f` |
| celdas | 2.988.022 | 2.525.014 | 84,5 % | `b7cf86e3` |
| anima | 2.021.488 | 1.998.688 | 98,9 % | `e5b2c1c5` |
| lamina | 1.938.936 | 1.779.876 | 91,8 % | `2cb2c487` |
| buzon | 1.609.056 | 1.582.471 | 98,3 % | `1c003e1d` |
| nodalia-ui | 935.324 | 639.683 | 68,4 % | `7977e172` |
| brujula | 843.443 | 455.957 | 54,1 % | `ca7765b7` |
| tienda | 324.096 | 314.507 | 97,0 % | `418908c3` |
| vinilo | 329.350 | 133.885 | 40,7 % | `361b83c4` |
| vortia | 1.246.704 | 31.474 | 2,5 % | `3c5ef854` |

| Motor | Tokens | Usado por |
|---|--:|---|
| solidcore | 11.554.789 | torno, vortia |
| cadmpeg | 2.823.147 | torno |
| acadrust | 1.579.495 | forja |
| indd | 294.918 | pliego |
<!-- /summary -->

Sin base heredada, no medidas como apps: Ábaco, Circuito, Ágora, Hito, Código, Lumbre, Studium,
Guardian, Nodalia Design y la web. Vortia se mide porque usa solidcore y dos librerías heredadas.
Nodalia Design se comprobó contra todas las bases: coincide un 2,3 %, casi todo en el umbral de la
casualidad salvo la tabla de regiones de `packages/region`, que queda para revisar.

Sin medir todavía: Nodalia Launcher (su base, un launcher de ArtCraft, no está en ningún
repositorio de getnodalia), los datos de traducción de `nodalia/i18n`, las extensiones de GNOME de
Nodalix OS, y Atlas, Onda, Relieve y Nexo.

## Reglas

- La cifra no se baja renombrando, reformateando ni parafraseando.
- No se quitan avisos de licencia ni se cambian licencias sin permiso del responsable del proyecto.
- No se rompen formatos de archivo ni funciones.
- Un PR por repositorio en la rama `next`, y como máximo 3 agentes en paralelo.
- Cada ciclo termina con la cifra de antes y la de después.

## Cómo se sustituye un módulo

1. Primero, pruebas que fijen lo que hace hoy, con archivos reales, y una especificación escrita de
   su comportamiento.
2. Reescritura en limpio. Un agente especifica y otro distinto implementa a partir de la
   especificación, las pruebas y los estándares públicos, sin leer el código antiguo.
3. El módulo nuevo pasa todas las pruebas y mejora algo medible: rendimiento, robustez, funciones o
   diseño.
4. Solo entonces se cambia la app, se borra lo antiguo y se vuelve a medir.

## Plan por oleadas

### Fase 0: dejar de retroceder

- [x] Medición en Foundation, por app y por módulo.
- [x] Comprobación en CI (`.github/workflows/provenance.yml`) en el `next` de las 21 apps medidas
  (2026-12-24). Corre en cada pull request y llega a la rama principal con la próxima versión de cada
  app.
- [x] Este documento.

### Oleada 1: interfaz de Torno bajo la licencia de marca de SolidCraft

Es lo urgente porque es un problema de licencia. `LICENSE-BRAND` cubre `crates/ui-kit`,
`crates/look`, `crates/theme`, las herramientas de iconos, el código movido desde ahí a
`crates/ui-egui` (navigator, window_chrome, bar_layout, partes de la cinta y el shim de ui_kit) y el
propio aspecto de la interfaz.

- El rediseño NDL de Torno en curso reescribe unas 25.000 líneas de `ui-kit`, pero **no es en
  limpio**: se reescribió leyendo el código antiguo. Se mide, y lo que no pase se rehace.
- Cuando ese trabajo esté subido: especificar el comportamiento de cada pieza y reimplementarla con
  un agente que no haya leído la original, sobre Nodalia Design.
- Quitar `LICENSE-BRAND` necesita permiso expreso cuando ya no quede nada cubierto.
- Hecho: `crates/theme` reescrito en limpio (MIT OR Apache-2.0), en el `next` de Torno
  ([torno#147](https://github.com/getnodalia/torno/pull/147)); lo que queda son sobre todo nombres
  públicos de campos que usa el resto de la app. Siguientes piezas: `crates/look` y `crates/ui-kit`.

### Oleada 2: librerías compartidas, de las más usadas a las menos

El orden es el de la tabla de abajo. Las reescrituras viven como crates de Foundation (`crates/` en
`main`), porque la rama `nodalia/libs` se genera sola desde el original y pisaría cualquier cambio.
Cada app cambia de pin cuando el crate nuevo pasa sus pruebas.

### Oleada 3: motores de ingeniería

Cada motor externo se sustituye **una sola vez**. El motor propio vive en un único crate y las apps
que lo necesitan lo consumen por pin, sin copiarlo, y cambian cuando pasa las pruebas de cada una.

| Sustituye a | Motor propio | Lo usan hoy | Estado (2026-12-24) |
| --- | --- | --- | --- |
| `solidcore`: núcleo geométrico, operaciones y teselado | `nodalia-brep` (Torno, `crates/brep`) | Torno, Vortia | Sin conectar; pasa 41 de 41 casos de los niveles 1 a 3 (de 12) de la escalera de pruebas de Torno |
| Lectura STEP de `solidcore` y `cadmpeg` | por crear | Torno, Vortia | Pendiente |
| `cadmpeg`: FCStd y 3dm | por crear | Torno | Pendiente |
| `acadrust` (DWG, a través de `nodalia-dwg`) | `forja-dwg` | Forja | Lee R2000 y pocas entidades, sin conectar |
| `indd` (InDesign) | por crear | Pliego | Pendiente |
| `egui`, el motor de interfaz (oleada 4) | NodUI | Las apps con interfaz egui | En desarrollo |

El núcleo geométrico es el trabajo más largo (meses o años). Las librerías de la oleada 2 siguen la
misma regla: una sola reescritura para todas las apps que la usan (por ejemplo `nodalia-dxf`, en
Forja, Pluma y Vortia).

### Oleada 4: NodUI sin egui

NodUI sustituye los componentes de egui pieza a pieza sobre `nodalia-ui-core`. El plan se encuentra en
[el repositorio de NodUI](https://github.com/getnodalia/nodui). Los informes conservan el identificador
`nodalia-ui` para poder comparar las mediciones anteriores.

### Oleada 5: las apps, módulo a módulo

Entran todas las apps con base heredada, con todos sus módulos y motores. Celdas es el piloto. Se
empieza por los módulos con menos dependencias y pruebas más claras (ver
[modules.md](provenance/modules.md)). Orbe no sigue este plan: su sustitución es el motor en Rust.

## Librerías heredadas en uso

<!-- libraries -->
| Librería | Apps que la usan | Tokens |
|---|---|--:|
| nodalia-i18n | 12: celdas, forja, lamina, letra, lienzo, luz, papel, pliego, pluma, pulso, toma, trama | 37.408 |
| nodalia-fonts-build | 12: celdas, forja, lamina, letra, lienzo, luz, papel, pliego, pluma, pulso, toma, trama | 24.921 |
| nodalia-ui | 11: celdas, forja, lamina, letra, luz, papel, pliego, pluma, pulso, toma, trama | 454.339 |
| nodalia-docpath | 9: forja, lienzo, luz, papel, pliego, pluma, pulso, toma, trama | 7.692 |
| nodalia-pdf | 8: celdas, forja, lamina, letra, lienzo, pliego, pluma, pulso | 302.257 |
| nodalia-xml | 8: anima, celdas, forja, lamina, letra, pluma, toma, trama | 37.799 |
| nodalia-web-api | 8: celdas, forja, lamina, letra, papel, pluma, toma, trama | 4.939 |
| nodalia-print | 7: celdas, lamina, letra, lienzo, papel, pliego, pluma | 79.567 |
| nodalia-jpeg | 7: anima, forja, lamina, letra, lienzo, pluma, toma | 50.312 |
| nodalia-window | 7: celdas, forja, letra, luz, pliego, pluma, trama | 31.650 |
| nodalia-codepage | 7: anima, celdas, forja, lamina, letra, pluma, vortia | 9.193 |
| nodalia-web-host | 7: celdas, forja, lamina, letra, papel, toma, trama | 5.217 |
| nodalia-tiff | 6: anima, forja, lamina, letra, pluma, toma | 37.745 |
| nodalia-image-codecs | 5: anima, forja, lamina, letra, pluma | 422.835 |
| nodalia-metadata | 5: anima, forja, lamina, letra, pluma | 141.504 |
| nodalia-mime | 5: anima, forja, lamina, letra, pluma | 43.825 |
| nodalia-zip | 5: anima, celdas, lamina, letra, trama | 16.740 |
| nodalia-media | 4: anima, lamina, pulso, toma | 267.189 |
| nodalia-proof | 4: forja, letra, pluma, trama | 200.860 |
| nodalia-keymap | 4: papel, pliego, pluma, trama | 155.548 |
| nodalia-font-catalog | 4: forja, letra, toma, trama | 27.599 |
| nodalia-cfb | 4: celdas, lamina, letra, toma | 21.672 |
| nodalia-video | 3: anima, lamina, toma | 1.311.914 |
| nodalia-audio | 3: anima, lamina, toma | 377.231 |
| nodalia-drawingml | 3: celdas, lamina, letra | 184.660 |
| nodalia-metafile | 3: lamina, letra, pluma | 146.298 |
| nodalia-dxf | 3: forja, pluma, vortia | 109.374 |
| nodalia-svg | 3: forja, lamina, pluma | 80.268 |
| nodalia-xlsx | 3: celdas, lamina, letra | 76.264 |
| nodalia-dds | 3: lamina, letra, pluma | 21.233 |
| nodalia-atomic | 3: letra, pliego, trama | 13.679 |
| nodalia-opc | 3: celdas, lamina, letra | 12.634 |
| nodalia-sheet | 3: celdas, lamina, letra | 4.170 |
| nodalia-quit | 3: papel, pulso, trama | 2.067 |
| nodalia-psd | 2: pluma, toma | 300.688 |
| vectorcraft-pathops | 2: lamina, pluma | 82.015 |
| nodalia-rtf | 2: lamina, letra | 71.412 |
| nodalia-xls | 2: celdas, letra | 66.778 |
| nodalia-math | 2: lamina, letra | 61.828 |
| nodalia-menu | 2: papel, trama | 52.239 |
| nodalia-stream-codecs | 2: celdas, pluma | 40.687 |
| vectorcraft-geom | 2: lamina, pluma | 40.460 |
| nodalia-html | 2: anima, letra | 34.357 |
| nodalia-font-store | 2: letra, trama | 33.400 |
| nodalia-offcrypto | 2: celdas, letra | 14.493 |
| nodalia-gif | 2: anima, pluma | 11.271 |
| nodalia-csv | 2: celdas, lamina | 8.570 |
| nodalia-jsonrpc | 2: forja, toma | 4.190 |
| nodalia-raw | 1: toma | 425.991 |
| nodalia-docx | 1: letra | 420.573 |
| toma-av1 | 1: pulso | 394.716 |
| nodalia-odf | 1: letra | 294.727 |
| nodalia-wordmodel | 1: letra | 184.174 |
| toma-interchange | 1: pulso | 152.949 |
| toma-codecs | 1: pulso | 151.528 |
| nodalia-doc-binary | 1: letra | 150.534 |
| toma-h264 | 1: pulso | 114.940 |
| nodalia-ps | 1: pluma | 108.007 |
| nodalia-prepress | 1: pliego | 105.654 |
| nodalia-timeline | 1: toma | 99.726 |
| toma-project | 1: pulso | 96.092 |
| toma-vp9 | 1: pulso | 94.177 |
| toma-hevc | 1: pulso | 88.730 |
| nodalia-affinity | 1: pluma | 81.017 |
| toma-h264enc | 1: pulso | 78.955 |
| nodalia-fig | 1: trama | 74.561 |
| toma-opus | 1: pulso | 68.655 |
| nodalia-captions | 1: toma | 65.843 |
| nodalia-cms | 1: pliego | 65.346 |
| toma-media | 1: pulso | 61.170 |
| nodalia-aaf | 1: toma | 56.033 |
| toma-dnx | 1: pulso | 54.316 |
| nodalia-exr | 1: toma | 50.603 |
| toma-aac | 1: pulso | 49.231 |
| nodalia-sketch | 1: trama | 43.036 |
| toma-mxf | 1: pulso | 42.056 |
| toma-mpeg2v | 1: pulso | 38.387 |
| nodalia-flow | 1: letra | 37.582 |
| nodalia-xfl | 1: anima | 33.466 |
| toma-vp8 | 1: pulso | 33.386 |
| toma-dng | 1: pulso | 30.891 |
| nodalia-time | 1: toma | 29.968 |
| nodalia-dwg | 1: forja | 28.555 |
| toma-prores | 1: pulso | 27.599 |
| nodalia-markdown | 1: letra | 26.416 |
| nodalia-latex | 1: letra | 25.884 |
| nodalia-lottie | 1: anima | 23.859 |
| toma-color | 1: pulso | 23.779 |
| toma-mpegts | 1: pulso | 23.596 |
| nodalia-crw | 1: luz | 22.947 |
| toma-ac3 | 1: pulso | 22.579 |
| toma-apv | 1: pulso | 21.160 |
| nodalia-eps | 1: pluma | 16.961 |
| nodalia-pluma-format | 1: pluma | 16.308 |
| nodalia-settings | 1: trama | 16.109 |
| nodalia-plotter | 1: pluma | 15.872 |
| nodalia-dpx | 1: toma | 15.761 |
| toma-frame | 1: pulso | 15.499 |
| nodalia-tga | 1: toma | 12.643 |
| toma-isobmff | 1: pulso | 12.474 |
| nodalia-penpot | 1: trama | 12.307 |
| toma-mpa | 1: pulso | 11.653 |
| nodalia-mcp-server | 1: letra | 11.630 |
| nodalia-webp | 1: anima | 11.147 |
| nodalia-jxl | 1: pluma | 10.773 |
| toma-avi | 1: pulso | 10.565 |
| nodalia-ods | 1: letra | 10.554 |
| nodalia-kiwi | 1: trama | 10.031 |
| toma-cfb | 1: pulso | 9.704 |
| nodalia-vectordrawable | 1: trama | 8.982 |
| nodalia-shx | 1: forja | 8.945 |
| nodalia-trama-format | 1: trama | 8.825 |
| nodalia-figma-rest | 1: trama | 8.428 |
| toma-time | 1: pulso | 8.415 |
| nodalia-lienzo-format | 1: lienzo | 7.118 |
| nodalia-dialogs | 1: pliego | 6.558 |
| nodalia-lamina-format | 1: lamina | 6.180 |
| toma-matroska | 1: pulso | 6.002 |
| toma-ogg | 1: pulso | 5.681 |
| nodalia-y4m | 1: toma | 5.328 |
| nodalia-ecproj-format | 1: pulso | 3.164 |
| nodalia-mcp | 1: forja | 2.527 |
| nodalia-fcproj-format | 1: toma | 2.174 |
| nodalia-control-protocol | 1: toma | 2.153 |
| toma-geom | 1: pulso | 1.981 |
| nodalia-anima-format | 1: anima | 1.861 |
| nodalia-gzip | 1: pluma | 1.593 |
| nodalia-ssip | 1: letra | 1.330 |
| nodalia-celdas-format | 1: celdas | 1.195 |
| nodalia-palette | 1: anima | 762 |
| toma-bitstream | 1: pulso | 46 |
<!-- /libraries -->

## Registro de ciclos

| Fecha | Qué | Antes | Después |
|---|---|--:|--:|
| 2026-12-24 | Fase 0: medición y comprobación en CI. Primera cifra; todavía no se ha sustituido código. | 97,1 % | 97,1 % |
| 2026-12-24 | Oleada 1, tema de Torno, en `next` (las tablas de arriba miden la rama principal y aún no lo cuentan). Torno entero; el tema solo baja del 90,8 % al 14,2 %. | 96,27 % | 96,09 % |
