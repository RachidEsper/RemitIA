# RemitIA: paquete visual de la demo

Este directorio prepara el video de 3:00 antes de filmar: cinco placas, diez slots de captura real, timeline, voz y reglas de evidencia. No contiene capturas de producto ni pretende reemplazarlas.

## Ruta rápida

1. Abrí `timeline-demo.html` desde el Explorador de archivos. Debe cargar con una URL `file://`.
2. Abrí cualquier placa o placeholder desde sus enlaces.
3. En cada placa, usá `Repetir animación` para reiniciar la secuencia.
4. Filmá los diez slots y marcá un gate solo después de revisar la captura real.
5. Sustituí los placeholders en el editor; no los exportes como evidencia.

No hay build, servidor, CDN ni fuentes remotas. Con JavaScript desactivado, las placas conservan una composición estática útil y el timeline mantiene sus enlaces; solo se pierde replay y persistencia del checklist.

## Inventario

| Archivo | Uso |
|---|---|
| `timeline-demo.html` | Fuente visual de los 13 beats, 180 segundos y diez gates editables |
| `guion-voz.md` | Trece bloques exactos, `vo-01.wav` a `vo-13.wav`, rótulos y notas |
| `guion-maestro.md` | Arco económico, responsabilidades, evidencia, plan e inventario |
| `DIRECCION-VISUAL.md` | Tokens, tipografía, layouts, crítica anti-template y firma |
| `placa-impacto.html` | Costo económico y reconciliación 12 / 10 / 2 |
| `placa-titulo.html` | RemitIA como recepción guiada con QVAC local |
| `placa-mapeo.html` | Catálogo cerrado, duda y alta humana |
| `placa-flujo.html` | QVAC interpreta / FastAPI valida y calcula / persona decide |
| `placa-final.html` | Escenarios exacto / faltante / sobrante / inesperado y borrador explicativo |
| `placeholder-captura.html` | Reserva reutilizable para capturas reales pendientes |
| `demo-shared.css` | Sistema visual local compartido por placas y placeholder |
| `demo-shared.js` | Replay progresivo; no es necesario para la composición estática |

## Placeholder reutilizable

Formato:

```text
placeholder-captura.html?slot=<slot>&title=<texto>&gate=<texto>&responsibility=<qvac|codigo|persona>
```

| Parámetro | Requerido | Comportamiento |
|---|---|---|
| `slot` | Sí | Usa un slug seguro. Los diez slots conocidos cargan título, evidencia, gate y responsable por defecto. |
| `title` | No | Sobrescribe el título visible; se limita y se inserta como texto. |
| `gate` | No | Sobrescribe el gate; se limita y se inserta como texto. |
| `responsibility` | No | Acepta solo `qvac`, `codigo` o `persona`. Cualquier otro valor vuelve al default. |

Ejemplo:

```text
placeholder-captura.html?slot=faltante&responsibility=codigo
```

Los parámetros nunca se insertan como HTML. Un slot inválido cae en un estado seguro y sigue mostrando `CAPTURA REAL PENDIENTE`.

## Slots y gates

| Slot | Debe filmar | Gate requerido | Responsable principal |
|---|---|---|---|
| `ready-offline` | QVAC ready y red externa desconectada | Modo estricto, modelos reales, sin fake | QVAC |
| `foto-remito` | Foto nueva de papel físico | JPG/PNG de esa corrida; no PDF | Persona |
| `ocr-evidencia` | OCR, renglones y texto original | Resultado respaldado por evidencia de la misma foto | QVAC |
| `match-directo` | SKU resuelto automáticamente | SKU real y dentro de whitelist | QVAC |
| `duda-explicita` | Pregunta, candidatos y toque | Candidatos reales; decisión persistida | QVAC |
| `alta-humana` | Alta explícita | `ACC-DUCH-01` aparece solo después de confirmar | Persona |
| `conteo` | Lecturas y cantidades | FastAPI suma eventos reales e idempotentes | Código |
| `faltante` | 12 esperados / 10 recibidos / faltan 2 | Snapshot y diferencia calculados por FastAPI | Código |
| `reclamo-grounded` | Borrador y tabla de hechos | Prosa QVAC, hechos de código, estado draft | QVAC |
| `resumen-reset` | Responsabilidades y reset | Nueva recepción limpia y repetible | Código |

## Regla de sustitución

Un placeholder es una instrucción de producción, no un mock. Para sustituirlo:

1. Filmá la corrida real.
2. Revisá el gate del slot en `timeline-demo.html`.
3. Conservá el nombre del slot en las notas del editor.
4. Reemplazá el cuadro completo por la captura aprobada.
5. Marcá el gate en el timeline solo como control local.

La casilla del timeline no prueba nada por sí sola. Si la captura no supera el gate, el placeholder sigue pendiente y el claim no entra al corte.

## Placas 16:9

- Abrir en un navegador moderno por `file://`.
- Usar pantalla completa y grabar a 1920×1080.
- Activar `Repetir animación` después de iniciar la grabación.
- El botón tiene foco visible y el movimiento respeta `prefers-reduced-motion`.
- El mismo remito `R-1842` y la barra `DOCUMENTO → INTERPRETAR → CONTROLAR → ACTUAR` conectan las cinco placas.
- La placa final explica escenarios y borrador; no sustituye la captura real de `reclamo-grounded`.

## Gate de exportación

No exportar hasta cumplir todo:

- [ ] Diez capturas reales sustituyeron los diez placeholders.
- [ ] Cada captura superó el gate indicado.
- [ ] Timeline y guion contienen las mismas trece VO y los mismos trece rótulos.
- [ ] El reclamo aparece como borrador, no como envío automático.
- [ ] Ninguna métrica, precisión, ahorro, ROI, latencia, URL o integración fue inventada.
- [ ] El cierre mantiene visibles `BORRADOR · NO ENVIADO`, `Revisión humana` y `PLACA EXPLICATIVA`.
- [ ] Corte 1920×1080, 16:9, H.264, máximo 3:00.

## Pendiente fuera del paquete

- Dos segmentos de contexto/b-roll figuran como `ASSET EXTERNO PENDIENTE`; no hay enlaces a archivos inexistentes.
- Las diez capturas, los trece audios y el corte final todavía deben producirse.
- Placeholders, placas y casillas de estado no cuentan como evidencia de ejecución.
