"""Piezas compartidas por las páginas del panel: los casos de uso sobre
`vault_out/` (cacheados por proceso), el selector de proveedor y el
escapado de texto de las notas dentro de Markdown."""
from __future__ import annotations

import os
import re

import streamlit as st

from adapters.out.repositorio_notas_filesystem import RepositorioNotasFilesystem
from config.paths import home
from domain.use_cases import (
    ResponderYArchivar,
    ResumirYArchivarDocumento,
    ResumirYArchivarPaginaWeb,
)
from idioma import pista, t


def mock() -> bool:
    return os.environ.get("PROVEEDOR_LLM", "anthropic") == "mock"


def vault_out() -> str:
    return os.environ.get("VAULT_OUT_PATH", str(home() / "vault_out"))


@st.cache_resource
def repositorio() -> RepositorioNotasFilesystem:
    return RepositorioNotasFilesystem(vault_out())


@st.cache_resource
def buscador_semantico():
    # Cacheado para cargar el modelo de embeddings una vez por proceso,
    # no en cada rerun. None (búsqueda solo literal) con mock o sin
    # sentence-transformers instalado.
    if mock():
        return None
    from adapters.out.buscador_semantico_embeddings import crear_buscador_semantico
    return crear_buscador_semantico(vault_out())


def _generador(proveedor: str):
    if proveedor == "mock":
        from adapters.out.llm_mock import GeneradorRespuestasMock
        return GeneradorRespuestasMock()
    if proveedor == "openai":
        from adapters.out.llm_openai import GeneradorRespuestasOpenAI
        return GeneradorRespuestasOpenAI()
    from adapters.out.llm_anthropic import GeneradorRespuestasAnthropic
    return GeneradorRespuestasAnthropic()


@st.cache_resource
def responder(proveedor: str) -> ResponderYArchivar:
    return ResponderYArchivar(_generador(proveedor), repositorio())


@st.cache_resource
def resumidor(proveedor: str) -> ResumirYArchivarDocumento:
    from adapters.out.extractor_texto_pypdf import ExtractorTextoPypdf
    return ResumirYArchivarDocumento(ExtractorTextoPypdf(), _generador(proveedor), repositorio())


@st.cache_resource
def resumidor_web(proveedor: str) -> ResumirYArchivarPaginaWeb:
    from adapters.out.extractor_texto_web import ExtractorTextoWebHttp
    return ResumirYArchivarPaginaWeb(ExtractorTextoWebHttp(), _generador(proveedor), repositorio())


def selector_proveedor(clave: str, aviso_mock: str) -> str:
    """Proveedor del LLM. PROVEEDOR_LLM=mock (ver .env.example) fuerza
    respuestas de prueba sin llamar a ningún LLM real, sea cual sea el
    proveedor elegido: mismo criterio que main.py/cli.py."""
    if mock():
        st.caption(aviso_mock)
        return "mock"
    # Streamlit borra el estado del widget al salir de la página: la
    # elección va en una clave propia, común a los apartados que la usan.
    st.session_state.setdefault(clave, st.session_state.get("_proveedor", "OpenAI"))
    elegido = st.selectbox(
        t("comun.proveedor"),
        ["OpenAI", "Anthropic"],
        key=clave,
        label_visibility="collapsed",
        help=pista(t("comun.proveedor_ayuda")),
    )
    st.session_state["_proveedor"] = elegido
    return elegido.lower()


_ESPECIALES = re.compile(r"([\\`*_\[\]:#~$<>|])")


def escapar(texto: str) -> str:
    """Texto del usuario dentro de Markdown: `*`, `_`, `:`, `[`... no
    cambian el formato."""
    return _ESPECIALES.sub(r"\\\1", texto)


def aviso_pendiente() -> None:
    """Pinta (y borra) el aviso que un callback dejó para la pasada siguiente."""
    aviso = st.session_state.pop("_aviso", None)
    if aviso:
        nivel, texto = aviso
        getattr(st, nivel)(texto)
