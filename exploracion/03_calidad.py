"""Paso 3 de la exploración: revisión de calidad.

Revisa los archivos que descargaron los pasos 1 y 2, **sin consultar la API**, y cuenta los
problemas típicos que tendrá que limpiar la capa Silver:
- códigos repetidos y estados no documentados en el listado;
- nulos, textos vacíos, espacios sobrantes y números guardados como texto;
- fechas sin zona horaria o con distinta cantidad de decimales;
- campos que cambian de tipo entre licitaciones y órdenes de compra;
- campos que pueden traer datos personales (solo cuenta cuántos, nunca muestra valores).

Uso (desde la raíz del repo, después de los pasos 1 y 2):
    python3 exploracion/03_calidad.py --fecha 2026-12-22
"""

import argparse
import re
from collections import Counter, defaultdict

import api

SOURCES = [
    ("licitaciones", "CodigoExterno", api.TENDER_STATUS),
    ("ordenes_de_compra", "Codigo", api.ORDER_STATUS),
]
NUMBER_AS_TEXT = re.compile(r"^-?\d+(\.\d+)?$")
DATE_WITHOUT_ZONE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.(\d+))?$")
# Campos que traen (o pueden traer) datos de personas. El RUT de un proveedor puede ser el
# de una persona natural, por eso también se cuenta.
PERSONAL_FIELDS = {
    "RutUsuario", "NombreUsuario", "CargoUsuario",
    "NombreContacto", "CargoContacto", "FonoContacto", "MailContacto",
    "NombreResponsablePago", "EmailResponsablePago",
    "NombreResponsableContrato", "EmailResponsableContrato", "FonoResponsableContrato",
    "RutProveedor", "RutSucursal",
}


def leaves(value, path: str = ""):
    """Recorre un JSON y entrega (ruta, valor) de cada campo final. Las listas se marcan con []."""
    if isinstance(value, dict):
        for key, item in value.items():
            yield from leaves(item, f"{path}.{key}" if path else key)
    elif isinstance(value, list):
        for item in value:
            yield from leaves(item, f"{path}[]")
    else:
        yield path, value


def check_listing(day, name: str, code_field: str, status_names: dict) -> None:
    rows = api.load_json(api.day_dir(day) / f"{name}.json").get("Listado") or []
    repeated = {code: n for code, n in Counter(r[code_field] for r in rows).items() if n > 1}
    unknown = Counter(r["CodigoEstado"] for r in rows if r["CodigoEstado"] not in status_names)
    print(f"\n== Listado de {name}: {len(rows)} filas")
    print(f"   Códigos repetidos: {len(repeated)} {list(repeated)[:5]}")
    print(f"   Estados no documentados: {dict(unknown) or 'ninguno'}")
    for field in rows[0] if rows else []:
        nulls = sum(r.get(field) is None for r in rows)
        empties = sum(r.get(field) == "" for r in rows)
        if nulls or empties:
            print(f"   {field}: {nulls} nulos, {empties} vacíos")


def check_details(day, name: str) -> dict[str, set[str]]:
    """Revisa los detalles descargados y devuelve los tipos vistos en cada campo."""
    files = sorted((api.day_dir(day) / "detalle" / name).glob("*.json"))
    stats = defaultdict(Counter)
    types_by_path = defaultdict(set)
    for file in files:
        for item in api.load_json(file).get("Listado") or []:
            for path, value in leaves(item):
                s = stats[path]
                s["tipo:" + (type(value).__name__ if value is not None else "null")] += 1
                types_by_path[path].add(type(value).__name__)
                if not isinstance(value, str):
                    continue
                if value == "":
                    s["vacío"] += 1
                elif value != value.strip():
                    s["espacios sobrantes"] += 1
                elif NUMBER_AS_TEXT.match(value):
                    s["número como texto"] += 1
                elif match := DATE_WITHOUT_ZONE.match(value):
                    s["fecha sin zona horaria"] += 1
                    s[f"decimales:{len(match.group(2) or '')}"] += 1

    print(f"\n== Detalle de {name}: {len(files)} archivos, {len(stats)} campos distintos")
    for path, s in stats.items():
        types = sorted(k[5:] for k in s if k.startswith("tipo:"))
        problems = [f"{k}: {v}" for k, v in s.items() if not k.startswith(("tipo:", "decimales:"))]
        decimals = sorted(k[10:] for k in s if k.startswith("decimales:"))
        if len(decimals) > 1:
            problems.append(f"decimales distintos: {', '.join(decimals)}")
        if len([t for t in types if t != "null"]) > 1:
            problems.append(f"varios tipos: {', '.join(types)}")
        if problems:
            print(f"   {path:<45} {' | '.join(problems)}")

    print("   Posibles datos personales (cuántas veces vienen con valor; no se muestran):")
    for path in stats:
        if path.split(".")[-1] in PERSONAL_FIELDS:
            filled = stats[path]["tipo:str"] - stats[path]["vacío"]
            if filled:
                print(f"      {path:<42} {filled}")
    return types_by_path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--fecha", help="Día revisado (AAAA-MM-DD). Por defecto, ayer.")
    day = api.parse_day(parser.parse_args().fecha)
    if not api.day_dir(day).exists():
        raise SystemExit(f"No hay datos para {day}. Ejecuta primero los pasos 1 y 2.")

    types = {}
    for name, code_field, status_names in SOURCES:
        check_listing(day, name, code_field, status_names)
        types[name] = check_details(day, name)

    print("\n== Campos que están en ambas fuentes, pero con distinto tipo")
    tenders, orders = types["licitaciones"], types["ordenes_de_compra"]
    for path in sorted(tenders.keys() & orders.keys()):
        a, b = tenders[path] - {"NoneType"}, orders[path] - {"NoneType"}
        if a and b and a != b:
            print(f"   {path}: licitaciones={sorted(a)} órdenes={sorted(b)}")


if __name__ == "__main__":
    main()
