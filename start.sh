#!/usr/bin/env bash
# Panel en http://localhost:8503 (puerto en .streamlit/config.toml), en Linux y macOS. La primera vez
# crea venv/ e instala las dependencias; después, solo si ha cambiado requirements.txt.
# En Windows, start.cmd.
set -e
cd "$(dirname "$0")"

python=venv/bin/python
if ! "$python" -c '' 2>/dev/null; then
  base=
  # En macOS, python3 a secas suele ser el de Apple, demasiado antiguo.
  for p in python3 python3.14 python3.13 python3.12; do
    if "$p" -c 'import sys; sys.exit(sys.version_info < (3, 12))' 2>/dev/null; then base=$p; break; fi
  done
  if [ -z "$base" ]; then
    echo "Hace falta Python 3.12 o superior: https://www.python.org/downloads/" >&2
    exit 1
  fi
  echo "Primera vez: preparando la aplicación. Tarda unos minutos."
  if ! "$base" -m venv --clear venv; then
    echo "No se ha podido crear venv/. En Ubuntu o Debian: sudo apt install python3-venv" >&2
    exit 1
  fi
fi

# La copia de requirements.txt se guarda al terminar: una instalación cortada se repite.
if ! cmp -s requirements.txt venv/requirements-instalado.txt; then
  echo "Instalando dependencias..."
  "$python" -m pip install -q --disable-pip-version-check -r requirements.txt
  cp requirements.txt venv/requirements-instalado.txt
fi

# Desde una terminal abre el navegador; arrancado por otro programa (un servicio, la lanzadera), no.
args=()
if [ -t 1 ]; then
  echo "Para cerrar el panel, Ctrl+C."
  args=(--server.headless false --server.showEmailPrompt false)
fi

exec "$python" -m streamlit run streamlit_app/app.py ${args[@]+"${args[@]}"} "$@"
