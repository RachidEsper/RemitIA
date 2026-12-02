# RemitIA: guion maestro del video de 3:00

El video debe hacer visible una sola transformación: una persona nueva recibe un remito imperfecto sin depender de que el veterano esté disponible, y detecta un faltante cuando todavía puede sostener el reclamo con evidencia.

## Fuentes de verdad

| Decisión | Fuente |
|---|---|
| Tiempos, orden, visual, rótulo y gate | `timeline-demo.html` |
| Voz exacta y dirección de locución | `guion-voz.md` |
| Sistema visual | `DIRECCION-VISUAL.md` |
| Contrato de producto | `prdv4.md` del worktree fuente |

El timeline y el guion de voz deben coincidir literalmente. Este documento organiza producción; no reemplaza esos textos.

## Arco económico

| Acto | Tiempo | Trabajo narrativo |
|---|---|---|
| El costo | 0:00–0:48 | Un error de recepción contamina stock, genera retrabajo, debilita el reclamo y puede convertirse en pérdida. La dependencia del veterano es el cuello de botella de esta tarea. |
| La respuesta | 0:48–1:14 | RemitIA se define como recepción guiada por IA local, ejecutada con QVAC en la notebook del depósito. |
| La prueba | 1:14–2:52 | Foto nueva, OCR con evidencia, catálogo cerrado, duda explícita, alta humana, conteo determinístico, faltante y borrador grounded. |
| La memoria | 2:52–3:00 | QVAC interpreta. El código valida y calcula. La persona decide. |

## Responsabilidades

| Actor | Hace | No hace |
|---|---|---|
| QVAC | OCR local, estructura renglones, interpreta entre candidatos recibidos, formula la duda y redacta prosa | No inventa SKU, no emite confianza numérica propia, no suma, no calcula diferencias y no cambia estados de negocio |
| FastAPI | Valida MIME y schemas, produce shortlist/scores, aplica whitelist y umbrales, registra eventos, cuenta, calcula, congela snapshot y controla estados | No delega aritmética ni validez del catálogo al modelo |
| Persona | Toma la foto, resuelve dudas, asigna o crea SKU, confirma el conteo y revisa el borrador | No queda reemplazada ni pierde la decisión final |

El reclamo es un borrador. QVAC redacta prosa; los productos, cantidades y diferencias salen del snapshot validado por código. No se muestra envío automático.

## Regla de evidencia

1. El b-roll ilustra contexto; nunca demuestra producto.
2. Una placa explica una idea; nunca cuenta como captura del sistema.
3. Un placeholder reserva un plano; nunca cuenta como evidencia.
4. Solo una captura real de la corrida, aprobada contra su gate, puede reemplazar un placeholder en el corte.
5. La edición puede recortar espera muerta, pero no alterar orden causal, estado, cantidad ni resultado.
6. Si un gate falla, se elimina o reescribe el claim según la kill list del PRD. Nunca se rellena con UI ficticia.

## Plan visual

| Fuente | Uso | Estado | Regla |
|---|---|---|---|
| Contexto / b-roll | Beats 02 y 03: dependencia y costo tardío | `ASSET EXTERNO PENDIENTE` | Sin UI, pantallas, logos o texto legible. Si se genera con IA, queda identificado en producción y nunca representa el producto. |
| Placas HTML | Impacto, título, mapeo, responsabilidades y cierre | Preparadas | Explican; no prueban ejecución. Se graban a 1920×1080. |
| Capturas reales | Diez slots desde ready/offline hasta resumen/reset | Pendientes | Cada toma debe superar el gate definido en timeline y placeholder. |
| Voz | Trece bloques | Pendiente de grabación | `vo-01.wav` a `vo-13.wav`; el audio manda el ritmo. |

## Cinco placas

| Archivo | Rol |
|---|---|
| `placa-impacto.html` | Hook 12 esperados / 10 recibidos / faltan 2 y costo de descubrir tarde |
| `placa-titulo.html` | RemitIA como recepción guiada con QVAC local |
| `placa-mapeo.html` | Catálogo cerrado, duda explícita y alta humana posterior |
| `placa-flujo.html` | Separación QVAC / FastAPI / persona |
| `placa-final.html` | Escenarios contractuales que abren un borrador explicativo y cierre de responsabilidades |

