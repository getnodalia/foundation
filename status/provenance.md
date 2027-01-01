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

[Coordinación de las 21 ramas next y uso de motores por aplicación](provenance/next-2026-12-31.md).
El recuento de dependencias y la medición del código heredado tienen unidades distintas.

**Medición del 2026-12-30** sobre la rama `next` de las 21 apps: **95,5 %** (línea base del 24-12:
97,1 %). De los 1,56 puntos de bajada, unos 0,9 son código heredado quitado y el resto, código nuevo
añadido, que diluye la proporción. La cifra incluye el trabajo aún sin publicar en `next`.

<!-- summary -->
| Grupo | Tokens | Heredados | % heredado |
|---|--:|--:|--:|
| Apps (bases e interfaz) | 90.562.597 | 83.504.900 | 92,2 % |
| Librerías compartidas | 9.905.221 | 9.704.841 | 98,0 % |
| Motores externos | 13.429.202 | 13.429.202 | 100,0 % |
| **Total** | 113.897.020 | 106.638.943 | 93,6 % |

| App | Tokens | Heredados | % heredado | Commit |
|---|--:|--:|--:|---|
| pluma | 16.091.526 | 15.994.204 | 99,4 % | `7495de90` |
| torno | 16.420.488 | 15.112.223 | 92,0 % | `4fe29924` |
| lienzo | 10.688.042 | 10.603.481 | 99,2 % | `f0644654` |
| pulso | 6.285.437 | 6.167.862 | 98,1 % | `a75843eb` |
| papel | 5.735.828 | 5.684.248 | 99,1 % | `0359e752` |
| trama | 4.180.845 | 4.100.414 | 98,1 % | `c77a6922` |
| luz | 4.073.578 | 4.037.410 | 99,1 % | `bd3065f2` |
| toma | 3.845.469 | 3.654.495 | 95,0 % | `f62a620b` |
| letra | 3.471.652 | 3.324.478 | 95,8 % | `bb6fc3a5` |
| pliego | 3.302.581 | 3.157.570 | 95,6 % | `51003c5d` |
| forja | 3.495.793 | 2.722.585 | 77,9 % | `fb1268f0` |
| celdas | 3.230.291 | 2.448.371 | 75,8 % | `837e59e1` |
| anima | 2.031.916 | 1.985.513 | 97,7 % | `c224c785` |
| lamina | 1.981.030 | 1.770.899 | 89,4 % | `2d2c7d6f` |
| buzon | 1.552.333 | 1.248.887 | 80,5 % | `46566e75` |
| nodalia-ui | 1.099.342 | 639.722 | 58,2 % | `2b8a33fc` |
| brujula | 949.894 | 456.010 | 48,0 % | `59c96648` |
| tienda | 324.096 | 314.507 | 97,0 % | `7c344a33` |
| vinilo | 308.299 | 80.568 | 26,1 % | `1477e272` |
| vortia | 1.619.414 | 35.408 | 2,2 % | `92476e65` |
| orbe | 1.494.157 | 1.453 | 0,1 % | `914ee128` |

| Motor | Tokens | Usado por |
|---|--:|---|
| solidcore | 11.554.789 | torno, vortia |
| cadmpeg | 0 | nadie |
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

El objetivo (2026-12-30) es que todas las apps usen NodUI, con código y motores propios, y lleguen a
la paridad industrial con sus alternativas.

Cada motor externo se sustituye **una sola vez**. El motor propio vive en un único crate y las apps
que lo necesitan lo consumen por pin, sin copiarlo, y cambian cuando pasa las pruebas de cada una.

