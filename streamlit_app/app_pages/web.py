import comun
import streamlit as st
from idioma import ayuda, t

from domain.entities import FuenteNota
from domain.exceptions import ExtraccionTextoFallida

ayuda(t("web.ayuda"))

proveedor = comun.selector_proveedor("proveedor_llm_web", t("comun.mock_resumen"))

with st.form("form_web"):
    url = st.text_input(t("web.url"), placeholder="https://...")
    instruccion = st.text_input(
        t("web.pregunta"), label_visibility="collapsed", placeholder=t("web.pregunta")
    )
    enviado = st.form_submit_button(t("web.resumir"))

if enviado and url:
    with st.spinner(t("web.trabajando")):
        try:
            nota = comun.resumidor_web(proveedor).ejecutar(
                url, FuenteNota.STREAMLIT, instruccion or None
            )
            st.toast(t("comun.guardada", id=nota.id), icon=":material/check:")
            st.markdown(nota.contenido)
        except ExtraccionTextoFallida as e:
            st.error(str(e))
        except Exception as e:
            st.error(t("web.error", error=e))
