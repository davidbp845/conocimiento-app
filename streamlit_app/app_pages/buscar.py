import streamlit as st

import comun
from domain.exceptions import NotaNoExiste
from domain.use_cases import BuscarNotas, EliminarNota
from idioma import ayuda, t


def _pedir_confirmacion(nota_id: str) -> None:
    st.session_state.confirmar_eliminar = nota_id


def _cancelar() -> None:
    st.session_state.confirmar_eliminar = None


def _eliminar(nota_id: str) -> None:
    # Callback: corre antes del rerun, así el aviso queda para la pasada siguiente.
    try:
        EliminarNota(comun.repositorio()).ejecutar(nota_id)
        st.toast(t("buscar.eliminada"), icon=":material/check:")
    except NotaNoExiste:
        st.session_state["_aviso"] = ("error", t("buscar.no_existe"))
    st.session_state.confirmar_eliminar = None


ayuda(t("buscar.ayuda"))
comun.aviso_pendiente()

with st.container(horizontal=True):
    texto = st.text_input(
        t("buscar.texto"),
        type="search",
        live=True,
        key="texto",
        bind="query-params",
        placeholder=t("buscar.texto_placeholder"),
        label_visibility="collapsed",
        width=320,
    )
    tag = st.text_input(
        t("buscar.tag"),
        type="search",
        live=True,
        key="tag",
        bind="query-params",
        placeholder=t("buscar.tag_placeholder"),
        label_visibility="collapsed",
        width=160,
    )

notas = BuscarNotas(comun.repositorio(), comun.buscador_semantico()).ejecutar(
    texto=texto or None,
    tags=[tag] if tag else None,
)
# Con texto, BuscarNotas ya las devuelve por relevancia; sin él, las más recientes primero.
if not texto:
    notas = sorted(notas, key=lambda n: n.creado_en, reverse=True)

st.caption(t("buscar.conteo", n=len(notas)))

if "confirmar_eliminar" not in st.session_state:
    st.session_state.confirmar_eliminar = None

for nota in notas:
    ruta = f"{nota.categoria}/{nota.id}" if nota.categoria else nota.id
    with st.expander(f"{comun.escapar(nota.titulo)}  ·  {comun.escapar(ruta)}"):
        if nota.resumen:
            st.caption(comun.escapar(nota.resumen))
        if nota.tags:
            st.write(" ".join(f"`{x}`" for x in nota.tags))
        st.markdown(nota.contenido)

        # Confirmación en dos pasos para evitar borrados por accidente.
        if st.session_state.confirmar_eliminar == nota.id:
            st.warning(t("buscar.confirmar", titulo=comun.escapar(nota.titulo)))
            col_si, col_no = st.columns(2)
            col_si.button(
                t("buscar.si"), key=f"confirmar_{nota.id}", on_click=_eliminar, args=(nota.id,)
            )
            col_no.button(t("buscar.cancelar"), key=f"cancelar_{nota.id}", on_click=_cancelar)
        else:
            st.button(
                t("buscar.eliminar"),
                key=f"eliminar_{nota.id}",
                on_click=_pedir_confirmacion,
                args=(nota.id,),
            )
