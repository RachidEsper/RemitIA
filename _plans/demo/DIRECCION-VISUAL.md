# Dirección visual: el remito como columna vertebral

RemitIA se presenta como una herramienta de recepción en el mundo físico del depósito, no como otro dashboard de IA. Todo el paquete convierte la estructura del remito en lenguaje visual: lomo perforado, duplicado carbon-copy y una línea de reconciliación que cruza cada placa.

## Pasada 1: propuesta y crítica

La primera idea combinaba fondo oscuro, tarjetas de métricas y acentos por responsabilidad. Era legible, pero demasiado cercana al dashboard SaaS genérico: podía pertenecer a logística, finanzas o ciberseguridad sin cambiar nada.

Correcciones aplicadas:

- Las “tarjetas” se reemplazaron por hojas, renglones y registros propios de un remito.
- Los números 12 / 10 dejaron de ser métricas decorativas y pasaron a formar una reconciliación concreta.
- Se eliminó el brillo tecnológico disperso. El movimiento ahora sigue una sola secuencia: hoja entra → renglón se ilumina → línea viaja al catálogo → eventos forman la diferencia → escenario abre un borrador.
- Se descartaron crema + serif + terracota, negro + verde ácido y estética de diario.

## Pasada 2: sistema final

### Tokens

| Token | Hex | Uso |
|---|---|---|
| Ledger navy | `#0B1628` | Fondo operativo y tinta sobre papel |
| Paper gray | `#E7EDF1` | Remitos, fichas y texto principal |
| QVAC cyan | `#2DD4E8` | Lectura e interpretación local |
| Code green | `#4DDB9C` | Validación, eventos y cálculo |
| Human amber | `#FFC857` | Pregunta, confirmación y decisión |
| Discrepancy red | `#FF5A5F` | Diferencia y único sello de impacto |

Las combinaciones de texto principales usan paper gray sobre ledger navy o ledger navy sobre paper gray. Cyan, verde, ámbar y rojo se reservan para etiquetas grandes o trazos con contraste AA sobre el navy.

### Tipografía

| Rol | Stack local | Criterio |
|---|---|---|
| Display | `Bahnschrift SemiCondensed`, `Arial Narrow`, `Aptos Narrow`, sans-serif | Condensada y directa, como encabezado de depósito |
| Cuerpo | `Aptos`, `Segoe UI`, `Arial`, sans-serif | Lectura rápida en pantalla y captura |
| Evidencia | `Cascadia Mono`, `Consolas`, `Courier New`, monospace | SKU, tiempos, gates y trazabilidad |

Ninguna composición depende de que exista una sola fuente.

### Continuidad

Todas las placas conservan el mismo remito `R-1842` y una barra pequeña de cuatro etapas: `DOCUMENTO → INTERPRETAR → CONTROLAR → ACTUAR`. Solo la etapa actual usa color; las demás funcionan como coordenadas silenciosas.

```text
|::| R-1842  DOCUMENTO → INTERPRETAR → CONTROLAR → ACTUAR
|::| objeto físico o dato dominante de la etapa
|::| movimiento causal que prepara la placa siguiente
```

La placa de impacto concentra el único sello rojo `FALTAN 2`. Título usa foto, notebook local y recepción guiada; mapeo transforma renglones en SKU del catálogo; flujo convierte eventos en `12 − 10 = 2`; final abre el borrador desde el escenario faltante.

Timeline:

```text
|::| estado de producción + regla de evidencia
|::| 10 slots editables, sin porcentaje de “demo real”
|::| 13 beats: VO / visual / QVAC / gate / responsable
```

`|::|` representa el lomo perforado que se repite en todas las piezas.

## Firma y riesgo

La firma es la “columna vertebral de remito”: una banda perforada fija a la izquierda y una línea horizontal que reconcilia documento, interpretación y decisión. El único golpe gestual es el sello rojo inclinado `FALTAN 2`; no se repite en otras placas.

El cierre usa un fan-out contractual: exacto cierra sin reclamo; faltante abre el ejemplo numérico; sobrante indica borrador de diferencia; inesperado exige revisión humana y permite borrador grounded en los hechos del snapshot. `BORRADOR · NO ENVIADO` y `PLACA EXPLICATIVA` evitan confundir explicación con captura real o envío.

El riesgo estético es tratar un documento administrativo como arquitectura escénica. Puede sentirse severo, pero está justificado: el valor económico de RemitIA nace exactamente en ese papel imperfecto. La disciplina alrededor del sello evita que el recurso se vuelva decorativo.

## Movimiento y accesibilidad

- Una sola progresión orquestada por placa; sin partículas, loops ambientales ni efectos independientes.
- Cada progresión dura entre cuatro y siete segundos y termina en una composición estática completa.
- `Repetir animación` es un botón real con foco visible.
- Sin JavaScript, cada placa muestra la composición final completa.
- Con `prefers-reduced-motion: reduce`, los elementos aparecen sin animación.
- Las placas mantienen 16:9 y se escalan dentro de pantallas menores.

## Regla de copy

Cada elemento hace un solo trabajo: el rótulo orienta, el dato demuestra, el gate decide si una captura puede entrar al corte. No se usan precisión, ahorro, ROI, latencias, corridas ni integraciones no verificadas como decoración.
