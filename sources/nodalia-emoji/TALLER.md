# Taller de Nodalia Emoji 0.400

Los diseños de 0.400 se editan en hands.py, objects.py, heraldry.py
y signature.py. Las entradas nuevas se registran en additions.py. Se puede
trabajar sin conexión con los archivos del paquete ya descargados.

![Comparativa de U+1FAEA](specimens/U-1FAEA.svg)

La lámina muestra las coordenadas del dibujo con iluminación SVG aproximada.
Para validar la rasterización del archivo tipográfico usa las pruebas de HarfBuzz.

1. Descarga el emoji-test.txt oficial de la versión de Unicode que quieras
   estudiar. Conserva su licencia. Desde este directorio ejecuta en una rama de trabajo

       python3 atelier.py diff /ruta/emoji-test.txt propuesta

2. Revisa propuesta/queue.csv. Cada fila pide dibujar una entrada o comprobar
   otra escritura. Una baja, un cambio de cualificación o un alias sin base
   exige una migración explícita. El directorio de propuesta debe estar vacío.
   No se toca el inventario activo. Para una prueba sin cambios usa test18.txt.
3. Copia el nuevo fichero de prueba y su inventory.json a la raíz del proyecto.
   Traslada las llamadas de propuesta/draft.py a additions.py y completa cada
   dibujo antes de registrar la clave. Comienza con el contorno sobre la cuadrícula
   100 × 100, prueba la silueta a 16 px y añade los pliegues, el material y los
   reflejos a 48 y 128 px. Usa el sombreado común, la paleta de studio.py
   y las formas de signature.py. Mira palette y skin en hands.py para pieles.
   Conserva los modificadores de tono y ZWJ en las claves. Las secuencias
   con y sin FE0F normalizan a una misma clave. El compilador bloquea dibujos
   pendientes. Al incluir territorios nuevos revisa también flags.py y, si
   comparten diseño por motivos reales, las listas de duplicados de los tests.
4. Sigue las instrucciones de compilación y verificación de README.md.
   Ejecuta también

       python3 test_atelier.py
       python3 atelier.py audit
       python3 atelier.py proof "🫪 😳 🤝 🫶🏿 🇪🇸 🇵🇹 🇲🇽" proofs
       node test_review.cjs

5. Abre review/Nodalia-Emoji.html, selecciona el filtro y avanza con las
   flechas. La exportación JSON recoge los dibujos marcados durante la sesión.
   audit.csv mide cada glifo base en la edición compatible.
   Sus avisos orientan la revisión visual. No son una puntuación artística.
   Vigila las capas de COLR v0 y el número de glifos. Ambos deben caber en
   16 bits. Si un repertorio futuro rebasa el límite, hay que reorganizar
   los contornos o las ediciones antes de compilarlo.

