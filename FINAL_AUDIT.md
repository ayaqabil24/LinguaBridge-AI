# Audit final de LinguaBridge AI 1.0.0

**26 critères sur 30 validés (86,7 %)**, quatre partiels. Un point par validation complète, zéro sinon. Le dénominateur et les critères proviennent de l’audit 0.9.0. Cette fraction ne mesure ni la précision des modèles ni une aptitude au déploiement industriel.

## Trois niveaux de validation

**Fonctionnelle — démonstration locale validée.** Sous Windows, les 50 tests ont réussi en 50,99 s. Une exécution antérieure sur environnement vierge est documentée dans PROGRESS.md. Le scénario agent a traité une réclamation arabe, un remerciement italien et le CSV, puis consulté historique, statistiques et traduction. Le scénario complet a désactivé puis réactivé la conservation et ouvert Swagger sur une base temporaire (evaluation/scenario.txt). Après relance, /ready et Streamlit ont répondu. Le message arabe a produit « Mon compte a été piraté et je ne peux pas y accéder. », sentiment négatif et priorité critique, sans id enregistré.

**Scientifique — résultats exploratoires.** Sur 180 tweets externes, détection 162/180 (F1 macro 0,944), sentiment 125/180 (0,694). Trois segments NTREX ont donné 90 traductions, moyenne par direction de 29,18 BLEU et 57,23 chrF. Les 29 premières directions ont été conservées après interruption, puis arabe vers italien a complété la série. Les empreintes des 12 sources ont été vérifiées. Voir [protocole et limites](docs/PUBLIC_EVALUATION.md). La priorité reste mesurée sur 24 exemples synthétiques. Aucun gain de productivité ou taux de fiabilité en production ne peut en être déduit.

**Industrielle — non validée.** Le test Docker Compose sur le même poste confirme l’API 1.0.0, Streamlit, la liaison interne, une inférence italien-français et une relecture SQLite après redémarrage de l’API, suivie de la suppression, sous UID 10001. La démonstration n’inclut pas de revue complète des dépendances, TLS, coffre, test de charge ou audit externe. Les poids restent exclus. La licence de redistribution de XLM-R et de sa conversion ONNX demeure non établie. Voir [sécurité](docs/SECURITY.md) et [modèles](MODEL_CARD.md).

## Vérifications

Critère | Statut | Preuve | Limite ou périmètre
---|---|---|---
Conformité au sujet|Validé|docs/COURSE_COMPLIANCE.md et docs/ADMINISTRATION.md|Scénario Edge réalisé en une exécution, extension de cible par profil facultative
Conformité aux cours|Partiellement validé|Sujet p.3–4 et 36–37, chapitre 4 partie 1, matrice documentée|Six autres PDF absents, aucune exigence extrapolée
Modèles fonctionnels|Validé|models.lock.json, test_models|Inférence CPU
Détection|Validé|evaluation/evaluation_results.csv|Erreur fr vers eu conservée
Traduction|Validé|evaluation/directions.csv|30 directions, 3 segments par direction, langue source fournie
Sentiment|Validé|test_models et matrices|Corpus restreint
Priorisation|Validé|test_rules, test_batch|Heuristique
Pipeline complet|Validé|test_http|Local
API REST|Validé|tests/test_service.py|Collection Postman non exécutée dans Postman
Swagger|Validé|screenshots/swagger.png|Ressources web nécessaires
Sécurité|Partiellement validé|docs/SECURITY.md, tests/test_release.py|Rôles et validations testés. Démonstration locale, fichier de mots de passe initiaux, pas de TLS ni de quotas distribués
Authentification|Validé|test_auth, test_admin_cycle, test_admin_only|Révocation après modification de compte
Persistance|Validé|test_permissions|SQLite local
Interface Streamlit|Validé|scenario.py et screenshots/administration.png|Parcours agent et administrateur sur base temporaire
Import CSV|Validé|test_batch, scénario Edge|6 lignes réussies et 1 ligne en erreur dans le téléchargement
Export|Validé|test_export et téléchargement Edge vérifié|Anglais vers français
Historique|Validé|screenshots/historique.png, test_permissions|Consultation et suppression contrôlées
Dashboard|Validé|screenshots/dashboard.png|Données enregistrées uniquement
Tests|Validé|tests-results.txt|50 réussis dont 42 initiaux, 0 échec, 0 ignoré, 50,99 s, couverture 95 % du backend et du module CSV
Évaluation|Partiellement validé|evaluation/public_metrics.json, public_predictions.csv et directions.csv|180 tweets et 90 traductions. Priorité sans référence externe, peu de segments
Packaging|Validé|Dockerfile, compose.yaml et evaluation/docker-smoke.txt|Image locale non privilégiée. Pas de déploiement distant
Git|Validé|git log et git remote -v|https://github.com/ayaqabil24/LinguaBridge-AI
Scripts Windows|Validé|Setup, Demo, Tests, Soutenance et Stop exécutés|Ouverture automatique désactivée pendant les essais, arrêt ciblé par terminaison des enfants
Documentation|Validé|README.md, MODEL_CARD.md et docs|Liens et fichiers locaux
Rapport|Validé|reports, Word et PDF 16 pages|Rendu LibreOffice Writer vérifié, pas de contrôle Microsoft Word natif
PowerPoint|Validé|presentations, 18 diapositives, 18 notes et PDF|Rendu LibreOffice Impress vérifié, pas de contrôle Microsoft PowerPoint natif
Captures réelles|Validé|screenshots, 12 PNG|Edge automatisé sur données fictives
Guide de soutenance|Validé|GUIDE_SOUTENANCE.md et FICHE_REVISION.md|Déroulé de six minutes non chronométré oralement
Absence de secrets dans Git|Validé|git ls-files, .gitignore et contrôle des variables|Contrôle des chemins et valeurs sensibles connues
Reproductibilité|Partiellement validé|.local/repro, Python 3.12.13, uv pip check, 50 tests|Même machine, notebook non lancé, aucune affirmation intermachine

## Décision de version

La version 1.0.0 désigne la première livraison universitaire permettant le parcours complet documenté. Les quatre validations partielles restent ouvertes. Le contrôle de la sécurité industrielle exige une infrastructure distincte. La priorité doit être jugée sur des annotations indépendantes. Les 30 directions ne comptent que trois segments chacune. La reproductibilité reste à vérifier sur un autre poste. L’absence de six PDF interdit de conclure sur leurs exigences précises. Le rendu visuel a été contrôlé dans LibreOffice, sans essai natif Microsoft Office.
