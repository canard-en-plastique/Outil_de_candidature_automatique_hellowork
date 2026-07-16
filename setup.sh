#!/usr/bin/env bash

set -Eeuo pipefail

PROJECT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="${PROJECT_DIR}/venv"
ENV_FILE="${PROJECT_DIR}/.env"
ENV_EXAMPLE="${PROJECT_DIR}/.env.example"

info() {
    printf '\n\033[1;34m%s\033[0m\n' "$1"
}

error() {
    printf '\n\033[1;31mErreur : %s\033[0m\n' "$1" >&2
    exit 1
}

command -v python3 >/dev/null 2>&1 ||
    error "Python 3 est requis. Installe Python 3.10 ou plus récent."

if ! python3 - <<'PY'
import sys
if sys.version_info < (3, 10):
    raise SystemExit("Python 3.10 ou plus récent est requis.")
PY
then
    error "La version de Python installée est trop ancienne."
fi

info "Création de l'environnement Python"
if [[ ! -d "${VENV_DIR}" ]]; then
    python3 -m venv "${VENV_DIR}" ||
        error "Impossible de créer le venv. Sur Debian/Ubuntu, installe python3-venv."
else
    printf 'Le venv existe déjà, il sera réutilisé.\n'
fi

info "Installation des dépendances"
"${VENV_DIR}/bin/python" -m pip install --upgrade pip
"${VENV_DIR}/bin/python" -m pip install -r "${PROJECT_DIR}/requirements.txt"
"${VENV_DIR}/bin/python" -m pip check

info "Création de la configuration"
if [[ ! -f "${ENV_FILE}" ]]; then
    cp "${ENV_EXAMPLE}" "${ENV_FILE}"
    chmod 600 "${ENV_FILE}"
    printf 'Fichier .env créé depuis .env.example.\n'
else
    chmod 600 "${ENV_FILE}"
    printf 'Le fichier .env existe déjà et n’a pas été écrasé.\n'
fi

info "Vérification du navigateur"
if command -v google-chrome >/dev/null 2>&1; then
    google-chrome --version
elif command -v chromium >/dev/null 2>&1; then
    chromium --version
elif command -v chromium-browser >/dev/null 2>&1; then
    chromium-browser --version
else
    printf 'Chrome/Chromium non détecté. Installe-le avant de lancer le bot.\n'
fi

info "Vérification du projet"
"${VENV_DIR}/bin/python" -m py_compile \
    "${PROJECT_DIR}/bot_prod_final.py" \
    "${PROJECT_DIR}/scanner.py" \
    "${PROJECT_DIR}/config_prod.py"
"${VENV_DIR}/bin/python" -m unittest discover \
    -s "${PROJECT_DIR}/tests" -v

printf '\n\033[1;32mInstallation terminée.\033[0m\n'
printf '1. Modifie le fichier : %s\n' "${ENV_FILE}"
printf '2. Garde DRY_RUN="true" pour le premier essai.\n'
printf '3. Lance le bot avec : ./run.sh\n\n'