Las cinco placas siguen el mismo remito `R-1842` y la barra `DOCUMENTO → INTERPRETAR → CONTROLAR → ACTUAR`. La continuidad de movimiento es causal: hoja entra, renglón se ilumina, línea viaja al catálogo, eventos forman la diferencia y el escenario abre el borrador.

En el cierre, exacto termina `closed` sin reclamo. Faltante, sobrante e inesperado muestran una salida de diferencia; la prosa numérica visible usa el faltante `12 / 10 / 2`, y el inesperado queda sujeto a revisión humana con borrador grounded en sus hechos.

## Diez capturas

| Slot | Momento visible | Gate mínimo |
|---|---|---|
| `ready-offline` | QVAC ready con red externa desconectada | Modo estricto, modelos reales y recepción habilitada |
| `foto-remito` | Foto nueva de papel físico | JPG/PNG de esa corrida; no PDF preparado |
| `ocr-evidencia` | OCR, renglones y texto fuente | QVAC real y vínculo con la evidencia original |
| `match-directo` | Línea resuelta sola | SKU existente y validado por whitelist |
| `duda-explicita` | Pregunta y candidatos | Candidatos reales; selección humana persistida |
| `alta-humana` | Sin candidato → alta | `ACC-DUCH-01` solo después de acción explícita |
| `conteo` | Lecturas y eventos | FastAPI suma; cada lectura aceptada deja evento |
| `faltante` | 12 / 10 / 2 | Snapshot congelado y diferencia de FastAPI |
| `reclamo-grounded` | Borrador y tabla de hechos | Prosa QVAC; hechos en código; estado draft |
| `resumen-reset` | Responsabilidades y nueva recepción | Cierre, reset y estado inicial repetible |

## Inventario preparado

| Grupo | Archivos |
|---|---|
| Dirección | `DIRECCION-VISUAL.md` |
| Producción | `timeline-demo.html`, `guion-voz.md`, `guion-maestro.md`, `README.md` |
| Placas | `placa-impacto.html`, `placa-titulo.html`, `placa-mapeo.html`, `placa-flujo.html`, `placa-final.html` |
| Reserva de evidencia | `placeholder-captura.html` |
| Recursos locales | `demo-shared.css`, `demo-shared.js` |

No se incluyen videos, capturas reales, b-roll ni audios. Se producen después y permanecen fuera de este paquete hasta superar sus gates.

## Checklist antes de filmar

- [ ] Abrir las cinco placas por `file://` y probar `Repetir animación`.
- [ ] Confirmar que el catálogo usado en cámara es `demo-main`.
- [ ] Preparar un remito sanitizado con flujo directo, ambiguo y sin candidato.
- [ ] Activar modo estricto y verificar QVAC real antes de grabar.
- [ ] Resetear la demo y partir de un estado conocido.
- [ ] Completar plan de b-roll sin mostrar UI del producto.

## Checklist durante la corrida

- [ ] Mantener una misma recepción desde foto hasta reclamo.
- [ ] Conservar el texto original detrás de cada resultado OCR.
- [ ] Mostrar la duda antes de la decisión humana.
- [ ] Mostrar `ACC-DUCH-01` solo después del alta humana.
- [ ] Mantener visibles eventos y cantidades suficientes para verificar el 12 / 10 / 2.
- [ ] Mostrar “borrador listo”, nunca “enviado”.
- [ ] Filmar cierre, reset y comienzo limpio de la siguiente corrida.

## Checklist de corte final

- [ ] Duración total igual o menor a 3:00; esta versión ocupa exactamente 3:00.
- [ ] Las trece VO y los trece rótulos coinciden con el timeline.
- [ ] Los diez placeholders fueron sustituidos por capturas reales aprobadas.
- [ ] Ninguna placa o captura ficticia se presenta como evidencia.
- [ ] La placa final conserva `BORRADOR · NO ENVIADO`, `Revisión humana` y `PLACA EXPLICATIVA`.
- [ ] Exportación 1920×1080, 16:9, H.264.
