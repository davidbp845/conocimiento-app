"""El panel Streamlit pinta cada apartado sin excepción (AppTest, sobre la
carpeta temporal que fija el conftest raíz) y los tres catálogos de textos
tienen las mismas claves."""
from pathlib import Path

import idioma
import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

from adapters.out.repositorio_notas_filesystem import RepositorioNotasFilesystem
from domain.entities import FuenteNota, Nota

APP = str(Path(__file__).resolve().parents[2] / "streamlit_app" / "app.py")
APARTADOS = ["chat", "documento", "web", "buscar", "etiquetas", "readme", "configuracion"]


@pytest.fixture(autouse=True)
def _sin_cache_entre_tests():
    # cache_resource vive por proceso: sin vaciarla, el repositorio de un
    # test (su carpeta temporal) llegaría al siguiente.
    st.cache_resource.clear()


def _app() -> AppTest:
    return AppTest.from_file(APP, default_timeout=30)


def test_catalogos_con_las_mismas_claves():
    claves = {i: set(idioma.catalogo(i)) for i in idioma.IDIOMAS}
    assert claves["ca"] == claves["es"]
    assert claves["en"] == claves["es"]


@pytest.mark.parametrize("apartado", APARTADOS)
def test_cada_apartado_pinta_sin_excepcion(apartado):
    at = _app().run()
    if apartado != "chat":
        at.switch_page(f"app_pages/{apartado}.py").run()
    assert not at.exception


@pytest.mark.parametrize("codigo", list(idioma.IDIOMAS))
def test_idioma_guardado_se_aplica(codigo):
    idioma.guardar_preferencias(codigo, True)
    at = _app().run()
    assert not at.exception
    assert at.session_state["_idioma"] == codigo


def test_buscar_lista_las_notas_y_escapa_el_titulo(tmp_path):
    from datetime import date

    RepositorioNotasFilesystem(tmp_path / "vault_out").guardar(
        Nota(
            id="una-nota",
            titulo="Uso de *git* y :tag:",
            contenido="Cuerpo",
            tags=["git"],
            categoria=None,
            fuente=FuenteNota.MANUAL,
            pregunta_origen=None,
            resumen=None,
            creado_en=date(2026, 1, 1),
        )
    )
    at = _app().run().switch_page("app_pages/buscar.py").run()
    assert not at.exception
    assert at.expander[0].label.startswith(r"Uso de \*git\* y \:tag\:")
