# LinguaBridge AI · Guide de soutenance
Aya Qabil · EMSI Rabat · 5IIR IA & Data · Projet 16 · 2026/2027

## Préparer la salle
Ouvrir le dossier du projet. Vérifier le fichier local %LOCALAPPDATA%\LinguaBridgeAI\demo.txt hors projection. Préparer le mot de passe de l’agent sans afficher la liste des comptes. Vérifier que les exemples sont synthétiques. Ouvrir le PDF des diapositives en secours et lancer Soutenance.cmd. Les repères de durée sont indicatifs.

## Discours des 18 diapositives

### 1. LinguaBridge AI
Bonjour. Nous présentons LinguaBridge AI, projet 16 du module de développement d’applications intelligentes. Que faire lorsqu’une personne signale un compte piraté dans une langue que l’agent ne lit pas ? Nous allons suivre ce message jusqu’à la décision de tri.

### 2. Les messages arrivent en six langues
Les clients écrivent dans six langues, parfois dans un même dossier. L’agent a besoin de comprendre le message et le responsable de voir les volumes. Nous avons choisi un traitement local pour limiter les transferts de contenu sensible.

### 3. Quel message faut-il traiter en premier ?
Comparons ces phrases. La première est hostile mais ne décrit pas un danger immédiat. La seconde est calme et pourtant le compte peut être compromis. C’est ce qui nous a conduites à séparer le sentiment de l’urgence.

### 4. Le rôle de l’agent
L’agent choisit sa langue de travail. Il peut relire l’original, comparer les probabilités et repérer un changement de classe. Une divergence invite à vérifier le texte avec un collègue bilingue avant de répondre.

### 5. Le traitement par lot
Nous avons prévu les fichiers clients. La première ligne du CSV contient les noms de colonnes. L’agent choisit celle du message. Dans notre exemple, six messages passent et la dernière ligne, un simple point d’interrogation, reste visible comme erreur.

### 6. Architecture locale
Le navigateur affiche Streamlit. Le client Python envoie du JSON à FastAPI, qui contrôle l’accès et orchestre les inférences. Les fonctions de persistance utilisent SQLite. Cette séparation permet de tester les modèles et les routes indépendamment.

### 7. Le parcours d’une réclamation
Une copie normalisée passe par le détecteur. La traduction est facultative. Le classifieur lit la source et, si elle existe, la traduction. Le service recherche les indices d’urgence dans la source. Une double autorisation commande l’écriture en base.

### 8. Lingua reconnaît la langue de 162 tweets sur 180
Sur 180 tweets, 162 langues ont été correctement identifiées. Sur les 18 erreurs, 17 correspondent à une abstention ou à une autre langue hors périmètre. Un message allemand a été pris pour de l’anglais. Un rejet peut donc bloquer une demande légitime.

### 9. M2M100 traduit directement de l’arabe au français
Ici, M2M100 traduit un signalement de piratage en français. L’information centrale subsiste mais l’interjection marquant l’urgence disparaît. Le modèle quantifié tient sur CPU. La règle d’urgence consulte l’arabe original, qui conserve cet indice.

### 10. Le sentiment avant et après traduction
Le remerciement italien est positif avant et après traduction. Chaque barre vient du softmax du classifieur. Le score renseigne sur la préférence du modèle entre trois classes. Il ne donne aucune garantie de fidélité de la traduction.

### 11. La priorité dépend de la situation
Les règles recherchent d’abord une intrusion ou une fraude, puis un blocage ou une urgence et enfin un remerciement. Le premier niveau reconnu gagne. Sans indice, la priorité reste normale. Une négation comme « aucune fraude » peut déclencher une fausse alerte.

### 12. FastAPI expose un contrat versionné
FastAPI génère le contrat OpenAPI. Swagger permet de reproduire les entrées et de voir les erreurs. Une cible non reconnue donne un code 422. Si le modèle manque, l’API renvoie 503. Chaque réponse comporte un identifiant de requête.

