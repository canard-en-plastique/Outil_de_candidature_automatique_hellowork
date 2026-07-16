#!/usr/bin/env bash

set -Eeuo pipefail

PROJECT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
PYTHON="${PROJECT_DIR}/venv/bin/python"

if [[ ! -x "${PYTHON}" ]]; then
    printf 'Le bot n’est pas installé. Lance d’abord : ./setup.sh\n' >&2
    exit 1
fi

exec "${PYTHON}" "${PROJECT_DIR}/bot_prod_final.py"
