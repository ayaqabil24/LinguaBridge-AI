# Traçabilité du mini-projet 16

Sources consultées dans Téléchargements, sans copie dans Git : 5IIR- IADATA2.pdf p. 3–4 et 36–37 et Chapitre_4_Developpement_APIs_Intelligentes_Partie_1.pdf. Les trois variantes Dev App IA, le chapitre 4 complet et les chapitres 5 et 6 demandés n’ont pas été retrouvés dans les dossiers parcourus. Les rapprochements avec 5 et 6 suivent les intitulés fournis.

Exigence | Chapitre du cours | Implémentation | Fichier | Test | Statut
---|---|---|---|---|---
Officiel • chaîne de services | p.3 et ch.4 | HTTP et inférence locale | app/main.py | test_http | Validé
Officiel • détection et limites | p.36–37 | score, marge, rejet | app/nlp.py | test_invalid, evaluate.py | Validé avec une erreur observée
Officiel • traduction facultative | p.36 | M2M100 | app/nlp.py | test_destinations | Validé
Officiel • sentiment et comparaison | p.36 | XLM-R et écart de classe | frontend/Home.py | scenario.py | Validé
Officiel • priorité | p.36 | règles ordonnées | app/nlp.py | test_rules | Validé
Officiel • lot | p.37 | CSV, progression, erreurs | frontend/csvtools.py | test_batch, scenario.py | Validé
Officiel • historique, statistiques et export | p.36 | SQLite et Plotly | app/store.py | test_permissions, test_export | Validé
Officiel • accès et quotas | ch.4 et p.37 | JWT et compteurs | app/main.py | test_auth, test_limit | Validé localement
Officiel • administrateur | p.36 | création de comptes, paramètres locaux | app/main.py | test_permissions | Partiel, configuration sur disque
Officiel • évaluation et qualité perçue | p.37 | synthèse et revue qualitative | evaluate.py | evaluation/error_analysis.md | Partiel, sans jury bilingue
Officiel • tests et livraison | p.3–4 | scripts, Git, rapport | Tests.cmd | tests-results.txt | Local
Extension du sujet • cible selon profil | p.37 | choix manuel | frontend/Home.py | aucun | Facultatif non réalisé
Complément demandé • huit vues | ch.5 présumé | Streamlit | frontend/Home.py | scenario.py | Validé, huit vues dont Traduction contrôlée séparément
Complément demandé • packaging | ch.6 présumé | versions, scripts, Docker | pyproject.toml | Setup.cmd | Partiel, Docker non construit


