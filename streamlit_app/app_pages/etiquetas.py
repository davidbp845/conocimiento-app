from collections import Counter

import streamlit as st

import comun
from domain.use_cases import BuscarNotas
from idioma import ayuda, t

ayuda(t("etiquetas.ayuda"))

notas_todas = BuscarNotas(comun.repositorio()).ejecutar()
conteo = Counter(x for nota in notas_todas for x in nota.tags)

if not conteo:
    st.caption(t("etiquetas.vacio"))
else:
    # Sin HTML/CSS a mano (parpadea al cargar). El tamaño real (h1..h6)
    # necesita Markdown de bloque, que st.pills escapa a texto literal: va
    # en un bloque de solo lectura aparte, y los pills de abajo son solo
    # el control para filtrar por etiqueta.
    etiquetas_ordenadas = sorted(conteo)
    maximo, minimo = max(conteo.values()), min(conteo.values())
    rango = maximo - minimo

    def _nivel(etiqueta: str) -> int:
        if rango == 0:
            return 3
        ratio = (conteo[etiqueta] - minimo) / rango
        return 6 - round(ratio * 5)  # 1 (h1, más notas) .. 6 (h6, menos)

    por_nivel: dict[int, list[str]] = {n: [] for n in range(1, 7)}
    for x in etiquetas_ordenadas:
        por_nivel[_nivel(x)].append(x)

    for nivel in range(1, 7):
        if por_nivel[nivel]:
            st.markdown(
                f"{'#' * nivel} "
                + " · ".join(f"{comun.escapar(x)} ({conteo[x]})" for x in por_nivel[nivel])
            )

    st.divider()
    # Sin recuento en la opción: la URL guarda el texto mostrado, y un enlace
    # dejaría de valer en cuanto cambiara el número de notas.
    etiqueta = st.pills(
        t("etiquetas.filtrar"),
        etiquetas_ordenadas,
        key="etiqueta",
        bind="query-params",
    )

    if etiqueta:
        notas_tag = [n for n in notas_todas if etiqueta in n.tags]
        st.caption(t("etiquetas.conteo", n=len(notas_tag), etiqueta=comun.escapar(etiqueta)))
        for nota in sorted(notas_tag, key=lambda n: n.creado_en, reverse=True):
            ruta = f"{nota.categoria}/{nota.id}" if nota.categoria else nota.id
            with st.expander(f"{comun.escapar(nota.titulo)}  ·  {comun.escapar(ruta)}"):
                if nota.resumen:
                    st.caption(comun.escapar(nota.resumen))
                st.write(" ".join(f"`{x}`" for x in nota.tags))
                st.markdown(nota.contenido)
