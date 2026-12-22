# Audit de livraison locale · 0.9.0

**23/30 critères validés, soit 76.7 %**. Un point par critère validé et zéro pour chaque validation partielle ou absente. Ce taux mesure la vérification du prototype local et ne qualifie pas un usage en production. Aucun tag v1.0.0, aucune publication. Réexaminer les droits du modèle ONNX avant toute redistribution. Les mesures et tests sont des instantanés de cette machine.

Critère | Statut | Preuve | Limite ou périmètre
---|---|---|---
Conformité au sujet|Partiellement validé|docs/COURSE_COMPLIANCE.md|Paramétrage administratif sur disque, création de comptes dans l’interface
Conformité aux cours|Partiellement validé|5IIR p.3–4 et 36–37, chapitre 4 partie 1|Six PDF demandés non retrouvés
Modèles fonctionnels|Validé|models.lock.json, test_models|Inférence CPU
Détection|Validé|evaluation/evaluation_results.csv|Erreur fr vers eu conservée
Traduction|Validé|test_destinations et screenshots/traduction.png|Six cibles testées, pas toutes les paires
Sentiment|Validé|test_models et matrices|Corpus restreint
Priorisation|Validé|test_rules, test_batch|Heuristique
Pipeline complet|Validé|test_http|Local
API REST|Validé|tests/test_service.py|Collection Postman non exécutée dans Postman
Swagger|Validé|screenshots/swagger.png|Ressources web nécessaires
Sécurité|Partiellement validé|test_limit, test_permissions|Secrets de démonstration sur disque, quotas mémoire, pas de TLS
Authentification|Validé|test_auth et connexion Edge|Durée du jeton 1 h
Persistance|Validé|test_permissions|SQLite local
Interface Streamlit|Validé|screenshots et scenario.py|Huit vues parcourues avec contrôle séparé de Traduction
Import CSV|Validé|screenshots/lot.png, test_csv_error|50 lignes
Export|Validé|test_export et téléchargement Edge vérifié|Anglais vers français
Historique|Validé|screenshots/historique.png, test_permissions|Consultation et suppression contrôlées
Dashboard|Validé|screenshots/dashboard.png|Données enregistrées uniquement
Tests|Validé|tests-results.txt|42 réussis, 0 échec, 0 ignoré, 54,52 s
Évaluation|Partiellement validé|evaluation/evaluation_results.json|Synthétique, sans annotation indépendante ni référence humaine de traduction
Packaging|Partiellement validé|pyproject.toml, Setup.cmd, docker compose config -q|Image Docker non construite et installation vierge non rejouée
Git|Validé|git log et git remote -v|Local, aucun dépôt distant
Scripts Windows|Validé|Setup, Demo, Tests, Soutenance et Stop exécutés|Ouverture automatique désactivée pendant les essais, arrêt ciblé par terminaison des enfants
Documentation|Validé|README.md, MODEL_CARD.md et docs|Liens et fichiers locaux
Rapport|Partiellement validé|reports, archive DOCX contrôlée, PDF de 14 pages vérifié|Rendu Word non vérifié, soffice.exe absent
PowerPoint|Validé|presentations, 18 diapositives et 18 notes, validation structurelle et rendu|PDF rasterisé, pas de vérification dans PowerPoint
Captures réelles|Validé|screenshots, 11 PNG|Edge automatisé
Guide de soutenance|Validé|GUIDE_SOUTENANCE.md et FICHE_REVISION.md|Déroulé de six minutes non chronométré oralement
Absence de secrets dans Git|Validé|git ls-files, .gitignore et contrôle des variables|Contrôle des chemins et valeurs sensibles connues
Reproductibilité|Partiellement validé|prepare.py, evaluate.py, tests sur base isolée|Hors deuxième machine et notebook non lancé

## Contrôles complémentaires

Les inférences ne nécessitent aucune API payante. Le téléchargement initial et les ressources de Swagger peuvent demander Internet. Les entrées mixtes ne sont pas segmentées. Le test de panne réseau couvre le lanceur avec un processus arrêté. Le test de modèle absent provoque une véritable erreur de chargement. Le premier lancement de la traduction anglaise seule a pris 7 169 ms, chargement compris. Le CSV téléchargé contient « Le paquet arrive demain matin. » pour « The package will arrive tomorrow morning. ». Les résultats mesurés sur la chaîne chaude figurent dans evaluation/latency_results.csv.

