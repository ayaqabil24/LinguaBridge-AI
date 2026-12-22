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

### 8. Lingua reconnaît la langue de 23 messages sur 24

La phrase « Ma carte a subi une fraude ce matin ! » est en français. Lingua propose le basque et la chaîne s’arrête. Le score relatif ne constitue pas une garantie.

### 9. M2M100 traduit directement de l’arabe au français

Les 418 millions de paramètres sont quantifiés pour le CPU. Le décodage explore trois possibilités à chaque étape. Aucun score de fidélité n’est affiché.

### 10. Le sentiment avant et après traduction

Le modèle vient du domaine des tweets. La classe correspond au score maximal après softmax. Les valeurs sont sensibles au contexte.

### 11. La priorité dépend de la situation

La première règle applicable gagne. Une négation peut provoquer une fausse alerte. Il faut donc lire le motif avant de transmettre le dossier.

### 12. FastAPI expose un contrat versionné

Je me connecte avec auth/login puis je saisis le jeton dans Authorize. Une requête invalide renvoie 422 et une indisponibilité du modèle 503.

### 13. Les droits dépendent du rôle

Argon2 protège les mots de passe en base. Un jeton expire après une heure. L’API limite le débit et les journaux excluent les messages.

### 14. Le tableau de bord reflète l’historique

Les données de cet écran sont synthétiques. L’absence d’enregistrement peut biaiser les tendances. Les erreurs HTTP couvrent le processus entier.

### 15. Résultats sur 24 exemples synthétiques

Chaque langue compte quatre exemples. Le F1 macro de détection vaut 0,837 en incluant la classe basque prédite. Les règles lexicales sont favorisées par le corpus.

### 16. Tests et lancement sous Windows

Setup installe les dépendances et contrôle les empreintes. Demo lance les deux services sur des ports réservés au projet. Tests exécute pytest et écrit son bilan.

### 17. Deux traductions changent de classe

Deux phrases anglaises passent au positif en arabe. Une plainte devient positive malgré la déception du client. Il faut des références bilingues pour juger la fidélité.

### 18. La décision reste à l’agent

Je conclus par les deux priorités de validation, une annotation indépendante et une mesure des erreurs par langue sur des messages anonymisés.

## Démonstration en six minutes

1. **0:00 à 0:40** — Se connecter comme agent. Montrer Dashboard et expliquer pourquoi il peut être vide.
2. **0:40 à 1:50** — Dans Analyse intelligente, saisir « عاجل! تم اختراق حسابي ولا أستطيع الدخول إليه ». Choisir Français, cocher l’enregistrement puis Analyser. Laisser le premier chargement se terminer. Lire la traduction, montrer la détection arabe et l’indicateur d’intrusion.
3. **1:50 à 2:35** — Ouvrir Comparaison linguistique. Comparer les trois probabilités. L’omission de l’interjection d’urgence illustre la nécessité de conserver l’original.
4. **2:35 à 3:10** — Analyser « Grazie mille per il servizio eccellente ». Montrer le sentiment positif et le remerciement qui réduit la priorité.
5. **3:10 à 4:15** — Importer data/demo.csv, colonne message, cible français, cocher la conservation. Montrer le rejet de la dernière ligne et télécharger les résultats.
6. **4:15 à 5:10** — Rechercher le message italien dans Historique, filtrer puis ouvrir Dashboard. Distinguer erreurs HTTP et erreurs par ligne.
7. **5:10 à 6:00** — Dans Swagger montrer POST /api/v1/analyse-complete, son schéma et le 422. Ouvrir tests-results.txt puis evaluation/confusion_matrices.png. Conclure sur la confusion français/basque.

## Questions du jury

**Pourquoi deux modèles neuronaux ?** La traduction génère une suite de mots alors que le sentiment attribue une classe au texte entier. Un modèle spécialisé par tâche permet de distinguer leurs erreurs. M2M100 évite de multiplier les fichiers par paire, XLM-R classe les deux versions sans devoir les traduire vers une langue pivot.

**Comment défendre le chiffre de 91,3 % ?** Deux classes changent parmi 23 paires. Le texte reconnu comme basque n’a pas de traduction comparable. La proportion est donc 21/23. Une conservation parfaite resterait compatible avec un contresens sur un mot technique.

**Pourquoi un F1 macro inférieur à l’exactitude ?** Le calcul donne le même poids à chaque étiquette observée, dont le basque sans exemple de référence. Son F1 nul pèse autant que celui du français. Le petit échantillon rend le résultat sensible à une seule erreur.

**Que garantit le jeton ?** Le serveur vérifie signature et expiration puis consulte le rôle en base. Le compte agent est limité à ses propres dossiers. Un JWT signé reste lisible. Aucun texte client n’y figure. TLS et rotation des clés restent à prévoir en production.

**Comment reprendre une expérience ?** Les versions Python figurent dans requirements.txt et les révisions de modèles dans models.lock.json. Setup.cmd vérifie les empreintes. prepare.py recrée les CSV puis evaluate.py exécute les inférences. Les durées varient avec la charge.

**Quels liens avec le cours ?** Le chapitre 4 motive les routes, le JSON et les statuts. Les thèmes du chapitre 5 correspondent à la session et à la progression. Ceux du chapitre 6 correspondent à Git, au manifeste et au packaging. Seul le chapitre 4 partie 1 a été retrouvé avec le sujet.

## Plan de secours

Si un service du projet occupe les ports, lancer Stop.cmd et attendre sa fermeture. Ne pas interrompre un autre logiciel. En cas de modèle manquant, utiliser Setup.cmd avec Internet. Sans réseau, afficher screenshots/arabe.png, italien.png, lot.png, historique.png, dashboard.png et swagger.png. Préciser qu’il s’agit de captures antérieures. Si Swagger ne charge pas ses ressources web, ouvrir /openapi.json ou la collection Postman. Utiliser les PDF si la suite Office manque.
