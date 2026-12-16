import streamlit as st

import idioma
from idioma import IDIOMAS, ayuda, t


def _guardar() -> None:
    # Callback: guarda al momento y confirma ya en el idioma elegido.
    st.session_state["_idioma"] = st.session_state["w_idioma"]
    st.session_state["_ayuda"] = st.session_state["w_ayuda"]
    idioma.guardar_preferencias(st.session_state["_idioma"], st.session_state["_ayuda"])
    st.toast(t("configuracion.guardado"), icon=":material/check:")


st.segmented_control(
    t("configuracion.idioma"),
    list(IDIOMAS),
    default=idioma.idioma_actual(),
    required=True,
    format_func=IDIOMAS.get,
    key="w_idioma",
    on_change=_guardar,
)
st.toggle(
    t("configuracion.ayuda_interruptor"),
    value=idioma.con_ayuda(),
    key="w_ayuda",
    on_change=_guardar,
)
ayuda(t("configuracion.ayuda_texto"))
