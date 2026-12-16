"""El panel Streamlit pinta cada apartado sin excepción (AppTest, sobre la
carpeta temporal que fija el conftest raíz) y los tres catálogos de textos
tienen las mismas claves."""
from pathlib import Path

import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

import idioma
from adapters.out.repositorio_notas_filesystem import RepositorioNotasFilesystem
from domain.entities import FuenteNota, Nota

APP = str(Path(__file__).resolve().parents[2] / "streamlit_app" / "app.py")
APARTADOS = ["buscar", "chat", "documento", "web", "etiquetas", "readme", "configuracion"]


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
    if apartado != APARTADOS[0]:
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


def _guardar_nota(tmp_path, **campos) -> None:
    datos = {"id": "una-nota", "titulo": "Nota", "contenido": "Cuerpo", "tags": ["git"], "fuente": FuenteNota.MANUAL}
    RepositorioNotasFilesystem(tmp_path / "vault_out").guardar(Nota(**(datos | campos)))


def _pagina(apartado: str) -> AppTest:
    return _app().run().switch_page(f"app_pages/{apartado}.py").run()


def test_eliminar_pide_confirmacion_y_borra(tmp_path):
    _guardar_nota(tmp_path)
    at = _pagina("buscar")
    at.button(key="eliminar_una-nota").click().run()
    assert (tmp_path / "vault_out" / "una-nota.md").exists()
    at.button(key="confirmar_una-nota").click().run()
    assert not at.exception
    assert not (tmp_path / "vault_out" / "una-nota.md").exists()
    assert len(at.toast) == 1


def test_eliminar_una_nota_ya_borrada_muestra_el_error(tmp_path):
    _guardar_nota(tmp_path)
    at = _pagina("buscar")
    at.button(key="eliminar_una-nota").click().run()
    (tmp_path / "vault_out" / "una-nota.md").unlink()
    at.button(key="confirmar_una-nota").click().run()
    assert at.error[0].value == idioma.catalogo("es")["buscar.no_existe"]


def test_configuracion_cambia_y_guarda_el_idioma_y_la_ayuda():
    at = _pagina("configuracion")
    at.segmented_control(key="w_idioma").set_value("en").run()
    assert not at.exception
    assert at.main.title[0].value == "Settings"
    at.toggle(key="w_ayuda").set_value(False).run()
    assert idioma.leer_preferencias() == {"idioma": "en", "ayuda": False}
    assert idioma.catalogo("en")["configuracion.ayuda_texto"] not in [c.value for c in at.caption]


def test_chat_archiva_la_respuesta(tmp_path):
    at = _pagina("chat")
    at.text_input[0].set_value("¿Cómo va?")
    at.button[0].click().run()
    assert not at.exception
    assert len(list((tmp_path / "vault_out").glob("*.md"))) == 1


@pytest.mark.parametrize("apartado", ["documento", "web"])
def test_resumir_sin_rellenar_avisa(apartado):
    at = _pagina(apartado)
    at.button[0].click().run()
    assert at.warning[0].value == idioma.catalogo("es")[f"{apartado}.falta"]


def test_el_proveedor_elegido_se_mantiene_al_cambiar_de_apartado(monkeypatch):
    monkeypatch.setenv("PROVEEDOR_LLM", "anthropic")
    at = _pagina("chat")
    at.selectbox[0].set_value("Anthropic").run()
    at.switch_page("app_pages/web.py").run()
    assert at.selectbox[0].value == "Anthropic"


def _vez_del_salto(at: AppTest) -> list[str]:
    return [h.value for h in at.get("html") if 'id="inicio"' in h.value]


def test_el_marcador_del_salto_se_emite_en_cada_recarga_con_la_misma_vez():
    at = _app().run()
    antes = _vez_del_salto(at)
    assert len(antes) == 1
    at.text_input[0].set_value("git").run()
    assert _vez_del_salto(at) == antes


def test_el_marcador_del_salto_cambia_al_llegar_a_otro_apartado():
    at = _app().run()
    antes = _vez_del_salto(at)
    at.switch_page("app_pages/web.py").run()
    despues = _vez_del_salto(at)
    assert len(despues) == 1 and despues != antes
