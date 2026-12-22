# LinguaBridge AI · Guide oral d’Aya Qabil

## Préparation

Lancer Soutenance.cmd depuis la racine. Préparer le mot de passe agent de %LOCALAPPDATA%\LinguaBridgeAI\demo.txt hors projection. Garder data/demo.csv et tests-results.txt ouverts. Vérifier que les ports 8160 et 8560 sont disponibles. Se limiter aux exemples synthétiques.

## Fil oral des 18 diapositives

### 1. LinguaBridge AI

Comment orienter une réclamation dont l’agent ne comprend pas la langue ? Je présente le projet 16 à partir d’un compte piraté.

### 2. Les messages arrivent en six langues

Un responsable doit suivre les tendances. L’agent doit d’abord comprendre chaque message sans envoyer le texte à un service externe.

### 3. Quel message faut-il traiter en premier ?

Une critique exprime un mécontentement. Un compte piraté justifie une intervention immédiate, même si le client garde un ton calme.

### 4. Le rôle de l’agent

En cas de divergence, la décision revient à la personne qui examine le dossier. Une traduction fluide peut inverser le ton.

### 5. Le traitement par lot

Le fichier de démonstration contient six messages et un point d’interrogation. Je montre la progression, puis l’erreur et l’export.

### 6. Architecture locale

La séparation permet de tester l’API sans interface. SQLite reste derrière une couche de persistance qui filtre les dossiers par rôle.

### 7. Le parcours d’une réclamation

La validation précède les inférences. Sans langue cible, le service omet la traduction et calcule le sentiment sur la source.

### 8. Lingua reconnaît la langue de 162 tweets sur 180

Les six langues ont chacune 30 exemples. Lingua attribue 17 textes à une autre langue ou s’abstient. Un tweet allemand reçoit une étiquette anglaise.

### 9. M2M100 traduit directement de l’arabe au français

Le modèle quantifié traduit directement. Sur 90 traductions NTREX, les moyennes par direction atteignent 29,18 BLEU et 57,23 chrF. Chaque direction ne comporte que trois phrases.

### 10. Le sentiment avant et après traduction

Le modèle vient du domaine des tweets. La classe correspond au score maximal après softmax. Les valeurs sont sensibles au contexte.

### 11. La priorité dépend de la situation

La première règle applicable gagne. Une négation peut provoquer une fausse alerte. Il faut donc lire le motif avant de transmettre le dossier.

### 12. FastAPI expose un contrat versionné

Je me connecte avec auth/login puis je saisis le jeton dans Authorize. Une requête invalide renvoie 422 et une indisponibilité du modèle 503.

### 13. Les droits dépendent du rôle

Je montre le réglage de conservation sur une base de démonstration. Même avec une demande d’enregistrement, le serveur bloque l’écriture si la conservation est désactivée.

### 14. Le tableau de bord reflète l’historique

Les données de cet écran sont synthétiques. L’absence d’enregistrement peut biaiser les tendances. Les erreurs HTTP couvrent le processus entier.

### 15. Le sentiment sur 180 tweets annotés

Le F1 macro atteint 0,694. Sur 60 tweets neutres, 22 sont mal classés. Chaque langue ne compte que 30 tweets. Le test appartient à la même famille de travaux que le modèle.

### 16. Tests et lancement sous Windows

Les 42 tests précédents et les huit nouveaux passent sur le même poste. Une image Docker séparée exécute aussi une traduction et vérifie la persistance.

### 17. Traduction dans les 30 directions

Trois segments NTREX par direction, avec langue source imposée. BLEU compare les suites de mots et chrF les caractères. Les scores ne sont pas des pourcentages de fidélité.

### 18. La décision reste à l’agent

Sur les exemples synthétiques, 21 traductions sur 23 conservent la classe, malgré un contresens observé. Les prochaines étapes sont une annotation indépendante et des tests sur des réclamations autorisées.

## Démonstration en six minutes

