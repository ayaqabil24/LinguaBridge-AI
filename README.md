# LinguaBridge AI

**Aya Qabil** · EMSI Rabat · 5IIR IA & Data · 2026/2027 · Projet 16

Une réclamation peut révéler un compte piraté même si le client reste calme. LinguaBridge AI traduit le message, compare son sentiment avant et après traduction et affiche le mot qui motive le niveau d’urgence. L’agent garde accès à l’original.

![Réclamation synthétique analysée en arabe et en français](screenshots/arabe.png)

## Lancer sous Windows

Depuis PowerShell à la racine avec uv installé, Internet au premier démarrage et quelques Go libres. Python 3.12 est géré par uv. Sur ce poste la configuration initiale est faite.

```powershell
.\Setup.cmd
.\Demo.cmd
```

Ouvrir [Streamlit](http://127.0.0.1:8560), consulter les comptes locaux **agent**, **responsable**, **admin** dans `%LOCALAPPDATA%\LinguaBridgeAI\demo.txt`. Ne pas partager ce fichier. Utiliser [Swagger](http://127.0.0.1:8160/docs) pour explorer les routes. Arrêter avec `.\Stop.cmd`. Le lanceur vérifie les ports avant démarrage. La fermeture cible ses processus enfants.

Dans Analyse intelligente, choisir la cible ou désactiver la traduction. Cocher la conservation pour alimenter Historique et Dashboard. La page CSV accepte 50 lignes et 1 Mo au maximum. Essayer [le fichier multilingue](data/demo.csv) dont la dernière ligne doit échouer. La [démonstration guidée](GUIDE_SOUTENANCE.md) accompagne Soutenance.cmd.

## Architecture et API

Streamlit et Plotly → HTTP JSON → FastAPI et Pydantic → [services NLP](app/nlp.py) et [dépôt SQLite](app/store.py). Les requêtes utilisent un JWT pendant une heure. Aucune origine web tierce n’est autorisée par CORS. La connexion HTTP entre services est locale.

```powershell
$base = 'http://127.0.0.1:8160/api/v1'
$login = @{username='agent';password=(Read-Host -MaskInput)} | ConvertTo-Json
$token = (Invoke-RestMethod "$base/auth/login" -Method Post -ContentType application/json -Body $login).access_token
Invoke-RestMethod "$base/analyse-complete" -Method Post -Headers @{Authorization="Bearer $token"} -ContentType application/json -Body '{"text":"Grazie mille per il servizio eccellente","target":"fr","save":false}'
```

Exemple PowerShell 7. Importer [la collection Postman](docs/LinguaBridge.postman_collection.json), renseigner password localement et exécuter dans l’ordre sur une base de démonstration. Elle enregistre puis supprime son propre exemple. Ne jamais republier une collection contenant des variables locales renseignées.

## Reproduire les résultats

```powershell
.\Tests.cmd
.\.env312\Scripts\python.exe prepare.py
.\.env312\Scripts\python.exe evaluate.py
```

[42 tests réussis en 54,52 s](tests-results.txt), couverture du backend et du module CSV de 94 %. Le scénario Edge séparé se lance avec scenario.py sur une instance de démonstration isolée. Définir LB_DATA avec le même dossier temporaire pour le serveur et le scénario. Ce script ajoute des données et remplace les captures.

| Analyse sur exemples synthétiques | Exactitude | F1 macro |
|---|---:|---:|
| Langue | 23/24 | 0,837 |
| Sentiment original | 24/24 | 1,000 |
| Priorité lexicale | 24/24 | 1,000 |

Les résultats concernent quatre phrases par langue. Les règles ont un avantage sur ces exemples explicites. La détection a rejeté une phrase française comme basque. Le sentiment reste stable pour 21 traductions sur 23. Ce chiffre ne mesure pas la fidélité. La médiane du pipeline sur CPU atteint 1,15 s et le p95 3,19 s, hors HTTP et persistance. [Mesures complètes](evaluation/evaluation_results.json) et [sorties individuelles](evaluation/evaluation_results.csv).

![Tableau de bord sur exemples synthétiques](screenshots/dashboard.png)

## Limites et perspectives

[Deux modèles quantifiés et Lingua](MODEL_CARD.md) couvrent le français, l’anglais, l’arabe, l’italien, l’espagnol et l’allemand. Relire les phrases mixtes, les négations et les traductions. Des évaluations bilingues indépendantes et un choix manuel de langue source sont prioritaires. Le prototype local n’est pas destiné à des dossiers réels. SQLite conserve les textes autorisés sans chiffrement applicatif. Protéger le dossier local. En production prévoir TLS, quotas et révocation centralisés, politique de rétention, sauvegardes et gestion de secrets.

Docker facultatif après téléchargement des poids, via `docker compose up --build`. Le volume state contient /state/demo.txt dans le conteneur API. Configuration vérifiée seulement. Ne pas lancer simultanément avec Demo.cmd.

## Documentation

- [Conformité au cours](docs/COURSE_COMPLIANCE.md), [rapport](reports/LinguaBridge_AI_Rapport.pdf), [présentation](presentations/LinguaBridge_AI_Soutenance.pdf), [audit](FINAL_AUDIT.md).
- Corpus synthétique créé pour ce projet, sans données publiques intégrées. Le jeu [MASSIVE](https://huggingface.co/datasets/AmazonScience/massive) concerne les intentions et ne fournit pas les références de priorité recherchées. Aucun droit de redistribution des poids n’est présumé.
- Dépôt envisagé, non publié par ce projet : `ayaqabil24/LinguaBridge-AI`. Description proposée « Analyse locale de réclamations en six langues avec traduction neuronale, comparaison du sentiment et priorité expliquée ». Topics proposés `multilingual-nlp`, `fastapi`, `streamlit`, `machine-translation`, `onnxruntime`, `sentiment-analysis`.
