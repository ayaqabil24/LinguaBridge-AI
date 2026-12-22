# Traçabilité du mini-projet 16

Sources relues dans docs/cours, copies locales depuis Téléchargements hors Git : 5IIR- IADATA2.pdf p. 3–4 et 36–37 et Chapitre_4_Developpement_APIs_Intelligentes_Partie_1.pdf. Les trois variantes Dev App IA, le chapitre 4 complet et les chapitres 5 et 6 demandés n’ont pas été retrouvés dans les dossiers parcourus. Les rapprochements avec 5 et 6 suivent les intitulés fournis.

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
Officiel • administrateur | p.36 | création, suspension, rôle, réinitialisation et réglages persistants | app/main.py et frontend/Home.py | test_admin_cycle, test_retention | Validé localement
Officiel • évaluation et qualité perçue | p.37 | 24 messages, tweets externes, références humaines et revue qualitative | evaluate.py et evaluate_public.py | evaluation/error_analysis.md et public_metrics.json | Comparaison exploratoire sans panel indépendant
Officiel • tests et livraison | p.3–4 | scripts, Git, rapport | Tests.cmd | tests-results.txt | Local
Extension du sujet • cible selon profil | p.37 | choix manuel | frontend/Home.py | aucun | Facultatif non réalisé
Complément demandé • huit vues | ch.5 présumé | Streamlit | frontend/Home.py | scenario.py | Validé, huit vues dont Traduction contrôlée séparément
Complément demandé • packaging | ch.6 présumé | versions, scripts, Docker | pyproject.toml | Setup.cmd | Environnement Windows vérifié, voir audit pour Docker




## Critères communs et contrat du projet 16

Les pages indiquées sont les pages physiques du PDF. Le sujet permet d’adapter les routes proposées tout en conservant les fonctions et la cohérence REST. Les six routes indicatives sont conservées. Les responsabilités de l’agent, du responsable et de l’administration sont détaillées dans [la politique d’accès](ADMINISTRATION.md).

Exigence | Chapitre du cours | Implémentation | Fichier | Test | Statut
---|---|---|---|---|---
Contrat indicatif | Sujet p.36 | POST langue/detecter, traduction, sentiment, analyse-complete et analyse-lot, GET statistiques | app/main.py | test_models, test_batch, test_routes | Présent
Choisir et justifier le modèle | Sujet p.37 §6 | Langues, coûts et limites des modèles locaux | MODEL_CARD.md | test_destinations | Documenté
Ne pas présenter un score comme une certitude | Sujet p.3 et p.36 | Alerte de marge, absence de score de traduction, limites des probabilités | frontend/Home.py | screenshots/arabe.png | Vérifié visuellement
Tracer et documenter les appels | Sujet p.37, ch.4 p.11 et 17 | JSON, X-Request-ID, latence et OpenAPI | app/main.py | test_models et test_routes | Validé
Méthodes, codes et formats | ch.4 p.4–9 | GET, POST, PATCH, PUT, DELETE, 201, 401, 403, 404, 409, 413, 422, 429 et 503 | app/main.py | test_permissions, test_admin_cycle, test_size, test_limit, test_absent | Validé
Séparer modèle, API et données | ch.4 p.8 et 11 | Service NLP, routes et dépôt distincts, cache en mémoire | app/nlp.py, main.py et store.py | test_http | Validé
Validation côté serveur | ch.4 p.11 et 16–17 | Schémas Pydantic, bornes et rejet des champs en trop sur les messages | app/main.py | test_invalid, test_no_leak | Validé
Protéger les données | Sujet p.3 et 37, ch.4 p.11 | Traitement local, exemples fictifs en démonstration, refus de conservation | docs/SECURITY.md | test_retention, test_no_leak | Validé sur poste local
Scénarios négatifs | Sujet p.37 §9 | Texte vide, long, mixte, inconnu, cible invalide, lot incorrect et poids absents | tests/test_service.py | test_invalid, test_mixed, test_batch, test_absent | Validé
Présentation et livrables | Sujet p.37 §10 | Corpus, rapport comparatif, démonstration et tests | reports, GUIDE_SOUTENANCE.md | scenario.py | Voir audit
Démarche conseillée | Sujet p.3–4 | Besoins, acteurs, architecture, séquence et modèle de données | reports et docs/*.png | contrôle visuel | Schémas simplifiés
Contrôle de version | Sujet p.4 | Historique Git local, dépôt distant différé sur instruction | CHANGELOG.md | git log | Local uniquement

La limite de 50 lignes, les trois rôles JWT, le choix de SQLite, les quatre niveaux de priorité, Docker et les 18 diapositives relèvent des choix de réalisation ou du cahier des charges complémentaire. Le sujet fixe les trois acteurs mais ne prescrit pas JWT. Les autres supports pédagogiques ne sont pas reconstitués.
