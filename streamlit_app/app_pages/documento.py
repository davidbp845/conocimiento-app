import streamlit as st

import comun
from domain.entities import FuenteNota
from domain.exceptions import ExtraccionTextoFallida
from idioma import ayuda, t

ayuda(t("documento.ayuda"))

proveedor = comun.selector_proveedor("proveedor_llm_documento", t("comun.mock_resumen"))

with st.form("form_documento"):
    archivo = st.file_uploader(t("documento.subir"), type=["pdf", "txt", "md"])
    instruccion = st.text_input(
        t("documento.pregunta"), label_visibility="collapsed", placeholder=t("documento.pregunta")
    )
    enviado = st.form_submit_button(t("documento.resumir"))

if enviado and archivo is None:
    st.warning(t("documento.falta"))
elif enviado:
    with st.spinner(t("documento.trabajando")):
        try:
            nota = comun.resumidor(proveedor).ejecutar(
                archivo.getvalue(), archivo.name, FuenteNota.STREAMLIT, instruccion or None
            )
            st.toast(t("comun.guardada", id=nota.id), icon=":material/check:")
            st.markdown(nota.contenido)
        except ExtraccionTextoFallida as e:
            st.error(str(e))
        except Exception as e:
            st.error(t("documento.error", error=e))