| Sustituye a | Motor propio | Lo usan hoy | Estado (2027-01-01) |
| --- | --- | --- | --- |
| `solidcore`: núcleo geométrico, operaciones y teselado | `nodalia-brep` (Torno, `crates/brep`) | Torno, Vortia | Sin conectar; pasa 160 de 170 casos de la escalera de pruebas de Torno (2026-12-31) |
| Lectura STEP de `solidcore` | `nodalia-step` (Torno, `crates/step`) | Torno, Vortia | La lectura sigue sin conectar; lee los archivos de prueba de Torno y el sólido de 32 de los 33 del NIST (el otro solo tiene malla) y no mide volúmenes con caras de forma libre (2026-12-30). La escritura ya se usa en Torno `next` para importar FreeCAD y Rhino (2027-01-01) |
| `cadmpeg`: FCStd y 3dm | `nodalia-fcstd` y `nodalia-3dm` (Torno, `crates/fcstd` y `crates/rhino`), con el escritor STEP de `nodalia-step` | Nadie | Sustituido en Torno `next` ([torno#152](https://github.com/getnodalia/torno/pull/152)), sin publicar. Con 49 archivos reales: 724 de 725 sólidos visibles de FreeCAD, y 1350 de 1354 cuerpos de Rhino llegan a la app; 4 sólidos de un modelo los rechaza todavía el lector STEP; dos modelos pequeños de Rhino abren más despacio. Sin probar en macOS ni Windows (2027-01-01) |
| `acadrust` (DWG, a través de `nodalia-dwg`) | `forja-dwg` | Forja | Conectado en Forja (`next`) para leer: se usa cuando cubre el archivo entero (17 de 84 archivos públicos) y si no, sigue el antiguo. Lee de R2000 a R2018; faltan cotas asociativas, tablas, multidirectrices, objetos mecánicos, sólidos, versiones anteriores a R2000 y la escritura (2026-12-31) |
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
| Librería | Apps que la usan | Tokens | Heredados |
|---|---|--:|--:|
| nodalia-ui | 11: celdas, forja, lamina, letra, luz, papel, pliego, pluma, pulso, toma, trama | 416.260 | 416.260 |
| nodalia-pdf | 8: celdas, forja, lamina, letra, lienzo, pliego, pluma, pulso | 302.257 | 302.257 |
| nodalia-print | 7: celdas, lamina, letra, lienzo, papel, pliego, pluma | 79.567 | 79.567 |
| nodalia-window | 7: celdas, forja, letra, luz, pliego, pluma, trama | 31.650 | 31.650 |
| nodalia-jpeg | 7: anima, forja, lamina, letra, lienzo, pluma, toma | 21.981 | 21.981 |
| nodalia-tiff | 6: anima, forja, lamina, letra, pluma, toma | 31.012 | 31.012 |
| nodalia-image-codecs | 5: anima, forja, lamina, letra, pluma | 350.895 | 350.895 |
| nodalia-metadata | 5: anima, forja, lamina, letra, pluma | 129.181 | 129.181 |
| nodalia-media | 4: anima, lamina, pulso, toma | 267.189 | 267.189 |
| nodalia-proof | 4: forja, letra, pluma, trama | 200.860 | 200.860 |
| nodalia-keymap | 4: papel, pliego, pluma, trama | 155.548 | 155.548 |
| nodalia-font-catalog | 4: forja, letra, toma, trama | 36.725 | 36.725 |
| nodalia-cfb | 4: celdas, lamina, letra, toma | 21.672 | 21.672 |
| nodalia-video | 3: anima, lamina, toma | 1.245.357 | 1.245.357 |
| nodalia-audio | 3: anima, lamina, toma | 377.231 | 377.231 |
| nodalia-metafile | 3: lamina, letra, pluma | 146.298 | 146.298 |
| nodalia-dxf | 3: forja, pluma, vortia | 109.374 | 109.374 |
| nodalia-svg | 3: forja, lamina, pluma | 109.094 | 109.094 |
| nodalia-dds | 3: lamina, letra, pluma | 21.233 | 21.233 |
| nodalia-opc | 3: celdas, lamina, letra | 12.634 | 12.634 |
| nodalia-quit | 3: papel, pulso, trama | 2.067 | 2.067 |
| nodalia-psd | 2: pluma, toma | 300.688 | 300.688 |
| nodalia-drawingml | 2: lamina, letra | 198.737 | 198.737 |
| nodalia-xlsx | 2: lamina, letra | 130.534 | 130.534 |
| vectorcraft-pathops | 2: lamina, pluma | 82.015 | 82.015 |
| nodalia-rtf | 2: lamina, letra | 71.412 | 71.412 |
| nodalia-xls | 2: celdas, letra | 65.298 | 65.298 |
| nodalia-math | 2: lamina, letra | 61.828 | 61.828 |
| nodalia-font-store | 2: letra, trama | 56.225 | 56.225 |
| nodalia-menu | 2: papel, trama | 52.239 | 52.239 |
| nodalia-stream-codecs | 2: celdas, pluma | 40.687 | 40.687 |
| vectorcraft-geom | 2: lamina, pluma | 40.460 | 40.460 |
| nodalia-html | 2: anima, letra | 34.357 | 34.357 |
| nodalia-offcrypto | 2: celdas, letra | 14.493 | 14.493 |
| nodalia-gif | 2: anima, pluma | 11.271 | 11.271 |
| nodalia-jsonrpc | 2: forja, toma | 4.190 | 4.190 |
| nodalia-raw | 1: toma | 425.991 | 425.991 |
| nodalia-docx | 1: letra | 421.120 | 421.120 |
| toma-av1 | 1: pulso | 394.716 | 394.716 |
| nodalia-odf | 1: letra | 294.727 | 294.727 |
| nodalia-wordmodel | 1: letra | 184.174 | 184.174 |
| toma-interchange | 1: pulso | 152.949 | 152.949 |
| toma-codecs | 1: pulso | 151.528 | 151.528 |
| nodalia-doc-binary | 1: letra | 151.081 | 151.081 |
| toma-h264 | 1: pulso | 114.940 | 114.940 |
| nodalia-ps | 1: pluma | 108.007 | 108.007 |
| nodalia-prepress | 1: pliego | 105.654 | 105.654 |
| nodalia-timeline | 1: toma | 99.726 | 99.726 |
| toma-project | 1: pulso | 96.092 | 96.092 |
| toma-vp9 | 1: pulso | 94.177 | 94.177 |
| toma-hevc | 1: pulso | 88.730 | 88.730 |
| nodalia-affinity | 1: pluma | 81.017 | 81.017 |
| toma-h264enc | 1: pulso | 78.955 | 78.955 |
| nodalia-fig | 1: trama | 75.905 | 75.905 |
| toma-opus | 1: pulso | 68.655 | 68.655 |
| nodalia-captions | 1: toma | 65.843 | 65.843 |
| nodalia-cms | 1: pliego | 65.346 | 65.346 |
| toma-media | 1: pulso | 61.170 | 61.170 |
| nodalia-aaf | 1: toma | 56.033 | 56.033 |
| toma-dnx | 1: pulso | 54.316 | 54.316 |
| nodalia-exr | 1: toma | 50.603 | 50.603 |
| toma-aac | 1: pulso | 49.231 | 49.231 |
| nodalia-mime | 1: letra | 43.284 | 43.284 |
| nodalia-sketch | 1: trama | 43.036 | 43.036 |
| toma-mxf | 1: pulso | 42.056 | 42.056 |
| toma-mpeg2v | 1: pulso | 38.387 | 38.387 |
| nodalia-flow | 1: letra | 37.582 | 37.582 |
| nodalia-xfl | 1: anima | 34.209 | 34.209 |
| toma-vp8 | 1: pulso | 33.386 | 33.386 |
| toma-dng | 1: pulso | 30.891 | 30.891 |
| nodalia-time | 1: toma | 29.968 | 29.968 |
| nodalia-dwg | 1: forja | 28.555 | 28.555 |
| toma-prores | 1: pulso | 27.599 | 27.599 |
| nodalia-markdown | 1: letra | 26.416 | 26.416 |
| nodalia-latex | 1: letra | 25.884 | 25.884 |
| toma-color | 1: pulso | 23.779 | 23.779 |
| toma-mpegts | 1: pulso | 23.596 | 23.596 |
| nodalia-lottie | 1: anima | 23.407 | 23.407 |
| nodalia-crw | 1: luz | 22.947 | 22.947 |
| toma-ac3 | 1: pulso | 22.579 | 22.579 |
| toma-apv | 1: pulso | 21.160 | 21.160 |
| nodalia-eps | 1: pluma | 16.961 | 16.961 |
| nodalia-settings | 1: trama | 16.109 | 16.109 |
| nodalia-plotter | 1: pluma | 15.872 | 15.872 |
| nodalia-dpx | 1: toma | 15.761 | 15.761 |
| toma-frame | 1: pulso | 15.499 | 15.499 |
| nodalia-tga | 1: toma | 12.643 | 12.643 |
| toma-isobmff | 1: pulso | 12.474 | 12.474 |
| nodalia-penpot | 1: trama | 12.307 | 12.307 |
| toma-mpa | 1: pulso | 11.653 | 11.653 |
| nodalia-mcp-server | 1: letra | 11.630 | 11.630 |
| nodalia-ods | 1: letra | 11.291 | 11.291 |
| nodalia-webp | 1: anima | 11.147 | 11.147 |
| nodalia-jxl | 1: pluma | 10.773 | 10.773 |
| toma-avi | 1: pulso | 10.565 | 10.565 |
| nodalia-kiwi | 1: trama | 10.031 | 10.031 |
| toma-cfb | 1: pulso | 9.704 | 9.704 |
| nodalia-vectordrawable | 1: trama | 8.982 | 8.982 |
| nodalia-shx | 1: forja | 8.945 | 8.945 |
| nodalia-figma-rest | 1: trama | 8.428 | 8.428 |
| toma-time | 1: pulso | 8.415 | 8.415 |
| nodalia-trama-format | 1: trama | 8.255 | 8.255 |
| nodalia-dialogs | 1: pliego | 6.558 | 6.558 |
| toma-matroska | 1: pulso | 6.002 | 6.002 |
| toma-ogg | 1: pulso | 5.681 | 5.681 |
| nodalia-y4m | 1: toma | 5.328 | 5.328 |
| nodalia-ecproj-format | 1: pulso | 3.164 | 3.164 |
| nodalia-mcp | 1: forja | 2.527 | 2.527 |
| nodalia-fcproj-format | 1: toma | 2.174 | 2.174 |
| nodalia-control-protocol | 1: toma | 2.153 | 2.153 |
| toma-geom | 1: pulso | 1.981 | 1.981 |
| nodalia-ssip | 1: letra | 1.330 | 1.330 |
| nodalia-celdas-format | 1: celdas | 1.195 | 1.195 |
| toma-bitstream | 1: pulso | 46 | 46 |
| nodalia-anima-format | 1: anima | 2.923 | 299 |
| nodalia-atomic | 5: anima, lamina, letra, pliego, trama | 6.205 | 314 |
| nodalia-base64 | 10: anima, celdas, forja, lamina, letra, luz, papel, pluma, toma, trama | 4.338 | 0 |
| nodalia-codepage | 8: anima, celdas, forja, lamina, letra, pluma, trama, vortia | 8.980 | 4.347 |
| nodalia-csv | 2: celdas, lamina | 5.633 | 127 |
| nodalia-deflate | 11: anima, celdas, lamina, letra, lienzo, luz, papel, pliego, pluma, pulso, trama | 7.812 | 104 |
| nodalia-docpath | 9: forja, lienzo, luz, papel, pliego, pluma, pulso, toma, trama | 6.462 | 535 |
| nodalia-fonts-build | 12: celdas, forja, lamina, letra, lienzo, luz, papel, pliego, pluma, pulso, toma, trama | 13.218 | 1.247 |
| nodalia-gzip | 2: lamina, pluma | 4.056 | 122 |
| nodalia-i18n | 12: celdas, forja, lamina, letra, lienzo, luz, papel, pliego, pluma, pulso, toma, trama | 24.885 | 1.706 |
| nodalia-inflate | 12: anima, celdas, lamina, letra, lienzo, luz, papel, pliego, pluma, pulso, toma, trama | 11.912 | 165 |
| nodalia-lamina-format | 1: lamina | 6.948 | 1.069 |
| nodalia-lienzo-format | 1: lienzo | 5.632 | 511 |
| nodalia-palette | 1: anima | 1.107 | 80 |
| nodalia-pluma-format | 1: pluma | 7.569 | 1.280 |
| nodalia-raster | 5: anima, lamina, lienzo, pluma, trama | 43.284 | 514 |
| nodalia-sheet | 3: celdas, lamina, letra | 11.565 | 389 |
| nodalia-web-api | 8: celdas, forja, lamina, letra, papel, pluma, toma, trama | 2.983 | 276 |
| nodalia-web-host | 7: celdas, forja, lamina, letra, papel, toma, trama | 3.586 | 530 |
| nodalia-xml | 9: anima, celdas, forja, lamina, letra, luz, pluma, toma, trama | 23.614 | 3.493 |
| nodalia-zip | 5: anima, celdas, lamina, letra, trama | 13.844 | 223 |
| nodalia-zlib | 9: anima, lamina, letra, lienzo, luz, papel, pluma, pulso, trama | 1.155 | 0 |
<!-- /libraries -->

## Registro de ciclos

| Fecha | Qué | Antes | Después |
|---|---|--:|--:|
| 2026-12-24 | Fase 0: medición y comprobación en CI. Primera cifra; todavía no se ha sustituido código. | 97,1 % | 97,1 % |
| 2026-12-24 | Oleada 1, tema de Torno, en `next` (las tablas de arriba miden la rama principal y aún no lo cuentan). Torno entero; el tema solo baja del 90,8 % al 14,2 %. | 96,27 % | 96,09 % |
| 2027-01-01 | Oleada 3: `cadmpeg` sustituido por lectores propios de FreeCAD y Rhino, en Torno `next` ([torno#152](https://github.com/getnodalia/torno/pull/152)). Total 93,88 % → 93,63 %, Torno 92,75 % → 92,03 % y motores externos de 16,25 a 13,43 millones de tokens heredados. Las cifras de arriba son las de todos los `next` de este día. | 93,88 % | 93,63 % |
