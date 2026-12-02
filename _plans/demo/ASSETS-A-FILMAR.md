# Assets reales a producir

Lista de todo lo que falta capturar, filmar o imprimir. El resto del video ya existe:
5 placas renderizadas a MP4 y 7 clips de b-roll generados con Veo.

Regla que atraviesa todo: **el video final va en inglés**. Eso incluye la interfaz de la app,
los papeles que aparecen en cámara y las etiquetas de las cajas. No solo la voz en off.

Formato de entrega: 1920×1080, 30 fps, sin audio. Grabá cada toma al doble del hueco
y recortá después. Cursor visible. Sin barra del navegador ni notificaciones del sistema.

---

## A. Capturas de la app — 10 slots

Todas salen de la misma corrida sobre el remito `R-1842`. No mezcles corridas: los números
tienen que ser consistentes entre el slot 7, el 8 y el 9.

### A1 · `ready-offline` — 14 s — beat 05

| Campo | Valor |
|---|---|
| Pantalla | Estado inicial de la app, banner de health |
| Qué se ve | QVAC en `ready`, modelos cargados, red externa desconectada |
| Acción | Mostrá el estado verde. Cortá el WiFi en cámara. El estado sigue en `ready`. |
| Gate | Modo estricto activo. La recepción sigue habilitada sin internet. |
| Responsable en cuadro | QVAC · inferencia local + Código · health |

Truco: el corte del WiFi tiene que verse. Un ícono de Windows que pasa a "sin conexión"
en la barra de tareas alcanza, si el resto de la barra no muestra nada privado.

### A2 · `foto-remito` — 8 s — beat 06

| Campo | Valor |
|---|---|
| Pantalla | `CameraScanner` |
| Qué se ve | El papel físico entra al cuadro de la cámara y se dispara la captura |
| Acción | Sostené el remito impreso. Encuadrá. Sacá la foto dentro de la toma. |
| Gate | JPG o PNG nuevo. Foto real, no un PDF cargado. Fuente legible. |
| Responsable en cuadro | Persona · foto |

Este slot es mitad captura de pantalla y mitad toma física. Si la app corre en la notebook,
grabá la pantalla y filmá aparte la mano con el papel. Se montan como dos cortes.

### A3 · `ocr-evidencia` — 8 s — beat 06

| Campo | Valor |
|---|---|
| Pantalla | `ProcessingScreen` → `ReviewScreen` |
| Qué se ve | Renglones estructurados, cada uno con su texto OCR original al lado |
| Acción | Abrí el detalle de un renglón. Se ve el texto fuente que lo respalda. |
| Gate | El vínculo renglón ↔ OCR tiene que ser verificable en cuadro. |
| Responsable en cuadro | QVAC · OCR |

### A4 · `match-directo` — 8 s — beat 07

| Campo | Valor |
|---|---|
| Pantalla | `ReviewScreen`, `LineCard` con `MatchBadge` |
| Qué se ve | `FM-4012` del proveedor resuelto a `PEI-FLX-40-MA` del catálogo interno |
| Acción | Scroll corto hasta el renglón. El badge muestra el match directo. |
| Gate | El SKU existe en `demo-data/catalog.json`. La API rechaza cualquier SKU ajeno. |
| Responsable en cuadro | QVAC · interpreta + FastAPI · whitelist |

### A5 · `duda-explicita` — 14 s — beat 08

| Campo | Valor |
|---|---|
| Pantalla | `ReviewScreen`, renglón ambiguo |
| Qué se ve | `MB-201` "Monoc. mesada Bilbao" sin acabado especificado |
| Acción | La app pregunta cromado o negro. Muestra los dos candidatos. La persona toca uno. |
| Gate | Candidatos reales de esa corrida. Sin confianza numérica. Evento persistido. |
| Responsable en cuadro | QVAC · pregunta + Persona · elige |

Los dos candidatos son `PEI-BIL-MC-CR` y `PEI-BIL-MC-NE`. El dedo tiene que entrar al cuadro.
Es el beat donde se demuestra que la IA no adivina, así que la elección humana es el foco.

### A6 · `alta-humana` — 11 s — beat 09

| Campo | Valor |
|---|---|
| Pantalla | `ReviewScreen` → formulario de alta |
| Qué se ve | `DH-305` "Ducha higiénica con soporte" vuelve `unmatched` |
| Acción | Abrí el alta. Cargá el SKU. Confirmá. Recién ahí aparece `ACC-DUCH-01`. |
| Gate | El SKU nuevo aparece **después** de confirmar, nunca antes como candidato. |
| Responsable en cuadro | QVAC · no sabe + Persona · crea + Código · registra |

El orden importa: si `ACC-DUCH-01` se ve antes de la confirmación, el beat miente.

### A7 · `conteo` — 8 s — beat 10

| Campo | Valor |
|---|---|
| Pantalla | `ReceivingScreen` |
| Qué se ve | Lecturas de código de barras y el contador que sube por evento aceptado |
| Acción | Escaneá 3 o 4 etiquetas seguidas. El contador cambia con cada una. |
| Gate | Cada incremento es un evento real e idempotente. FastAPI es la fuente de verdad. |
| Responsable en cuadro | FastAPI · suma + Persona · confirma |

Escaneá la etiqueta de `PEI-FLX-40-MA` varias veces: es el ítem del faltante y hay que
llegar a 10 de 12.

### A8 · `faltante` — 8 s — beat 11

| Campo | Valor |
|---|---|
| Pantalla | `SummaryScreen` |
| Qué se ve | 12 esperados · 10 recibidos · faltan 2 |
| Acción | Plano fijo del resumen. Sin movimiento de cursor. |
| Gate | Snapshot congelado. Misma recepción que los slots anteriores. Sin edición manual. |
| Responsable en cuadro | FastAPI · diferencia + Persona · finaliza |