### 13. Les droits dépendent du rôle
Le rôle vient de la base de données. Une suspension ou un changement de rôle invalide le jeton déjà délivré. L’administrateur peut interdire la conservation à tous les utilisateurs sans supprimer les anciens dossiers.

### 14. Le tableau de bord reflète l’historique
Le tableau de bord regroupe les dossiers autorisés. La médiane décrit le traitement typique et le nombre urgent additionne les niveaux élevé et critique. Si beaucoup d’agents ne sauvegardent rien, les statistiques décrivent seulement la partie conservée.

### 15. Le sentiment sur 180 tweets annotés
Le contraste important est celui entre les 24 exemples synthétiques correctement classés en sentiment et les 125 bonnes réponses sur 180 tweets. La classe neutre concentre 22 erreurs. Ce résultat appelle à la prudence sur des réclamations réelles.

### 16. Tests et lancement sous Windows
La dernière suite a terminé 50 tests en 50,99 secondes. La couverture de 95 % porte sur le backend et le module CSV. Nous avons aussi parcouru l’interface dans Edge et relu un dossier après redémarrage de l’API dans Docker.

### 17. Traduction dans les 30 directions
Six langues donnent trente directions différentes. Trois segments NTREX par direction produisent 90 traductions. Les moyennes atteignent 29,18 BLEU et 57,23 chrF. Les références humaines évaluent un recouvrement textuel et le petit échantillon interdit de classer les langues.

### 18. La décision reste à l’agent
En conclusion, l’agent peut comprendre, comparer et justifier une priorité. Le prochain travail est de réunir des réclamations autorisées et annotées par plusieurs personnes, en particulier pour les dialectes et les négations. Le code et les mesures sont accessibles depuis le dépôt indiqué. Merci pour votre attention.


## Démonstration guidée en six minutes
1. 0:00 — Ouvrir http://127.0.0.1:8560. Entrer agent, renseigner le mot de passe local et cliquer sur Se connecter. Ouvrir Dashboard. Expliquer les chiffres présents ou l’absence de données.
2. 0:35 — Ouvrir Analyse intelligente. Coller le texte suivant, choisir Français, cocher Enregistrer le texte et les résultats, puis cliquer sur Analyser.
عاجل! تم اختراق حسابي ولا أستطيع الدخول إليه
3. 1:20 — Montrer le code ar, la traduction et la priorité critique. Lire le motif arabe. Expliquer le premier chargement, puis comparer les barres négatives des deux colonnes.
4. 1:55 — Cliquer sur Comparaison linguistique. Montrer que les deux classes sont identiques. Expliquer qu’une nuance a disparu malgré cette stabilité.
5. 2:25 — Revenir à Analyse intelligente. Remplacer le texte par « Grazie mille per il servizio eccellente ». Sélectionner Français et cliquer sur Analyser. Montrer la classe positive et le mot de remerciement.
6. 3:00 — Ouvrir Analyse CSV. Cliquer sur Exemple multilingue ou sélectionner data/demo.csv. Choisir message puis Français. Activer Enregistrer les analyses et cliquer sur Traiter le fichier.
7. 3:40 — Montrer la ligne rejetée et les six résultats. Cliquer sur Exporter en CSV. Ouvrir Historique, chercher « Grazie », choisir un dossier, puis effacer le filtre. Revenir au Dashboard pour expliquer le nombre de messages urgents.
8. 4:30 — Cliquer sur Déconnexion. Utiliser le compte admin hors projection. Ouvrir Administration et modèles puis Accès. Montrer les réglages. Sur la seule base de démonstration, décocher Autoriser la conservation sur demande, enregistrer, rouvrir Accès et rétablir le paramètre.
9. 5:15 — Ouvrir http://127.0.0.1:8160/docs. Développer POST /api/v1/analyse-complete et montrer text, target, save, puis le code 422. Ne pas afficher de jeton.
10. 5:45 — Afficher tests-results.txt et evaluation/public_results.png. Distinguer les deux corpus et conclure sur le rôle de l’agent.

