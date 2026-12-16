import streamlit as st

from config.paths import home
from idioma import t

# README.md de la raíz del vault en uso (home(): la del propio
# conocimiento_app en modo standalone, o la del repo que lo embebe si
# exporta CONOCIMIENTO_HOME). Markdown plano, sin HTML.
_readme = home() / "README.md"
if _readme.exists():
    st.markdown(_readme.read_text(encoding="utf-8"))
else:
    st.caption(t("app.falta_readme"))
