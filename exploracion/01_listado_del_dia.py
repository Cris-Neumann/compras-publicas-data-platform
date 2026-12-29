"""Paso 1 de la exploración: el listado del día.

Descarga las licitaciones y órdenes de compra que tuvieron movimiento en una fecha y muestra
cuántas son, qué campos traen, cómo se reparten por estado y qué tipos de compra aparecen.
Hace solo 2 consultas a la API.

Uso (desde la raíz del repo):
    python3 exploracion/01_listado_del_dia.py --fecha 2026-12-22
"""

import argparse
import re
from collections import Counter

import api

# (nombre, endpoint, campo con el código, nombres de los estados)
SOURCES = [
    ("licitaciones", "licitaciones.json", "CodigoExterno", api.TENDER_STATUS),
    ("ordenes_de_compra", "ordenesdecompra.json", "Codigo", api.ORDER_STATUS),
]


def code_type(code: str) -> str:
    """Tipo de compra según el sufijo del código: '1002588-110-LE26' -> 'LE'."""
    return re.sub(r"\d+$", "", code.split("-")[-1])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--fecha", help="Día a consultar (AAAA-MM-DD). Por defecto, ayer.")
    day = api.parse_day(parser.parse_args().fecha)
    ticket = api.load_ticket()

    print(f"Listado del {day.isoformat()} (lo que tuvo movimiento ese día)")
    for name, endpoint, code_field, status_names in SOURCES:
        try:
            data, raw = api.get_json(endpoint, {"fecha": api.api_date(day)}, ticket)
        except api.ApiError as error:
            raise SystemExit(str(error)) from None
        path = api.day_dir(day) / f"{name}.json"
        api.save_raw(path, raw)

        rows = data.get("Listado") or []
        codes = [row[code_field] for row in rows]
        print(f"\n== {name}")
        print(f"   Filas: {len(rows)}  |  Códigos únicos: {len(set(codes))}"
              f"  |  Tamaño: {len(raw) / 1024:.0f} KB  |  Guardado en {path}")
        if not rows:
            print("   (sin datos ese día)")
            continue
        print(f"   Campos: {list(rows[0].keys())}")

        print("   Por estado:")
        for status, count in Counter(row["CodigoEstado"] for row in rows).most_common():
            label = status_names.get(status, "(no documentado)")
            print(f"      {status:>3} {label:<30} {count:>6}")

        print("   Por tipo de compra (sufijo del código):")
        for kind, count in Counter(code_type(code) for code in codes).most_common():
            print(f"      {kind:<6} {count:>6}")


if __name__ == "__main__":
    main()
