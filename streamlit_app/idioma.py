"""Textos del panel en español, català e inglés, y preferencias
(idioma y ayuda en pantalla) guardadas en `.cache/` junto al vault, fuera
de git. El idioma y la ayuda viven en `st.session_state` con claves
propias (`_idioma`, `_ayuda`): los widgets de Configuración tienen las
suyas, que Streamlit borra al salir de esa página."""
from __future__ import annotations

import json
import logging
import tomllib
from functools import cache
from pathlib import Path

import streamlit as st

from config.paths import home

CARPETA = Path(__file__).resolve().parent / "textos"
IDIOMAS = {"es": "Español", "ca": "Català", "en": "English"}
POR_DEFECTO = "es"

logger = logging.getLogger(__name__)


@cache
def catalogo(idioma: str) -> dict[str, str]:
    with (CARPETA / f"{idioma}.toml").open("rb") as f:
        secciones = tomllib.load(f)
    return {f"{s}.{c}": texto for s, textos in secciones.items() for c, texto in textos.items()}


def _fichero_preferencias() -> Path:
    return home() / ".cache" / "panel_preferencias.json"


def leer_preferencias() -> dict:
    try:
        datos = json.loads(_fichero_preferencias().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return datos if isinstance(datos, dict) else {}


def guardar_preferencias(idioma: str, ayuda: bool) -> None:
    ruta = _fichero_preferencias()
    ruta.parent.mkdir(parents=True, exist_ok=True)
    # Misma convención que el índice semántico: la carpeta se ignora a sí misma.
    ignorar = ruta.parent / ".gitignore"
    if not ignorar.exists():
        ignorar.write_text("*\n", encoding="utf-8")
    ruta.write_text(json.dumps({"idioma": idioma, "ayuda": ayuda}), encoding="utf-8")


def fijar() -> None:
    """Al principio de cada pasada: carga las preferencias la primera vez."""
    if "_idioma" in st.session_state:
        return
    prefs = leer_preferencias()
    idioma = prefs.get("idioma")
    st.session_state["_idioma"] = idioma if idioma in IDIOMAS else POR_DEFECTO
    st.session_state["_ayuda"] = bool(prefs.get("ayuda", True))


def idioma_actual() -> str:
    return st.session_state.get("_idioma", POR_DEFECTO)


def con_ayuda() -> bool:
    return st.session_state.get("_ayuda", True)


def t(clave: str, **huecos) -> str:
    texto = catalogo(idioma_actual()).get(clave)
    if texto is None:
        logger.warning("Falta el texto %r en %s", clave, idioma_actual())
        texto = catalogo(POR_DEFECTO).get(clave, clave)
    return texto.format(**huecos) if huecos else texto


def ayuda(texto: str) -> None:
    if con_ayuda():
        st.caption(texto)


def pista(texto: str) -> str | None:
    return texto if con_ayuda() else None