Este es el slot que valida la placa de apertura. Si el número no calza, el video se cae.

### A9 · `reclamo-grounded` — 12 s — beat 12

| Campo | Valor |
|---|---|
| Pantalla | Borrador de reclamo |
| Qué se ve | Prosa redactada por QVAC junto a la tabla de hechos del snapshot |
| Acción | Scroll lento por el borrador. Se ven el texto y la tabla en el mismo cuadro. |
| Gate | `status: draft`. Rótulo "BORRADOR · NO ENVIADO" visible. Nada se envía. |
| Responsable en cuadro | QVAC · prosa + Código · hechos + Persona · revisa |

### A10 · `resumen-reset` — beat 13 — **sin lugar en el corte actual**

El beat 13 dura 8 s y hoy lo ocupa entera la placa final. Esta captura no entra salvo que
recortes la placa. Grabala igual como reserva: es barata y sirve si el cierre queda corto.

| Campo | Valor |
|---|---|
| Qué se ve | Fan-out exacto / faltante / sobrante / inesperado, y después un reset a recepción limpia |
| Gate | El reset tiene que ser real, no un refresh del navegador. |

---

## B. Tomas físicas — mundo real

El b-roll de contexto ya está resuelto con Veo. Estos beats no necesitan cámara:

- Beat 02 — dependencia del veterano → `clip-02`, `clip-02b`, `clip-b02c`
- Beat 03 — costo del error tardío → `clip-03`, `clip-b03a`, `clip-b03c`
- Beat 11 — cajas y remito todavía presentes → `clip-01b`

Lo único físico que falta es la mano con el papel del slot A2, y opcionalmente un plano de
apoyo de las cajas con las etiquetas pegadas para el slot A7. Ninguno necesita actor: alcanza
con tus manos y luz pareja.

---

## C. Utilería para imprimir

### C1 · Remito del proveedor — `remito-a.html`

Uno solo, en A4, al 100 % de escala. Es el papel que se fotografía en A2 y el que aparece
en mano en los cortes de apoyo.

Contenido actual: `DISTRIBUIDORA NORTE S.A.`, remito `0001-00004512`, cinco renglones.
Los tres renglones que cargan la demo:

| Código del proveedor | Descripción | Rol en el guion |
|---|---|---|
| `FM-4012` | Flexible malla acero 1/2 x 40 cm — **cant. 12** | El faltante: llegan 10 |
| `MB-201` | Monoc. mesada Bilbao | La ambigüedad: cromado o negro |
| `DH-305` | Ducha higiénica con soporte | El alta humana: `ACC-DUCH-01` |

**Hay que traducirlo al inglés antes de imprimir.** Es el papel más visible del video.
Ojo con qué se traduce: los códigos del proveedor (`FM-4012`) van tal cual, la descripción
va en inglés. Ese contraste entre el idioma del proveedor y el catálogo interno es
justamente lo que el video explica.

Envejecelo un poco antes de filmarlo: un doblez, una arruga. Un papel recién salido de la
impresora se lee como maqueta.

### C2 · Etiquetas de código de barras — `etiquetas.html`

A4, 100 % de escala, sin "ajustar a página". Cortá por la línea punteada. Pegalas planas,
sin cinta encima de las barras — la cinta rompe la lectura del escáner.

Ocho etiquetas Code 128. Las que se usan en cámara:

| SKU | Producto | Dónde |
|---|---|---|
| `PEI-FLX-40-MA` | Flexible malla acero 1/2 x 40 cm | A7 · el que se escanea 10 veces |
| `PEI-BIL-MC-CR` | Monocomando Bilbao cromado | A5 · candidato 1 |
| `PEI-BIL-MC-NE` | Monocomando Bilbao negro | A5 · candidato 2 |
| `ACC-DUCH-01` | Ducha higiénica con soporte | A6 · el alta humana |

También hay que traducir los nombres al inglés. El SKU y el número de barras no se tocan.

### C3 · Cajas

Diez cajas para el ítem del faltante, más tres o cuatro de relleno para que el plano no se
vea vacío. Cartón liso, sin marcas de supermercado ni logos legibles.

---

## D. Bloqueantes antes de poder capturar

Los diez slots dependen de que la app corra de punta a punta. Estado de hoy:

| Pieza | Dueño | Estado |
|---|---|---|
| `apps/web` | Luis | Existe. SvelteKit con las 5 pantallas y cliente mock. |
| `apps/api` | Rachid | No existe en este worktree. |
| `services/qvac` | Nahuel | No existe en este worktree. |

Además, **la interfaz está en español**. Hay strings en `LineCard.svelte`,
`ReceivingScreen.svelte` y `SummaryScreen.svelte`. Traducir la UI es trabajo de código y
bloquea las diez capturas: si grabás con la UI en español, hay que regrabar todo.

Orden que propongo:

1. Traducir la UI de `apps/web` al inglés.
2. Traducir e imprimir el remito y las etiquetas.
3. Verificar que la corrida `R-1842` cierre en 12 / 10 / faltan 2 de punta a punta.
4. Grabar los nueve slots que entran al corte, en una sola sesión y una sola corrida.
5. Grabar la mano con el papel para A2.

---

## Resumen de conteo

- 9 capturas de app que entran al corte + 1 de reserva
- 1 toma física obligatoria (mano con papel) + 1 opcional (cajas)
- 2 impresiones: remito A4 y hoja de etiquetas A4
- 3 traducciones al inglés: UI, remito, etiquetas
- 81 segundos del video final dependen de esta lista
