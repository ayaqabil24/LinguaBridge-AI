# LinguaBridge AI — P0 inspection
P0 — Dossier vide, git init -b main, Python 3.14, 16 Go libres. Recherche PDF en cours. P1 — uv venv --python 3.12 .env312 et uv pip install en cours, python download.py lancé. P2 — app/nlp.py créé. À vérifier via .env312\Scripts\python -c "from app.nlp import *;print(analyze('Merci pour cette livraison rapide','en'))"
P1–P2 validées sur arabe et italien. tokenizers 1 remplacé par 0.22.2. PDF 5IIR p.3–4 et 36–37 et chapitre 4 partie 1 lus. P3 app/main.py et store.py créés. P6 en cours via python prepare.py puis python evaluate.py. Suite : Tests.cmd.
P4 frontend/Home.py et csvtools.py réalisés. P5 lancement Setup.cmd, Demo.cmd, Tests.cmd. P6 premier passage interrompu par détection eu, relancé avec abstention.
P5 première suite 33 tests réussis. Scénario Edge scenario.py, 10 captures, Stop.cmd OK. P6 python evaluate.py terminé, 23 traductions sur 24. P7 scripts et Docker créés. Relance Tests.cmd après correction couverture et ajout de 9 tests.
P5 définitif 42 tests réussis 54,52 s et couverture 94 % du périmètre. P7 Setup.cmd initialisé hors dépôt, docker compose config -q OK. P8 en cours. Reprise : .\Soutenance.cmd.