1. **0:00 à 0:40** — Se connecter comme agent. Montrer Dashboard et expliquer pourquoi il peut être vide.
2. **0:40 à 1:50** — Dans Analyse intelligente, saisir « عاجل! تم اختراق حسابي ولا أستطيع الدخول إليه ». Choisir Français, cocher l’enregistrement puis Analyser. Laisser le premier chargement se terminer. Lire la traduction, montrer la détection arabe et l’indicateur d’intrusion.
3. **1:50 à 2:35** — Ouvrir Comparaison linguistique. Comparer les trois probabilités. L’omission de l’interjection d’urgence illustre la nécessité de conserver l’original.
4. **2:35 à 3:10** — Analyser « Grazie mille per il servizio eccellente ». Montrer le sentiment positif et le remerciement qui réduit la priorité.
5. **3:10 à 4:15** — Importer data/demo.csv, colonne message, cible français, cocher la conservation. Montrer le rejet de la dernière ligne et télécharger les résultats.
6. **4:15 à 5:10** — Rechercher le message italien dans Historique, filtrer puis ouvrir Dashboard. Distinguer erreurs HTTP et erreurs par ligne.
7. **5:10 à 6:00** — Dans Swagger montrer POST /api/v1/analyse-complete, son schéma et le 422. Montrer les 50 tests puis evaluation/public_results.png. Expliquer pourquoi 125/180 sur les tweets nuance le 24/24 synthétique.

## Questions du jury

**Pourquoi deux modèles neuronaux ?** La traduction génère une suite de mots alors que le sentiment attribue une classe au texte entier. Un modèle spécialisé par tâche permet de distinguer leurs erreurs. M2M100 évite de multiplier les fichiers par paire, XLM-R classe les deux versions sans devoir les traduire vers une langue pivot.

**Comment défendre le chiffre de 91,3 % ?** Deux classes changent parmi 23 paires. Le texte reconnu comme basque n’a pas de traduction comparable. La proportion est donc 21/23. Une conservation parfaite resterait compatible avec un contresens sur un mot technique.

**Pourquoi un F1 macro inférieur à l’exactitude ?** Le calcul donne le même poids à chaque étiquette observée, dont le basque sans exemple de référence. Son F1 nul pèse autant que celui du français. Le petit échantillon rend le résultat sensible à une seule erreur.

**Que garantit le jeton ?** Le serveur vérifie signature et expiration puis consulte le rôle en base. Le compte agent est limité à ses propres dossiers. Un JWT signé reste lisible. Aucun texte client n’y figure. TLS et rotation des clés restent à prévoir en production.

**Comment reprendre une expérience ?** Les versions Python figurent dans requirements.txt et les révisions de modèles dans models.lock.json. Setup.cmd vérifie les empreintes. prepare.py recrée les CSV puis evaluate.py exécute les inférences. Les durées varient avec la charge.

**Quels liens avec le cours ?** Le chapitre 4 motive les routes, le JSON et les statuts. Les thèmes du chapitre 5 correspondent à la session et à la progression. Ceux du chapitre 6 correspondent à Git, au manifeste et au packaging. Seul le chapitre 4 partie 1 a été retrouvé avec le sujet.

## Plan de secours

Si un service du projet occupe les ports, lancer Stop.cmd et attendre sa fermeture. Ne pas interrompre un autre logiciel. En cas de modèle manquant, utiliser Setup.cmd avec Internet. Sans réseau, afficher screenshots/arabe.png, italien.png, lot.png, historique.png, dashboard.png et swagger.png. Préciser qu’il s’agit de captures antérieures. Si Swagger ne charge pas ses ressources web, ouvrir /openapi.json ou la collection Postman. Utiliser les PDF si la suite Office manque.

## Questions sur les nouveaux résultats

**Pourquoi 69,44 % alors que le jeu initial donnait 24/24 ?** Le jeu initial était court, explicite et construit pour tester les fonctions. Les 180 tweets comprennent dix messages par classe et par langue. Sur les 60 neutres, dix basculent au négatif et douze au positif. Ces erreurs rendent le résultat externe plus instructif. Ce corpus reste différent des demandes clients.

**Que signifie 29,18 BLEU ?** C’est la moyenne de 30 scores calculés chacun sur trois segments NTREX. BLEU compare des séquences de mots et chrF des caractères. Une traduction correcte peut employer une formulation différente de la référence. Le test ne mesure pas les erreurs de détection car il fournit la langue source.

**Que montrer pour l’administration ?** En fin de démonstration, ouvrir une session admin sur la base de démonstration. Montrer Accès, désactiver la conservation et enregistrer. Revenir dans Accès après actualisation, rétablir la valeur initiale et enregistrer. La désactivation empêche les nouvelles écritures sans effacer les dossiers existants. Le contrôle automatisé a été réalisé sur un profil temporaire.
