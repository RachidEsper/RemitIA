# Handoff — Backend Rachid P0

Fecha: 2026-08-22

## Referencias

- Backend determinístico: `c7aed22`
- Runbook y smoke E2E: `0a69438`
- Issues: #6, #7, #8, #9, #10 y #11

## Verificación ejecutada

Entorno de verificación: Python 3.12.13 provisto por el runtime local de Codex. El gate final del PRD requiere fijar Python 3.11 en la máquina de demo.

```bash
apps/api/.venv/bin/pytest apps/api/tests -q
```

Resultado actual: `7 passed`.

```bash
apps/api/.venv/bin/python -m compileall -q apps/api/remitia_api apps/api/tests scripts/smoke-e2e.py
bash -n scripts/api-dev.sh scripts/reset-demo.sh
git diff --check
```

Resultado: sin errores.

```bash
REMITIA_STRICT_LOCAL_AI=false REMITIA_QVAC_PROVIDER=fake ./scripts/api-dev.sh
python3 scripts/smoke-e2e.py
```

Resultado final:

```json
{"status":"ok","reception_id":"rec_1479ab5e8dc04accbe5a","claim_id":"claim_e758755ff0c94d9da034"}
```

El smoke recorrió crear, procesar, responder, asignar, escanear, finalizar, reclamar, cerrar y resetear dos veces.

### Bind LAN de FastAPI

Default seguro:

```bash
env -u REMITIA_HOST ./scripts/api-dev.sh
```

Resultado: Uvicorn informó `http://127.0.0.1:8000`; `GET /api/v1/health` respondió `200 ready`.

Modo demo LAN:

```bash
REMITIA_HOST=0.0.0.0 ./scripts/api-dev.sh
curl --fail --silent http://192.168.100.56:8000/api/v1/health
```

Resultado: Uvicorn informó `http://0.0.0.0:8000` y el health respondió `200 ready` mediante la IP no-loopback de la notebook. `ss -ltn` mostró `0.0.0.0:8000` y ninguna escucha en el puerto `8787`. La regla de Windows Firewall quedó documentada pero no se ejecutó en este entorno Linux.

Verificación negativa de modo estricto:

```bash
REMITIA_STRICT_LOCAL_AI=true REMITIA_QVAC_PROVIDER=fake apps/api/.venv/bin/python -c 'from remitia_api.main import app'
```

Resultado: el proceso aborta con `RuntimeError`, como exige el contrato.

## Variables materializadas

- `QVAC_BASE_URL`
- `REMITIA_DB_PATH`
- `REMITIA_UPLOAD_DIR`
- `REMITIA_DEMO_MODE`
- `REMITIA_STRICT_LOCAL_AI`
- `REMITIA_QVAC_PROVIDER` (selector interno `fake` o `http`; strict rechaza `fake`)
- `REMITIA_HOST` (`127.0.0.1` por defecto; `0.0.0.0` habilita el acceso LAN solo a FastAPI)
- timeouts internos fijados por el PRD: extracción 60 s; matching, claim y health 20 s
- variables QVAC contractuales incluidas en `.env.example`, consumidas por el componente de Nahuel

## Limitaciones y dependencias

- `apps/web` todavía no existe en esta rama; no se pudo verificar el build estático de Luis.
- `services/qvac` todavía no existe en esta rama; el adapter HTTP está implementado, pero no se pudo ejecutar inferencia QVAC real.
- No se creó `contracts/`: `AGENTS.md` exige acuerdo de Rachid, Luis y Nahuel para cualquier cambio allí. El OpenAPI generado está disponible en `/api/openapi.json`.
- No se inventó un comando de arranque para Web o QVAC. El comando único de demo se completa cuando sus owners publiquen comandos ejecutables.
- La validación se hizo con Python 3.12 por disponibilidad local; la máquina final debe usar Python 3.11 y pasar nuevamente las mismas verificaciones.