## Lecture du code et des choix techniques
### Du navigateur au serveur
Dans frontend/Home.py, api() envoie une requête HTTP avec le JWT de session. Le formulaire évite une inférence à chaque frappe. Dans app/main.py, monitor() mesure la durée et vérifie la taille du flux. Message et Batch valident les champs. register() crée les différentes routes qui partagent process(). Un contrôle d’identité relit le rôle en base.
### Inférence et stockage
Dans app/nlp.py, analyze() maintient l’original et normalise sa copie. detect() compare les deux premiers scores de Lingua. translate() utilise SentencePiece et CTranslate2. sentiment() appelle ONNX Runtime puis normalise les logits. priority() parcourt des motifs ordonnés. Le cache réutilise les modèles et le verrou sérialise les inférences pour maîtriser la consommation mémoire.
Dans app/store.py, init() initialise les tables et migre les anciens comptes. save() ouvre une transaction et vérifie le paramètre de conservation avant de persister. history() limite les requêtes selon les droits. Dans app/main.py, stats() calcule distributions et durées sur les lignes accessibles.
### Mesure et reproductibilité
prepare.py génère les cas synthétiques. evaluate.py mesure les modules et la chaîne. public_data.py récupère les références par révision et contrôle leurs empreintes. evaluate_public.py sélectionne les indices avec la graine 16. Les fichiers models.lock.json et requirements.txt dissocient version des poids et versions Python. Les modèles restent hors Git.
### Lien avec le cours
Le sujet officiel p. 36–37 exige la chaîne et la comparaison. Le chapitre 4, partie 1, p. 11 et 16–17, motive la séparation des modèles, le versionnement, la validation et Swagger. Les supports TALN aident à expliquer la classification. Les chapitres 5 et 6 absents ne sont pas cités comme preuves. Consulter docs/COURSE_COMPLIANCE.md.

## Questions du jury et réponses
### 1. Quel est le problème métier précis ?
Orienter un message international sans perdre un signal urgent. Le bénéfice attendu est une lecture plus rapide. Aucun temps gagné en entreprise n’a été mesuré.

### 2. Pourquoi séparer urgence et sentiment ?
Le sentiment décrit le ton. Le risque dépend de faits, par exemple un accès compromis. Une phrase neutre peut donc être critique.

### 3. Quelle partie relève de l’IA ?
La détection statistique et les deux réseaux préentraînés fournissent des prédictions. La priorité est une décision déterministe expliquée par un motif.

### 4. Pourquoi avoir choisi six langues ?
Elles répondent au cahier des charges complémentaire. Les codes sont explicitement autorisés dans le contrat et la traduction a été exécutée dans les trente directions.

### 5. Pourquoi conserver l’original ?
Le décodeur peut perdre une négation ou un signal temporel. La source fournit une trace pour contrôler la traduction et ses conséquences.

### 6. Quelle différence entre une demande et un dossier ?
Une demande produit un résultat en mémoire. Elle devient un dossier consultable uniquement si le client demande la sauvegarde et si le serveur l’autorise.

### 7. Que fait la normalisation Unicode ?
NFC réunit les séquences canoniquement équivalentes lorsque possible. La réduction des espaces stabilise les entrées. La copie brute reste disponible.

### 8. Pourquoi quatre lettres au minimum ?
C’est une règle pratique pour éliminer certains fragments. Elle peut écarter un vrai appel « SOS ». Une file de revue manuelle serait utile pour ces rejets.

### 9. Comment Lingua mesure-t-il la langue ?
Il compare des régularités de caractères entre langues. La marge entre les deux premiers scores aide à identifier les cas ambigus. Le seuil de 0,20 reste heuristique.

