# RemitIA: hoja de grabación de voz

Este guion y `timeline-demo.html` deben coincidir literalmente. Si cambia una frase o un rótulo, se actualizan ambos antes de grabar.

## Cómo grabar

1. Grabá en un lugar silencioso, con el micrófono a distancia constante.
2. Hacé dos tomas completas de cada bloque y guardá solo la elegida.
3. Usá los nombres `vo-01.wav` a `vo-13.wav`.
4. Terminá dentro del hueco indicado. No aceleres la última frase para entrar.
5. Leé en español neutro, con energía contenida: problema económico primero, prueba técnica después.

## Los 13 bloques

| # | Audio | Tiempo | Duración | Voz exacta | Rótulo exacto | Tono | Nota de grabación |
|---|---|---|---:|---|---|---|---|
| 01 | `vo-01.wav` | 0:00–0:15 | 15 s | Un remito mal recibido no termina en un papel. Termina en stock equivocado, horas de retrabajo, reclamos débiles y dinero que el negocio termina absorbiendo. Acá faltan dos unidades. Y todavía estamos a tiempo de reclamarlas. | FALTAN 2. AHORA. | Urgente, sin dramatizar. | Pausa breve después de “papel”. Golpe claro en “faltan dos”. |
| 02 | `vo-02.wav` | 0:15–0:33 | 18 s | En este depósito, recibir mercadería depende de una sola persona: la que conoce cada proveedor, cada abreviatura y cada SKU de memoria. Si no está, el empleado nuevo se detiene. Y si está, tiene que abandonar otra tarea para ayudarlo. | EL CONOCIMIENTO VIVE EN UNA PERSONA | Observacional. | No caricaturizar al veterano; el problema es la dependencia. |
| 03 | `vo-03.wav` | 0:33–0:48 | 15 s | Cada duda demora la recepción. Cada error contamina el stock. Y cuando el faltante aparece días después, el camión ya se fue, la evidencia se perdió y el reclamo puede volverse irreclamable. | ERROR TARDE = PÉRDIDA | Firme. | Marcar el ritmo con las dos primeras frases cortas. |
| 04 | `vo-04.wav` | 0:48–1:00 | 12 s | Por eso creamos RemitIA: un agente local que convierte cualquier remito en una recepción guiada, para que una persona nueva pueda trabajar con el criterio de un veterano. | RECEPCIÓN GUIADA POR IA LOCAL | Resolutivo. | RemitIA es “recepción guiada”, no un sistema de conteo de stock. |
| 05 | `vo-05.wav` | 1:00–1:14 | 14 s | La inteligencia corre en la notebook del depósito con QVAC. Sin nube, sin claves API y sin enviar documentos comerciales fuera del negocio. Incluso sin internet, la recepción continúa. | QVAC LOCAL · SIN NUBE | Seguro, concreto. | Separar “Sin nube” con una pausa breve. No sobreactuar la marca. |
| 06 | `vo-06.wav` | 1:14–1:30 | 16 s | Esta es una foto nueva de un remito real, no un PDF preparado. QVAC realiza OCR local, estructura cada renglón y conserva el texto original que respalda el resultado. | UNA FOTO · UNA CORRIDA REAL | Demostrativo. | Acentuar “foto nueva” y “texto original”. |
| 07 | `vo-07.wav` | 1:30–1:46 | 16 s | Después interpreta el lenguaje del proveedor y lo relaciona con el catálogo interno. Pero trabaja dentro de límites estrictos: solo puede seleccionar entre los SKU que recibió de FastAPI. | CATÁLOGO CERRADO | Técnico, simple. | Pausa antes de “solo puede seleccionar”. |
| 08 | `vo-08.wav` | 1:46–2:00 | 14 s | Cuando la información no alcanza, RemitIA no adivina. Explica la duda, presenta los candidatos y pide una decisión concreta. La velocidad nunca se compra con una alucinación. | LA IA HONESTA PREGUNTA | Calmo y categórico. | “No adivina” es la idea central; no acelerar el cierre. |
| 09 | `vo-09.wav` | 2:00–2:11 | 11 s | Y si el producto no existe en el catálogo, el modelo tampoco lo inventa. La persona lo asigna o lo crea mediante una acción explícita que queda registrada. | EL MODELO NO INVENTA SKU | Directo. | Dar peso a “la persona” y “queda registrada”. |
| 10 | `vo-10.wav` | 2:11–2:27 | 16 s | Ahora contamos lo recibido. Cada lectura genera un evento y FastAPI suma y recalcula. La IA interpreta lenguaje; no decide cantidades, no calcula diferencias y no modifica el stock por su cuenta. | LA IA NO CUENTA · EL CÓDIGO SÍ | Didáctico, preciso. | Enumerar las tres negaciones sin correr. |
| 11 | `vo-11.wav` | 2:27–2:40 | 13 s | El remito esperaba doce flexibles. Llegaron diez. El faltante aparece mientras las cajas, el chofer y la evidencia todavía están presentes. | 12 ESPERADOS · 10 RECIBIDOS | Contenido, con urgencia. | Pausa completa entre “doce” y “diez”. |
| 12 | `vo-12.wav` | 2:40–2:52 | 12 s | QVAC redacta el reclamo. Pero cada producto, cada cantidad y cada diferencia provienen del snapshot validado por código. El empleado revisa y confirma antes de enviarlo. | PROSA IA · HECHOS EN CÓDIGO | Transparente. | Contrastar “redacta” con “provienen del snapshot”. |
| 13 | `vo-13.wav` | 2:52–3:00 | 8 s | RemitIA no reemplaza personas. Reemplaza la dependencia del experto en esta tarea. QVAC interpreta. El código valida y calcula. La persona decide. | INTERPRETA · CALCULA · DECIDE | Cierre firme, sin apuro. | Tres golpes finales: QVAC, código, persona. |

## Control antes de editar

- [ ] Los 13 archivos usan nombres simples de `vo-01.wav` a `vo-13.wav`.
- [ ] Cada toma termina dentro de su duración.
- [ ] Las palabras QVAC, FastAPI y SKU se pronuncian de forma consistente.
- [ ] La voz exacta y los 13 rótulos coinciden con `timeline-demo.html`.
- [ ] No se agregó una promesa, métrica o capacidad durante la grabación.
