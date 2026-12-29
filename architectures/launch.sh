#!/bin/sh
set -eu
cd "$(dirname "$0")"
unset PYTHONPATH
export PATH="$PWD/.venv/bin:$PATH"
exec .venv/bin/python -m jupyterlab --no-browser --ip=127.0.0.1 "$@"