### 10. Pourquoi le mode économique de Lingua ?
Il diminue les ressources demandées. Les messages courts peuvent être moins fiables. L’essai public documente les erreurs du mode choisi, sans comparaison contrôlée des deux modes.

### 11. Comment traitez-vous les messages mixtes ?
Le service fournit une seule langue dominante. Une évolution possible serait une segmentation par phrase avant détection, avec traitement à part des passages courts.

### 12. Quel est le rôle de SentencePiece ?
Il transforme la phrase en sous-unités adaptées au vocabulaire de M2M100. Le décodage effectue le chemin inverse après génération.

### 13. Pourquoi M2M100 ?
Un même modèle gère plusieurs directions sans gérer trente installations distinctes. Ce choix opérationnel ne prouve pas sa supériorité sur MarianMT ou NLLB.

### 14. Que signifie INT8 ?
La quantification représente des poids sur huit bits pour limiter la mémoire. Une perte de précision est possible. Une comparaison avec les poids originaux serait nécessaire pour la chiffrer.

### 15. Comment fonctionne le faisceau de trois hypothèses ?
À chaque étape, le décodeur conserve plusieurs suites candidates selon leurs scores. Cette recherche augmente le calcul et ne garantit pas une traduction fidèle.

### 16. Pourquoi refuser une traduction trop longue ?
Une troncature invisible risque d’éliminer la partie critique du message. Le service demande de scinder les passages dépassant les limites prévues.

### 17. Que se passe-t-il si la cible égale la source ?
La traduction renvoie le texte initial. Le dashboard exclut les paires identiques du calcul de divergence entre langues.

### 18. Comment XLM-R produit-il les probabilités ?
Le réseau produit trois logits. Le softmax calcule exp(zᵢ − max z) divisé par la somme de ces exponentielles. La soustraction évite les débordements numériques.

### 19. Pourquoi analyser les deux versions ?
Pour repérer une variation possible du ton. Elle peut venir de la traduction ou de l’instabilité du classifieur. Seule une revue bilingue peut arbitrer.

### 20. Qu’est-ce qu’un faux positif de priorité ?
Un message rassurant comme « aucune fraude » contient un mot critique. Une règle sans analyse de négation peut le classer trop haut.

### 21. Qu’est-ce qu’un faux négatif ?
Une intrusion décrite sans mot-clé connu peut rester normale. Ce cas justifie de mesurer le rappel critique sur un futur jeu indépendant.

### 22. Pourquoi une API REST ?
Un même contrat permet à Streamlit, aux tests et à des clients externes autorisés d’utiliser la même logique. Le préfixe v1 permet de faire évoluer le contrat.

### 23. Pourquoi POST pour analyser ?
Un corps JSON transporte le message sans l’inscrire dans l’URL. Une opération d’analyse peut aussi créer une ligne d’historique si l’utilisateur le choisit.

### 24. Que signifient 401, 403 et 404 ?
401 indique une authentification invalide ou absente. 403 refuse un privilège. Pour un dossier non autorisé, 404 limite la divulgation de son existence.

### 25. Comment les mots de passe sont-ils protégés ?
La base contient des hachages Argon2. Le fichier initial de démonstration reste lisible sur le poste et doit être protégé. En production, supprimer ce mode de distribution.

### 26. Que protège la signature JWT ?
Elle permet de vérifier l’intégrité du jeton. Le contenu reste lisible. La validation contrôle aussi l’expiration, le compte actif et sa révision en base.

### 27. Comment révoquer un jeton avant une heure ?
La modification du compte augmente sa révision. Un jeton portant l’ancienne valeur échoue au prochain contrôle d’identité.

### 28. Comment limiter les abus ?
Le serveur compte les appels par adresse sur une minute et borne les corps à 150 000 octets, y compris en flux. Les compteurs mémoire ne sont pas partagés entre processus.

### 29. Comment protégez-vous l’historique ?
Les requêtes SQL paramétrées tiennent compte du propriétaire et du rôle. Le responsable peut consulter, tandis que la suppression exige la propriété ou le rôle admin.

