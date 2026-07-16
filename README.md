# HelloWork Bot

Bot Selenium pour rechercher des offres HelloWork et préparer des candidatures.
Le mode simulation est activé par défaut : aucun envoi réel n'est effectué tant
que `DRY_RUN` n'est pas explicitement défini à `false`.

## Installation

Installation automatique sous Linux :

```bash
git clone <URL_DU_DEPOT>
cd hellowork_bot
./setup.sh
```

L’installateur :

- vérifie la version de Python ;
- crée l’environnement virtuel ;
- installe et vérifie les dépendances ;
- crée `.env` sans écraser une configuration existante ;
- vérifie Chrome ou Chromium ;
- exécute les tests du projet.

Renseigner ensuite les variables du fichier `.env`. L’installation manuelle
reste documentée dans `install.txt`.

## Utilisation

Commencer impérativement en simulation :

```env
DRY_RUN="true"
DELAY_FACTOR="0.35"
```

```bash
./run.sh
```

Une fois le parcours vérifié, `DRY_RUN="false"` autorise le clic final d'envoi.
Les candidatures confirmées sont mémorisées localement dans
`applied_jobs.json` pour éviter les doublons.

## Tests

```bash
python -m unittest discover -s tests -v
python -m py_compile bot_prod_final.py scanner.py config_prod.py
```

## Données sensibles

Ne jamais publier `.env`, un CV, une capture HTML, les logs ou
`applied_jobs.json`. Ces fichiers sont exclus par `.gitignore`.

L'automatisation d'un site peut être soumise à ses conditions d'utilisation.
Il appartient à l'utilisateur de les respecter et de vérifier chaque
candidature.
