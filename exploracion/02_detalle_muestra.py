"""Paso 2 de la exploración: el detalle de una muestra.

El listado del día trae pocos campos; el detalle completo se pide compra por compra. Este
script toma una compra por cada estado del listado (paso 1), descarga su detalle y muestra:
- la estructura del detalle (qué campos y bloques trae, con su tipo, sin mostrar valores);
- cuándo se creó cada compra, para ver que el listado es "lo que tuvo movimiento ese día".

Hace unas 10 consultas a la API. Si un detalle ya está descargado, no lo vuelve a pedir.

Uso (desde la raíz del repo, después del paso 1):
    python3 exploracion/02_detalle_muestra.py --fecha 2026-12-22
"""

import argparse

import api

# (nombre, endpoint, campo con el código, campo con la fecha de creación)
SOURCES = [
    ("licitaciones", "licitaciones.json", "CodigoExterno", "FechaCreacion"),
    ("ordenes_de_compra", "ordenesdecompra.json", "Codigo", "FechaCreacion"),
]


def structure(value, indent: int = 1) -> list[str]:
    """Describe la forma de un JSON: nombre y tipo de cada campo, sin sus valores."""
    lines = []
    if isinstance(value, list):
        return structure(value[0], indent) if value else lines
    for key, item in value.items():
        pad = "   " * indent
        if isinstance(item, dict):
            lines.append(f"{pad}{key}: bloque")
            lines.extend(structure(item, indent + 1))
        elif isinstance(item, list):
            lines.append(f"{pad}{key}: lista de {len(item)}")
            lines.extend(structure(item, indent + 1))
        else:
            lines.append(f"{pad}{key}: {type(item).__name__ if item is not None else 'null'}")
    return lines


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--fecha", help="Día del listado (AAAA-MM-DD). Por defecto, ayer.")
    day = api.parse_day(parser.parse_args().fecha)
    ticket = api.load_ticket()

    for name, endpoint, code_field, created_field in SOURCES:
        listing_path = api.day_dir(day) / f"{name}.json"
        if not listing_path.exists():
            raise SystemExit(f"Falta {listing_path}. Ejecuta primero 01_listado_del_dia.py.")
        rows = api.load_json(listing_path).get("Listado") or []

        # Una compra por cada estado: así la muestra cubre casos distintos.
        sample = {}
        for row in rows:
            sample.setdefault(row["CodigoEstado"], row[code_field])

        print(f"\n######## {name}: {len(sample)} compras de muestra (una por estado)")
        shown_structure = False
        for code in sample.values():
            path = api.day_dir(day) / "detalle" / name / f"{code}.json"
            if path.exists():
                detail = api.load_json(path)
            else:
                try:
                    detail, raw = api.get_json(endpoint, {"codigo": code}, ticket)
                except api.ApiError as error:
                    # Una compra que falla no detiene la exploración: se anota y se sigue.
                    print(f"   {code:<22} NO SE PUDO DESCARGAR: {error}")
                    continue
                api.save_raw(path, raw)
            item = (detail.get("Listado") or [{}])[0]

            if not shown_structure:
                shown_structure = True
                print(f"\nEstructura del detalle (ejemplo {code}):")
                print("\n".join(structure(item)))
                print()
            created = (item.get("Fechas") or {}).get(created_field) or "?"
            note = "" if created.startswith(day.isoformat()) else "  <- creada antes del día"
            print(f"   {code:<22} estado: {item.get('Estado')!s:<22} creada: {created[:10]}{note}")


if __name__ == "__main__":
    main()
