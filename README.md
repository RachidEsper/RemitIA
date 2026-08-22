# RemitIA

RemitIA convierte un remito en una recepción guiada y mantiene el documento dentro de la máquina local. El contrato congelado de la hackathon está en `prdv4.md`.

## Estado actual

La rama `Rachid` contiene el backend FastAPI y el motor determinístico. La Web (`apps/web`) y QVAC (`services/qvac`) pertenecen a Luis y Nahuel y se integran sin cambiar los contratos del PRD v1.4.

## Requisitos

- Python 3.11
- Node.js 22.17 o superior (worker QVAC y build Web)
- Modelos QVAC descargados antes de trabajar offline
- En Windows, Vulkan 1.4 o superior

No se usa Docker ni un proveedor de IA cloud.

## Preparar la API

```bash
cd apps/api
python3.11 -m venv .venv
.venv/bin/pip install -e '.[test]'
```

## Ejecutar en desarrollo contractual

El adapter fake existe solo para desarrollar el contrato sin QVAC. Nunca debe usarse para la demo.

```bash
REMITIA_STRICT_LOCAL_AI=false REMITIA_QVAC_PROVIDER=fake ./scripts/api-dev.sh
```

En otra terminal:

```bash
apps/api/.venv/bin/pytest apps/api/tests
python3 scripts/smoke-e2e.py
```

## Ejecutar con QVAC local

QVAC debe escuchar exclusivamente en `127.0.0.1:8787` y anunciar `ready` solo después de un smoke inference real.

```bash
REMITIA_STRICT_LOCAL_AI=true REMITIA_QVAC_PROVIDER=http ./scripts/api-dev.sh
```

La API sirve en `127.0.0.1:8000` por defecto. El servicio QVAC también permanece en loopback y nunca se expone a la LAN. Si existe `apps/web/build`, FastAPI lo sirve como contenido estático. No hay CORS.

### Habilitar la demo desde un celular en la LAN

El celular y la notebook deben estar en la misma red WiFi. Para exponer únicamente FastAPI en el puerto 8000:

```bash
REMITIA_HOST=0.0.0.0 REMITIA_STRICT_LOCAL_AI=true REMITIA_QVAC_PROVIDER=http ./scripts/api-dev.sh
```

El celular abre `http://<IP-notebook>:8000`. La SPA y `/api/v1/...` comparten origen, por lo que no se configura CORS. `QVAC_BASE_URL` sigue apuntando a `http://127.0.0.1:8787` y QVAC no queda accesible desde la red.

En Windows, ejecutar PowerShell como administrador y abrir el puerto solamente para el perfil de red privada:

```powershell
New-NetFirewallRule -DisplayName "RemitIA Demo API" -Direction Inbound -Action Allow -Protocol TCP -LocalPort 8000 -Profile Private
```

Después de la demo, eliminar la regla:

```powershell
Remove-NetFirewallRule -DisplayName "RemitIA Demo API"
```

## Variables

Copiar `.env.example` únicamente como referencia. Las rutas por defecto guardan base y uploads en `runtime/`, fuera de Git. `REMITIA_STRICT_LOCAL_AI=true` aborta el arranque si el proveedor configurado es fake.

`REMITIA_HOST` controla exclusivamente el bind público de FastAPI: `127.0.0.1` por defecto y `0.0.0.0` para la demo LAN. No modifica el bind interno de QVAC.

## Verificación

Las únicas suites automatizadas P0 son:

1. reconciliación: exacto, faltante, sobrante, duplicado e inesperado;
2. whitelist de SKU: salida inventada por el modelo y unicidad del alta humana.

El smoke E2E recorre crear → procesar → responder → asignar → escanear → finalizar → reclamar → cerrar → reset dos veces.

## Troubleshooting

- `Python 3.11 required`: usar exactamente Python 3.11 para el entorno de API.
- Health `degraded`: comprobar primero `GET http://127.0.0.1:8787/internal/v1/health` y el resultado de `qvac doctor`.
- Arranque rechazado por fake: comportamiento esperado cuando `REMITIA_STRICT_LOCAL_AI=true`; configurar `REMITIA_QVAC_PROVIDER=http`.
- Upload rechazado: solo se aceptan JPG/PNG reales de hasta 12 MB; HEIC no se convierte.
- Reset no disponible: confirmar `REMITIA_DEMO_MODE=true`.

## Límites de integración pendientes

- El comando único de arranque completo se cerrará cuando `apps/web` y `services/qvac` publiquen sus comandos ejecutables; este repositorio no inventa comandos de otros owners.
- Los ejemplos bajo `contracts/` requieren acuerdo de Rachid, Luis y Nahuel. La API expone mientras tanto el OpenAPI generado en `/api/openapi.json` sin crear un contrato paralelo.
