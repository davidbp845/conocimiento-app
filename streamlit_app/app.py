"""Panel de visualización, búsqueda, chat y resumen de documentos/páginas
web de vault_out/. Lee/escribe directamente con
RepositorioNotasFilesystem — no pasa por ningún backend HTTP (ver
"streamlit_app/" en README.md). Esta entrada solo monta el menú; cada
apartado vive en `app_pages/`, y las piezas comunes en `comun.py`
(casos de uso reusados del dominio) e `idioma.py` (textos en
`textos/*.toml`)."""
from __future__ import annotations

import logging
import sys
import time
from pathlib import Path

# Permite `streamlit run streamlit_app/app.py` desde la raíz del repo
# sin instalar el proyecto como paquete (mismo motivo que conftest.py
# para pytest).
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import streamlit as st
from dotenv import load_dotenv

import idioma
from config.paths import home
from idioma import t

# El vigilante de recarga recorre los módulos de transformers (búsqueda
# semántica) y llena el log de avisos.
logging.getLogger("streamlit.watcher.local_sources_watcher").setLevel(logging.ERROR)

load_dotenv(home() / ".env")

NOMBRE_APP = "Conocimiento"

st.set_page_config(page_title=NOMBRE_APP, page_icon=":material/menu_book:", layout="centered")
# Las leyendas se leen con el contraste del texto normal (guía A9).
st.html('<style>.stMarkdown [data-testid="stCaptionContainer"] { opacity: 1; }</style>')

idioma.fijar()

APARTADOS = [
    ("buscar", ":material/search:"),
    ("chat", ":material/chat:"),
    ("documento", ":material/description:"),
    ("web", ":material/language:"),
    ("etiquetas", ":material/sell:"),
    ("readme", ":material/menu_book:"),
    ("configuracion", ":material/settings:"),
]
paginas = [
    st.Page(
        f"app_pages/{clave}.py",
        title=t(f"menu.{clave}"),
        icon=icono,
        url_path=clave,
        default=clave == APARTADOS[0][0],
    )
    for clave, icono in APARTADOS
]
pagina = st.navigation(paginas, position="hidden")

st.set_page_config(
    page_title=f"{pagina.title} · {NOMBRE_APP}", page_icon=":material/menu_book:", layout="centered"
)

with st.sidebar:
    st.title(NOMBRE_APP, anchor=False)
    st.caption(t("app.frase"))
    for p in paginas:
        st.page_link(p)

st.title(pagina.title, anchor=False)

# Solo al llegar a un apartado: las recargas por escribir o pulsar algo no
# mueven nada. Por la ruta y no por el título, que cambia con el idioma.
if st.session_state.get("_pagina") != pagina.url_path:
    st.session_state["_pagina"] = pagina.url_path
    # Con un `data-vez` distinto en cada visita, Streamlit vuelve a montar
    # el elemento y el script se ejecuta.
    bajar = (Path(__file__).parent / "inicio.html").read_text(encoding="utf-8")
    st.html(bajar.replace("__VEZ__", str(time.time_ns())), unsafe_allow_javascript=True)

pagina.run()
