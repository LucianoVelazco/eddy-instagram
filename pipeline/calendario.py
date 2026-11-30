"""Lectura y escritura del calendario editorial (calendario/calendario.csv)."""
from __future__ import annotations

import csv
from datetime import datetime, timedelta, timezone
from pathlib import Path

from .marca import RAIZ

ARCHIVO = RAIZ / "calendario" / "calendario.csv"
CAMPOS = ["id", "fecha", "hora", "formato", "pilar", "modulo", "bondad", "titulo", "demo",
          "estado", "intentos", "media_id", "permalink", "notas"]
LIMA = timezone(timedelta(hours=-5))  # Perú no usa horario de verano

# Estados: pendiente -> aprobado -> publicado | error | pausado | vencido
# La aprobación de cada semana NO cambia este archivo: el PR agrega calendario/aprobaciones/<id>.txt
# (archivos nuevos, que nunca chocan con lo que la publicación escribe aquí). Una pieza "pendiente"
# con su archivo de aprobación en main cuenta como aprobada. "aprobado" escrito a mano también vale.
APROBACIONES = RAIZ / "calendario" / "aprobaciones"
FORMATOS_REEL = {"reel_avatar", "reel_demo", "reel_faq", "reel_antes_despues"}
FORMATOS = FORMATOS_REEL | {"carrusel", "post", "story"}


def leer(ruta: Path = ARCHIVO) -> list[dict]:
    with open(ruta, newline="", encoding="utf-8") as f:
        filas = list(csv.DictReader(f))
    for fila in filas:
        for c in CAMPOS:
            fila.setdefault(c, "")
            fila[c] = (fila[c] or "").strip()
    return filas


def guardar(filas: list[dict], ruta: Path = ARCHIVO):
    with open(ruta, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS, extrasaction="ignore")
        w.writeheader()
        w.writerows(filas)


def archivo_aprobacion(id_: str) -> Path:
    return APROBACIONES / f"{id_}.txt"


def aprobada(fila: dict) -> bool:
    """Lista para publicarse: estado "aprobado", o "pendiente" con su archivo de aprobación."""
    if fila["estado"] == "aprobado":
        return True
    return fila["estado"] in ("pendiente", "") and archivo_aprobacion(fila["id"]).exists()


def aprobar(id_: str, nota: str = ""):
    APROBACIONES.mkdir(parents=True, exist_ok=True)
    archivo_aprobacion(id_).write_text(
        "Aprobada al hacer merge del PR que agregó este archivo.\n"
        "Para frenarla antes del merge, borra este archivo en el PR.\n" + (nota + "\n" if nota else ""),
        encoding="utf-8")


def momento(fila: dict) -> datetime:
    """Fecha y hora de publicación (hora de Lima)."""
    return datetime.strptime(f"{fila['fecha']} {fila['hora'] or '19:00'}", "%Y-%m-%d %H:%M").replace(tzinfo=LIMA)


def ahora() -> datetime:
    return datetime.now(LIMA)
