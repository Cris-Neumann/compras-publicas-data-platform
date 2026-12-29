"""Ayudante mínimo para consultar la API de Mercado Público durante la exploración.

- Lee el ticket desde `.env` (nunca lo muestra en pantalla).
- Hace una pausa entre consultas y reintenta si la API frena (HTTP 429).
- Guarda las respuestas crudas en `data/exploracion/` (ignorada por git).

Solo usa la biblioteca estándar de Python: no hay que instalar nada.
"""

import json
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta
from pathlib import Path

BASE_URL = "https://api.mercadopublico.cl/servicios/v1/publico/"
REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "data" / "exploracion"

# La API frena (HTTP 429) si se le pregunta muy seguido: en la exploración bastaron
# ~6 consultas con 1 s de pausa. También responde a veces HTTP 500 (falla del servidor).
# Por eso esperamos entre consultas y, ante esos errores, reintentamos.
PAUSE_SECONDS = 2
RETRY_WAITS_SECONDS = [15, 30, 60]

# Estados según la documentación oficial (https://www.chilecompra.gob.cl/api/).
TENDER_STATUS = {
    5: "Publicada",
    6: "Cerrada",
    7: "Desierta",
    8: "Adjudicada",
    18: "Revocada",
    19: "Suspendida",
}
ORDER_STATUS = {
    4: "Enviada a proveedor",
    5: "En proceso",
    6: "Aceptada",
    9: "Cancelada",
    12: "Recepción conforme",
    13: "Pendiente de recepcionar",
    14: "Recepcionada parcialmente",
    15: "Recepción conforme incompleta",
}

_last_call = 0.0


class ApiError(Exception):
    """La API no entregó la respuesta (el mensaje nunca incluye el ticket)."""


def load_ticket() -> str:
    """Devuelve el ticket guardado en `.env` como MERCADOPUBLICO_TICKET."""
    env_file = REPO_ROOT / ".env"
    if not env_file.exists():
        raise SystemExit("No encuentro el archivo .env (ver exploracion/README.md).")
    for line in env_file.read_text(encoding="utf-8").splitlines():
        key, _, value = line.partition("=")
        if key.strip() == "MERCADOPUBLICO_TICKET" and value.strip():
            return value.strip()
    raise SystemExit("El archivo .env no tiene la variable MERCADOPUBLICO_TICKET.")


def get_json(endpoint: str, params: dict, ticket: str) -> tuple[dict, bytes]:
    """Consulta un endpoint y devuelve (json, bytes crudos).

    Si la API responde 429 (frena) o 5xx (falla del servidor), espera y reintenta. Si no lo
    logra, lanza ApiError. Los mensajes nunca incluyen la URL, porque la URL lleva el ticket.
    """
    global _last_call
    url = f"{BASE_URL}{endpoint}?{urllib.parse.urlencode({**params, 'ticket': ticket})}"
    waits = iter(RETRY_WAITS_SECONDS)
    while True:
        elapsed = time.monotonic() - _last_call
        if elapsed < PAUSE_SECONDS:
            time.sleep(PAUSE_SECONDS - elapsed)
        _last_call = time.monotonic()
        try:
            with urllib.request.urlopen(url, timeout=120) as response:
                raw = response.read()
            return json.loads(raw), raw
        except urllib.error.HTTPError as error:
            status = error.code
        except urllib.error.URLError as error:
            raise ApiError(f"No pude conectar con la API: {error.reason}") from None

        if status != 429 and status < 500:
            raise ApiError(f"La API respondió HTTP {status} en {endpoint}.")
        wait = next(waits, None)
        if wait is None:
            raise ApiError(f"La API sigue respondiendo HTTP {status} en {endpoint}.")
        print(f"   La API respondió HTTP {status}. Espero {wait} s y reintento...")
        time.sleep(wait)


def parse_day(text: str | None) -> date:
    """Convierte 'AAAA-MM-DD' en fecha. Sin valor, usa el día de ayer."""
    if not text:
        return date.today() - timedelta(days=1)
    try:
        return datetime.strptime(text, "%Y-%m-%d").date()
    except ValueError:
        raise SystemExit(f"Fecha inválida: {text!r}. Usa el formato AAAA-MM-DD.") from None


def api_date(day: date) -> str:
    """La API pide la fecha como ddmmaaaa (por ejemplo, 22122026)."""
    return day.strftime("%d%m%Y")


def day_dir(day: date) -> Path:
    """Carpeta donde se guardan las respuestas de un día."""
    return DATA_DIR / day.isoformat()


def save_raw(path: Path, raw: bytes) -> None:
    """Guarda la respuesta tal cual llegó (como hará la capa Bronze)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(raw)


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))
