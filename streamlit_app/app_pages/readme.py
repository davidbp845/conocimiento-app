import streamlit as st
from idioma import t

from config.paths import home

# README.md de la raíz del vault en uso (home(): la del propio
# conocimiento_app en modo standalone, o la del repo que lo embebe si
# exporta CONOCIMIENTO_HOME). Markdown plano, sin HTML.
_readme = home() / "README.md"
if _readme.exists():
    st.markdown(_readme.read_text(encoding="utf-8"))
else:
    st.caption(t("app.falta_readme"))