### 30. Pourquoi SQLite ?
Le déploiement local est simple, avec transactions et stockage fichier. Une forte concurrence d’écriture nécessiterait une autre étude, par exemple avec PostgreSQL.

### 31. Comment fonctionne le CSV ?
Le client contrôle UTF-8, l’en-tête, la taille et les lignes. Il appelle la route de lot ligne par ligne pour montrer la progression. L’export neutralise certains préfixes de formule.

### 32. Comment calcule-t-on précision, rappel et F1 ?
La précision vaut VP/(VP+FP), le rappel VP/(VP+FN). F1 est leur moyenne harmonique. Le macro-F1 accorde le même poids à chaque classe.

### 33. Comment lire la matrice de confusion ?
Les lignes représentent les références et les colonnes les décisions. Parmi 60 neutres, 38 restent neutres, 10 passent au négatif et 12 au positif.

### 34. Pourquoi 90 % d’exactitude et 0,944 de F1 macro en langue ?
Les prédictions hors périmètre pénalisent le rappel. La macro est calculée sur les six langues attendues, sans intégrer la classe de rejet comme septième classe du F1.

### 35. Le corpus externe est-il indépendant ?
Il est distinct des phrases du prototype. Les tweets viennent de la même famille de travaux que le modèle. L’absence totale de recoupement avec le préentraînement n’est pas prouvée.

### 36. Que mesure le taux de conservation ?
Sur 23 traductions synthétiques comparables, 21 gardent la classe, soit 91,3 %. Une phrase française détectée comme basque ne fournit aucune paire comparable.

### 37. Comment interpréter BLEU et chrF ?
BLEU compare les séquences de mots avec pénalité de brièveté. chrF combine précision et rappel de séquences de caractères. Une seule référence ne couvre pas toutes les formulations correctes.

### 38. Pourquoi la médiane du pipeline est-elle inférieure à celle de la traduction isolée ?
Les passes isolées précèdent la chaîne complète et peuvent réchauffer les caches. Les mesures ne sont pas simultanées. Les médianes ne s’ajoutent pas.

### 39. Que prouvent les 50 tests ?
Ils confirment les cas observés sur la version testée. Les parcours navigateur et le redémarrage Docker complètent pytest. La couverture ne garantit ni la qualité linguistique ni la sécurité industrielle.

### 40. Que faudrait-il avant un déploiement réel ?
Obtenir les droits nécessaires, valider les erreurs critiques avec des annotateurs indépendants, imposer TLS et une politique de conservation, puis tester la charge, les sauvegardes et les incidents.


## Plan de secours
### Internet indisponible
Avec les dépendances et poids déjà présents, démarrer Demo.cmd. L’inférence reste locale. Swagger peut dépendre de ressources externes. Montrer alors http://127.0.0.1:8160/openapi.json et screenshots/swagger.png. Ouvrir les fichiers PDF locaux à la place de GitHub.
### Docker indisponible
Utiliser le lancement Windows natif. Montrer evaluation/docker-smoke.txt comme preuve d’un essai antérieur. Si les ports sont occupés par une autre application, ne pas la fermer. Utiliser les captures.
### Modèle absent ou illisible
Consulter /ready puis le message de Setup.cmd. Si Internet est disponible, Setup.cmd récupère les fichiers manquants. Un fichier corrompu nécessite une vérification de son empreinte et sa mise à l’écart avant téléchargement. Hors ligne, montrer les captures réelles dans l’ordre arabe, italien, lot, historique et dashboard. Préciser qu’elles proviennent d’une exécution antérieure.
### Erreur en direct
Après un 401, se reconnecter. Après un 429, attendre une minute. Avec un CSV invalide, revenir à data/demo.csv. Si le bouton de sauvegarde est grisé, consulter la politique de conservation. Pour arrêter uniquement cette session, lancer Stop.cmd.
