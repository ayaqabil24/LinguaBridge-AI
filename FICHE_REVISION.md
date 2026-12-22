# Fiche de révision

- **Architecture** — Streamlit communique par HTTP avec FastAPI. Le serveur valide les entrées, pilote les modèles et contrôle les écritures SQLite.
- **REST** — POST soumet, GET consulte, DELETE supprime. 401 signale une session invalide, 403 un rôle insuffisant, 422 un contenu invalide, 429 un quota dépassé, 503 une indisponibilité.
- **NLP** — Lingua compare des profils de caractères. SentencePiece segmente. M2M100 génère avec un faisceau de trois hypothèses. XLM-R classe avec softmax. La priorité s’explique par un mot reconnu.
- **Mesures** — précision = VP/(VP+FP), rappel = VP/(VP+FN), F1 = 2PR/(P+R). La macro moyenne les classes à poids égal. Médiane = centile 50. p95 = seuil sous lequel se trouvent environ 95 % des durées.
- **Repères** — 24 messages synthétiques, 23 langues correctement identifiées sur 24 messages, 21 paires stables sur 23, 50 tests, 95 % de couverture du backend et du module CSV. Sur 180 tweets, 162 langues et 125 sentiments corrects. Sur 30 directions NTREX, 29,18 BLEU et 57,23 chrF en moyenne. Ne pas extrapoler.
- **Sécurité** — Argon2 en base, JWT 1 h, autorisations par rôle, quotas, logs sans messages, rétention explicite. Démonstration locale uniquement.
- **Reproductibilité** — Python 3.12, versions figées, révisions et empreintes, tests sur base temporaire. Distinguer Git local et publication distante.
