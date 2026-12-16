import streamlit as st

import comun
from domain.entities import FuenteNota
from idioma import ayuda, t

ayuda(t("chat.ayuda"))

if "mensajes" not in st.session_state:
    st.session_state.mensajes = []

proveedor = comun.selector_proveedor("proveedor_llm", t("comun.mock_chat"))

conversacion = st.container(height=450)
for pregunta, respuesta in st.session_state.mensajes:
    with conversacion:
        with st.chat_message("user"):
            st.markdown(pregunta)
        with st.chat_message("assistant"):
            st.markdown(respuesta)

# No usamos st.chat_input a propósito: ese widget se ancla al fondo del
# viewport mediante una posición que Streamlit calcula por JS/CSS tras el
# primer montaje, y parpadea al cargar. Un formulario se coloca en su
# sitio desde el primer render.
with st.form("form_chat", clear_on_submit=True):
    col_pregunta, col_enviar = st.columns([5, 1])
    pregunta = col_pregunta.text_input(
        t("chat.pregunta"), label_visibility="collapsed", placeholder=t("chat.pregunta")
    )
    enviado = col_enviar.form_submit_button(t("chat.enviar"))

if enviado and pregunta:
    with conversacion:
        with st.chat_message("user"):
            st.markdown(pregunta)
        with st.chat_message("assistant"):
            with st.spinner(t("chat.generando")):
                try:
                    nota = comun.responder(proveedor).ejecutar(pregunta, FuenteNota.STREAMLIT)
                    respuesta = f"{nota.contenido}\n\n{t('chat.guardada_en', id=nota.id)}"
                    st.toast(t("comun.guardada", id=nota.id), icon=":material/check:")
                except Exception as e:
                    respuesta = t("chat.error", error=e)
            st.markdown(respuesta)
    st.session_state.mensajes.append((pregunta, respuesta))
