<div align="center">

# Bot HelloWork — Outil de candidature automatique

Un bot HelloWork open source pour automatiser la recherche et la préparation
de candidatures avec Python et Selenium.

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Selenium](https://img.shields.io/badge/Selenium-4.41-43B02A?logo=selenium&logoColor=white)](https://www.selenium.dev/)
[![License](https://img.shields.io/badge/usage-personnel-blue)](#avertissement)
[![Partenaire](https://img.shields.io/badge/partenaire-FlowStudent-7C3AED)](https://flowstudent.fr)

</div>

## Présentation

Ce projet de bot HelloWork automatise les étapes répétitives d'une recherche
d'emploi : connexion, recherche des offres, filtrage, ouverture des annonces et
préparation du formulaire de candidature.

La sécurité reste prioritaire : le projet démarre en **mode simulation** et ne
clique pas sur le bouton final d'envoi tant que cette action n'a pas été
explicitement autorisée.

## Fonctionnalités

- Connexion au compte HelloWork avec gestion de la validation manuelle.
- Détection fiable d'une session déjà connectée.
- Recherche par intitulé de poste et localisation.
- Exclusion d'offres selon des mots-clés configurables.
- Détection et exclusion des candidatures externes.
- Remplissage automatique des informations candidat.
- Ajout facultatif d'un message de motivation.
- Mode simulation activé par défaut.
- Historique local pour éviter les candidatures en double.
- Délais réglables pour trouver un équilibre entre rapidité et stabilité.
- Captures HTML de diagnostic avec le scanner inclus.

## Installation rapide

### Prérequis

- Linux ;
- Python 3.10 ou plus récent ;
- Google Chrome ou Chromium ;
- une connexion Internet.

### Installation automatique

```bash
git clone https://github.com/canard-en-plastique/Outil_de_candidature_automatique_hellowork.git
cd Outil_de_candidature_automatique_hellowork
./setup.sh
```

Le programme d'installation crée l'environnement Python, installe les
dépendances, prépare la configuration et vérifie le projet.

## Configuration

Ouvrez le fichier `.env` créé pendant l'installation :

```env
HELLOWORK_EMAIL="votre@email.com"
HELLOWORK_PASSWORD="votre_mot_de_passe"
FIRST_NAME="Votre prénom"
LAST_NAME="Votre nom"
JOB_TITLE="Développeur Python"
LOCATION="Paris"
EXCLUDED_KEYWORDS="stage,alternance"
JOBS_TO_PROCESS="4"
MAX_OFFERS_PER_PAGE="20"
COVER_LETTER="Votre message de motivation"
DRY_RUN="true"
DELAY_FACTOR="0.35"
```

| Variable | Description |
| --- | --- |
| `JOB_TITLE` | Intitulé recherché |
| `LOCATION` | Ville ou zone géographique |
| `EXCLUDED_KEYWORDS` | Mots-clés séparés par des virgules |
| `JOBS_TO_PROCESS` | Nombre maximal de candidatures confirmées |
| `MAX_OFFERS_PER_PAGE` | Nombre maximal d'offres examinées par page |
| `COVER_LETTER` | Message de motivation facultatif |
| `DRY_RUN` | `true` pour simuler, `false` pour autoriser l'envoi |
| `DELAY_FACTOR` | Multiplicateur des pauses, `0.35` étant recommandé |

## Utilisation

Pour lancer le bot :

```bash
./run.sh
```

Au premier lancement, conservez impérativement :

```env
DRY_RUN="true"
```

Le bot prépare alors les formulaires sans envoyer de candidature. Après avoir
vérifié le parcours complet, vous pouvez autoriser les envois réels :

```env
DRY_RUN="false"
```

## Fonctionnement

```text
Connexion
    ↓
Recherche des offres
    ↓
Filtrage et exclusion des doublons
    ↓
Ouverture de l'offre
    ↓
Préparation du formulaire
    ↓
Simulation ou envoi autorisé
    ↓
Confirmation et ajout à l'historique
```

Seules les candidatures confirmées par HelloWork sont comptabilisées dans
`applied_jobs.json`.

## Scanner de pages

Le fichier `scanner.py` permet de naviguer manuellement puis de sauvegarder une
capture HTML pour diagnostiquer un changement de formulaire :

```bash
source venv/bin/activate
python scanner.py
```

Les captures sont locales et exclues du dépôt Git.

## Structure du projet

```text
.
├── hellowork_bot.py   # Programme principal
├── config_prod.py     # Chargement et validation de la configuration
├── scanner.py         # Outil de capture HTML
├── setup.sh           # Installation automatique
├── run.sh             # Lancement simplifié
├── .env.example       # Exemple de configuration
└── requirements.txt   # Dépendances Python
```

## Dépannage

### Le navigateur ne démarre pas

Vérifiez que Chrome ou Chromium est installé :

```bash
google-chrome --version
```

### La connexion nécessite un CAPTCHA

Terminez la validation dans le navigateur puis appuyez sur Entrée dans le
terminal. Le navigateur reste ouvert tant que la session n'est pas confirmée.

### Le site a changé

Utilisez `scanner.py` pour produire une capture locale et adapter les sélecteurs
Selenium.

## Partenaire

<div align="center">

<a href="https://flowstudent.fr">
  <img src="assets/flowstudent-partenaire.png" alt="Partenaire FlowStudent" width="100%">
</a>

[Découvrir FlowStudent](https://flowstudent.fr)

</div>

## Avertissement

Ce projet est fourni à des fins personnelles et éducatives. L'automatisation
d'un service peut être soumise à ses conditions d'utilisation. Vous êtes
responsable de l'utilisation du programme, de la vérification des candidatures
et du respect des règles de HelloWork.
