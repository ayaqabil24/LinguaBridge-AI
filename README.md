# LinguaBridge AI · v1.0.0

**Aya Qabil** · EMSI Rabat · 5IIR IA & Data · 2026/2027 · Projet 16

Une réclamation peut révéler un compte piraté même si le client reste calme. LinguaBridge AI traduit le message, compare son sentiment avant et après traduction et affiche le mot qui motive le niveau d’urgence. L’agent garde accès à l’original.

![Réclamation synthétique analysée en arabe et en français](screenshots/arabe.png)

## Lancer sous Windows

Depuis PowerShell à la racine avec uv installé, Internet au premier démarrage et quelques Go libres. Python 3.12 est géré par uv. Cloner le dépôt puis exécuter les scripts depuis sa racine.

```powershell
git clone https://github.com/ayaqabil24/LinguaBridge-AI.git
cd LinguaBridge-AI
.\Setup.cmd
.\Demo.cmd
```

Ouvrir [Streamlit](http://127.0.0.1:8560), consulter les comptes locaux **agent**, **responsable**, **admin** dans `%LOCALAPPDATA%\LinguaBridgeAI\demo.txt`. Ne pas partager ce fichier. Utiliser [Swagger](http://127.0.0.1:8160/docs) pour explorer les routes. Arrêter avec `.\Stop.cmd`. Le lanceur vérifie les ports avant démarrage. La fermeture cible ses processus enfants.

Dans Analyse intelligente, choisir la cible ou désactiver la traduction. Cocher la conservation pour alimenter Historique et Dashboard. La page CSV accepte 50 lignes et 1 Mo au maximum. Essayer [le fichier multilingue](data/demo.csv) dont la dernière ligne doit échouer. La [démonstration guidée](GUIDE_SOUTENANCE.md) accompagne Soutenance.cmd.

## Architecture et API

![Architecture des composants](docs/architecture.png)

[Diagramme de séquence](docs/sequence.png) · [Données](docs/donnees.png) · [Cas d’utilisation](docs/acteurs.png)


Streamlit et Plotly → HTTP JSON → FastAPI et Pydantic → [services NLP](app/nlp.py) et [dépôt SQLite](app/store.py). Les requêtes utilisent un JWT pendant une heure. Aucune origine web tierce n’est autorisée par CORS. La connexion HTTP entre services est locale.

```powershell
$base = 'http://127.0.0.1:8160/api/v1'
$login = @{username='agent';password=(Read-Host -MaskInput)} | ConvertTo-Json
$token = (Invoke-RestMethod "$base/auth/login" -Method Post -ContentType application/json -Body $login).access_token
Invoke-RestMethod "$base/analyse-complete" -Method Post -Headers @{Authorization="Bearer $token"} -ContentType application/json -Body '{"text":"Grazie mille per il servizio eccellente","target":"fr","save":false}'
```

Exemple PowerShell 7. Importer [la collection Postman](docs/LinguaBridge.postman_collection.json), renseigner password localement et exécuter dans l’ordre sur une base de démonstration. Elle enregistre puis supprime son propre exemple. Ne jamais republier une collection contenant des variables locales renseignées.

## Évaluation publique

Sur 180 tweets annotés, **162 langues reconnues (90 %) et 125 sentiments corrects (69,44 %)**. F1 macro respectifs de 0,944 et 0,694. Échantillon équilibré de la partition test de Tweet Sentiment Multilingual. La priorité reste évaluée uniquement sur des exemples synthétiques.

![Résultats par langue sur 30 tweets chacune](evaluation/public_results.png)

NTREX-128 fournit les références humaines de 90 traductions. Les moyennes sur les 30 directions atteignent **29,18 BLEU et 57,23 chrF**. Les trois segments identiques par paire suffisent à tester la couverture mais ne permettent pas un classement fiable. La langue source est imposée. [Sources et commandes](docs/PUBLIC_EVALUATION.md) · [Mesures](evaluation/public_metrics.json) · [Détail des directions](evaluation/directions.csv).

## Reproduire les résultats

```powershell
.\Tests.cmd
.\.env312\Scripts\python.exe prepare.py
.\.env312\Scripts\python.exe evaluate.py
```

[50 tests réussis en 50,99 s](tests-results.txt), couverture du backend et du module CSV de 95 % sous Windows sur Python 3.12.13. Le scénario Edge séparé se lance avec scenario.py sur une instance de démonstration isolée. Définir LB_DATA avec le même dossier temporaire pour le serveur et le scénario. Ce script ajoute des données et remplace les captures.

| Analyse sur exemples synthétiques | Exactitude | F1 macro |
|---|---:|---:|
| Langue | 23/24 | 0,837 |
| Sentiment original | 24/24 | 1,000 |
| Priorité lexicale | 24/24 | 1,000 |

Les résultats concernent quatre phrases par langue. Les règles ont un avantage sur ces exemples explicites. La détection a rejeté une phrase française comme basque. Le sentiment reste stable pour 21 traductions sur 23. Ce chiffre ne mesure pas la fidélité. La médiane du pipeline sur CPU atteint 1,15 s et le p95 3,19 s, hors HTTP et persistance. [Mesures complètes](evaluation/evaluation_results.json) et [sorties individuelles](evaluation/evaluation_results.csv).

![Tableau de bord sur exemples synthétiques](screenshots/dashboard.png)

## Limites et perspectives

[Deux modèles quantifiés et Lingua](MODEL_CARD.md) couvrent le français, l’anglais, l’arabe, l’italien, l’espagnol et l’allemand. Relire les phrases mixtes, les négations et les traductions. Des évaluations bilingues indépendantes et un choix manuel de langue source sont prioritaires. Le prototype local n’est pas destiné à des dossiers réels. SQLite conserve les textes autorisés sans chiffrement applicatif. Protéger le dossier local. En production prévoir TLS, quotas et révocation centralisés, politique de rétention, sauvegardes et gestion de secrets.

Docker facultatif après téléchargement des poids, depuis PowerShell via `.\.env312\Scripts\python.exe docker_build.py` puis `docker compose up --no-build`. Le script crée un contexte temporaire compatible avec les fichiers OneDrive. Le volume state contient /state/demo.txt dans le conteneur API. Image locale testée sous Linux avec les poids montés en lecture seule. [Contrôles Docker](evaluation/docker-smoke.txt). Arrêter avec `docker compose down`. Ne pas lancer simultanément avec Demo.cmd.

## Administration

[Gestion des comptes](docs/ADMINISTRATION.md) et [audit de sécurité](docs/SECURITY.md). La version 1.0.0 permet de suspendre un compte, de modifier son rôle ou son mot de passe et de limiter la conservation et les lots. Les anciens jetons sont révoqués à chaque modification du compte. Le scénario automatisé modifie la configuration et exige une instance de démonstration isolée.

## Documentation

- [Conformité au cours](docs/COURSE_COMPLIANCE.md), [rapport](reports/LinguaBridge_AI_Rapport.pdf), [présentation](presentations/LinguaBridge_AI_Soutenance.pdf), [audit](FINAL_AUDIT.md).
- Le dépôt inclut le corpus synthétique et les résultats des jeux publics, sans texte brut externe. Le jeu [MASSIVE](https://huggingface.co/datasets/AmazonScience/massive) concerne les intentions et ne fournit pas les références de priorité recherchées. Aucun droit de redistribution des poids n’est présumé.
- [Guide oral PDF](docs/Guide_Soutenance.pdf) avec 40 questions et réponses · [Version et limites](RELEASE.md) · [Scénario vérifié](evaluation/scenario.txt).


## Flux de traitement et vérification

```mermaid
flowchart LR
  Streamlit --> FastAPI
  FastAPI --> Traduction --> Sentiment
  FastAPI --> SQLite
```

Pour vérifier une traduction, comparer les deux textes et leurs scores dans la même fiche avant de décider du niveau de priorité. Les comptes de démonstration et la base locale restent hors du dépôt.
