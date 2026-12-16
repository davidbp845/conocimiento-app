"""Hace que los paquetes de primer nivel del repo (domain, application,
config, adapters) sean importables desde los tests sin instalar el
proyecto como paquete, y desvía los datos a una carpeta temporal para que
ningún test escriba en el vault real."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
# `streamlit run` añade la carpeta del script; aquí lo hacemos a mano para
# poder importar `idioma` y `comun` del panel.
sys.path.insert(0, str(Path(__file__).resolve().parent / "streamlit_app"))


@pytest.fixture(autouse=True)
def _datos_temporales(tmp_path, monkeypatch):
    monkeypatch.setenv("CONOCIMIENTO_HOME", str(tmp_path))
    monkeypatch.setenv("VAULT_OUT_PATH", str(tmp_path / "vault_out"))
    monkeypatch.setenv("PROVEEDOR_LLM", "mock")
