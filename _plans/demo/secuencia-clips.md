# RemitIA — Secuencia de clips (esqueleto de edición)

Este archivo es la lista de montaje: los 19 clips del video final, en orden, con nombre de archivo fijo.
El texto exacto de cada voz en off (VO) y de cada rótulo está en `guion-voz.md`. Acá solo se referencian.

## Carpeta de edición

Creá esta carpeta fuera del repo (por ejemplo `D:\demo-video-edit\`):

```
demo-video-edit/
├─ video/     ← los 19 clips, con los nombres exactos de la tabla
├─ audio/
│  ├─ vo/     ← vo-01.wav … vo-15.wav, más vo-02b.wav y vo-07b.wav (el número del audio = el número del clip; el 16 no lleva voz)
│  └─ musica.mp3
├─ remotion/  ← proyecto que renderiza las 4 placas a mp4
└─ export/    ← el corte final
```

## Los 19 clips

| # | Archivo | Tiempo | Fuente | Qué se ve | Audio | ¿Cuándo? |
|---|---|---|---|---|---|---|
| 01 | `01-ia-camion.mp4` | 0:00–0:06 | IA (imagen → video) | Camión de reparto llega a un local | VO-01 + música sube | **HOY** |
| 01b | `01b-ia-jorge-camion.mp4` | 0:06–0:11 | IA (imagen → video) | Jorge baja las cajas del camión: el stock entra al local por sus manos | VO-02 (arranca acá y cruza al 02) | **HOY** |
| 02 | `02-ia-jorge.mp4` | 0:11–0:18 | IA (imagen → video) | El clip de Jorge: un solo plano, cuenta cajas con remito y lápiz | VO-02 (continúa) | **HOY** |
| 02b | `02b-ia-tomas.mp4` | 0:18–0:23 | IA (imagen → video) | Mismo depósito: Tomás agarra los papeles de Jorge y no entiende nada | VO-02b | **HOY** |
| 03 | `03-ia-papeles.mp4` | 0:23–0:31 | IA (imagen → video) | Primer plano de remitos y papeles sobre un mostrador (sin pantallas) | VO-03 | **HOY** |
| 04 | `04-placa-titulo.mp4` | 0:31–0:37 | Placa (Remotion ← `placa-titulo.html`) | Logo + tagline; la voz nombra el producto sobre el logo | VO-04 + golpe musical | **HOY** |
| 05 | `05-t1-sin-internet.mp4` | 0:37–0:42 | Real (T1) | Google sin internet + app READY | VO-05 | Mañana |
| 06 | `06-t2-foto-remito.mp4` | 0:42–0:56 | Real (T2) | Manos + remito + foto desde la app | VO-06 | Mañana |
| 07 | `07-t3-procesando.mp4` | 0:56–1:04 | Real (T3) | Pantalla Procesando, salto de contador; se intercala `placa-flujo.mp4` | VO-07 | Mañana |
| 07b | `07b-placa-mapeo.mp4` | 1:04–1:16 | Placa (Remotion ← `placa-mapeo.html`) | El remito del proveedor y el catálogo de Jorge, lado a lado; el modelo traduce SKU entre los dos | VO-07b | **HOY** |
| 08 | `08-t4-foto-mala.mp4` | 1:16–1:26 | Real (T4) | Foto movida → rechazo | VO-08 | Mañana |
| 09 | `09-t5-revision.mp4` | 1:26–1:40 | Real (T5) | Pregunta del Bilbao → toque en "cromado" | VO-09 | Mañana |
| 10 | `10-t6-alta-sku.mp4` | 1:40–1:56 | Real (T6) | Alta de la ducha `ACC-DUCH-01` | VO-10 | Mañana |
| 11 | `11-t7-escaneo.mp4` | 1:56–2:14 | Real (T7) | Cámara escanea las 3 cajas iguales; contador sube | VO-11 | Mañana |
| 12 | `12-t8-confirmar.mp4` | 2:14–2:26 | Real (T8) | Modal "¿Ya contaste todo?" → confirmar | VO-12 | Mañana |
| 13 | `13-t9-reclamo.mp4` | 2:26–2:44 | Real (T9) | Reclamo con tabla de hechos, scroll lento | VO-13 | Mañana |
| 14 | `14-t10-resumen.mp4` | 2:44–2:52 | Real (T10) | Resumen + sello QVAC | VO-14 | Mañana |
| 15 | `15-ia-camion-se-va.mp4` | 2:52–2:57 | IA (imagen → video) | Jorge, contento y con el celu en la mano (pantalla nunca visible), mira irse al camión | VO-15 | **HOY** |
| 16 | `16-placa-final.mp4` | 2:57–3:00 | Placa (Remotion ← `placa-final.html`) | Tecnología QVAC de Tether: pipeline real, sin nube | Música cierra | **HOY** |

## Método: premontaje hoy, relleno mañana

La técnica es premontar el timeline completo HOY con huecos, y mañana solo reemplazar los huecos.

### Hoy

1. Creá la carpeta de edición con la estructura de arriba.
2. Grabá la voz en off completa (hoja de grabación: `guion-voz.md`). Cada bloque dos veces. Cortá en 17 archivos: `vo-01` a `vo-15`, más `vo-02b` y `vo-07b`. El número del audio es el número del clip.
3. Generá los 6 clips del b-roll con image-to-video desde las imágenes clave de `_plans/demo/img/` (pipeline y prompts en `guion-maestro.md`, prompts de video en `prompts-video.md`). Renombralos: `01`, `01b`, `02`, `02b`, `03`, `15`.
4. Bajá la música (Mixkit o Pixabay Music). Guardala como `musica.mp3`.
5. Renderizá las 4 placas: `cd D:/demo-video-edit/remotion` y `python renderizar.py`. Salen de los `.html` del repo, ya con la duración exacta (8, 11, 8 y 9 s) y el nombre de montaje puesto. No hay que grabar pantalla ni recortar.
6. Premontá: proyecto 1920×1080. Poné la música y los 17 bloques de voz en sus tiempos. Colocá los clips 01–04 (con el 01b y el 02b), el 07b, el 15 y el 16. En cada hueco T1–T10 poné un fondo negro con el nombre del clip como texto.
7. Reproducí el premontaje entero. El video ya funciona de punta a punta, con 10 huecos rotulados.

### Mañana

1. Filmá según la receta. Volcá las capturas a `video/`.
2. Recortá cada toma y renombrala `05` a `14`.
3. Reemplazá los huecos negros uno por uno. El tiempo de cada hueco ya está fijado por la voz.
4. Agregá los rótulos como texto del editor (lista en `guion-voz.md`).
5. Mirá el corte completo una vez. Exportá 1080p H.264 a `export/`.

## Regla del premontaje

La voz manda. Si una toma real dura más que su hueco, se recorta la toma, no se estira el hueco.
