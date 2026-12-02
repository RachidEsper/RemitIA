# RemitIA — Receta del video de demo (3:00)

Entrega: **sábado 12:00**. Hoy se prepara todo; mañana solo se filma, se edita y se sube.

---

## Ingredientes

### Fierros
- [ ] Notebook con la demo andando (FastAPI en LAN: `REMITIA_HOST=0.0.0.0`, commit `869a9a7` de Rachid).
- [ ] Android con Chrome: corre la app y escanea con la cámara.
- [ ] Segundo celu: filma las manos, las cajas y la foto al remito.
- [ ] Impresora, tijera, plasticola o cinta de papel.
- [ ] 5 cajas de cartón cerradas: las 3 iguales con stock + 1 mediana + 1 chica. Ver "Utilería" en `guion-maestro.md`.
- [ ] Lámpara o buena luz de frente.

### Imprimibles (están en `_plans/demo/`)
- [ ] `remito-a.html` → **2 copias** (protagonista + repuesto).
- [ ] `remito-b.html` → **1 copia** (remito "no visto", respaldo).
- [ ] `etiquetas.html` → **3 copias** (las 3 cajas iguales llevan la misma etiqueta del flexible).
- Imprimir al **100% de escala**, sin "ajustar a página".

### Software que tiene que estar listo (viene del otro chat)
- [ ] FE-05: escaneo por cámara en la pantalla de conteo.
- [ ] Pipeline real de punta a punta: foto → revisión → conteo → reclamo.

---

## Paso a paso — HOY (preparación)

1. Imprimí los 3 archivos con las copias indicadas.
2. Recortá las etiquetas. Pegá según el mapa de cajas de `guion-maestro.md`: el flexible en las 3 cajas iguales (3 copias), el teflón en la mediana, `ACC-DUCH-01` en la chica. Cara más grande y plana, horizontal, pegamento **solo en los bordes**. Nunca cinta transparente sobre las barras. Bilbao cromado y sifón se escanean desde la hoja, fuera de cámara.
3. En el Android activá `chrome://flags/#unsafely-treat-insecure-origin-as-secure` con `http://IP-DE-LA-NOTEBOOK:8000`. Reiniciá Chrome.
4. Probá cada etiqueta con la cámara del Android apenas la pegues.
5. Ensayo completo cronometrado: foto al remito A → revisión → conteo → reclamo. Anotá cuánto tarda el procesamiento.
6. Grabá la voz en off (hoja de grabación: `guion-voz.md`): lugar silencioso, cada bloque dos veces.

---

## Paso a paso — MAÑANA (filmación)

Regla: **el flujo de la app se captura con el grabador de pantalla del Android** (activá "mostrar toques"). El segundo celu filma solo lo físico. La edición corta esperas; nunca inventa estado.

1. Android: No molestar activado, brillo al máximo, batería cargada.
2. Filmá primero la **toma de la foto mala** (recepción aparte): foto movida al remito A → pantalla de rechazo.
3. Después una **pasada real completa** con el grabador de pantalla prendido todo el tiempo:
   - Foto al remito A (el segundo celu filma las manos en simultáneo).
   - Revisión: elegí **cromado** en la pregunta del Bilbao; dá de alta la ducha con SKU exacto **`ACC-DUCH-01`**.
   - Conteo: filmá 4 o 5 escaneos vistosos; completá el resto fuera de cámara (mismo estado real).
   - Finalizar → reclamo → resumen → reset.
4. Toma extra: pestaña con google.com **sin internet** al lado de la app con banner READY.

### Conteo guionado (los números tienen que dar esto)

| Caja | Remito dice | Escaneás | Resultado |
|---|---|---|---|
| Cinta teflón | 6 | 6 | completo |
| Bilbao cromado | 4 | 4 | completo |
| Ducha higiénica (`ACC-DUCH-01`) | 2 | 2 | completo |
| Flexible malla 40cm | 12 | **10** | **faltan 2 → reclamo** |
| Sifón botella | 3 | 3 | completo |

Escanear la misma caja N veces vale por N unidades.

---

## Guion de edición (cortes, voz y rótulos)

La tabla que vivía acá se movió. Los tiempos, las escenas, la voz y los rótulos viven en `timeline-demo.html` (el mapa del video). El texto para grabar y la lista de rótulos están en `guion-voz.md`. El orden de montaje y el método del premontaje están en `secuencia-clips.md`.

---

## Paso a paso — MAÑANA (edición y entrega)

1. Reemplazá los huecos del premontaje con las tomas filmadas (método en `secuencia-clips.md`). Las capturas verticales van centradas sobre el lienzo 16:9.
2. Pegá la voz en off y los rótulos de cada corte.
3. Mirá el video completo una vez: ¿dura 3:00 o menos? ¿Se entiende sin audio?
4. Exportá y subí la submission. **Buffer de 30 minutos antes de las 12:00: intocable.**

## Regla de oro

El video edita esperas, **nunca falsifica una capacidad**. Todo lo que se ve en pantalla pasó de verdad en la notebook.
