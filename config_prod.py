"""Configuration du bot chargée depuis le fichier local .env."""

import os
from pathlib import Path

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


def _as_int(name, default, minimum=1):
    try:
        value = int(os.getenv(name, default))
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} doit être un nombre entier.") from exc
    if value < minimum:
        raise ValueError(f"{name} doit être supérieur ou égal à {minimum}.")
    return value


def _as_bool(name, default=True):
    value = os.getenv(name, str(default)).strip().lower()
    if value in {"1", "true", "yes", "oui", "on"}:
        return True
    if value in {"0", "false", "no", "non", "off"}:
        return False
    raise ValueError(f"{name} doit valoir true ou false.")


def _as_float(name, default, minimum=0):
    try:
        value = float(os.getenv(name, default))
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} doit être un nombre.") from exc
    if value < minimum:
        raise ValueError(f"{name} doit être supérieur ou égal à {minimum}.")
    return value


EMAIL = os.getenv("HELLOWORK_EMAIL", "").strip()
PASSWORD = os.getenv("HELLOWORK_PASSWORD", "")
CV_PATH = os.getenv("CV_PATH", "").strip()
FIRST_NAME = os.getenv("FIRST_NAME", "").strip()
LAST_NAME = os.getenv("LAST_NAME", "").strip()
JOB_TITLE = os.getenv("JOB_TITLE", "").strip()
LOCATION = os.getenv("LOCATION", "").strip()
COVER_LETTER = os.getenv("COVER_LETTER", "").strip()

EXCLUDED_KEYWORDS = [
    keyword.strip().lower()
    for keyword in os.getenv("EXCLUDED_KEYWORDS", "stage,alternance").split(",")
    if keyword.strip()
]
JOBS_TO_PROCESS = _as_int("JOBS_TO_PROCESS", 4)
MAX_OFFERS_PER_PAGE = _as_int("MAX_OFFERS_PER_PAGE", 20)
DRY_RUN = _as_bool("DRY_RUN", True)
DELAY_FACTOR = _as_float("DELAY_FACTOR", 0.35)
HISTORY_PATH = BASE_DIR / "applied_jobs.json"
LOG_PATH = BASE_DIR / "hellowork_bot.log"


def validate():
    missing = [
        name
        for name, value in {
            "HELLOWORK_EMAIL": EMAIL,
            "HELLOWORK_PASSWORD": PASSWORD,
            "JOB_TITLE": JOB_TITLE,
            "LOCATION": LOCATION,
        }.items()
        if not value
    ]
    if missing:
        raise ValueError(
            "Variables manquantes dans .env : " + ", ".join(missing)
        )

    # Le CV du profil HelloWork est utilisé. Un chemin local est donc facultatif.
    if CV_PATH and not Path(CV_PATH).is_file():
        raise ValueError(f"CV_PATH ne pointe pas vers un fichier valide : {CV_PATH}")
