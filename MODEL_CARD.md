# Modèles CPU et politique de décision

Aya Qabil · Prototype universitaire. Voir [le manifeste](models.lock.json) pour les octets, SHA-256 et révisions complètes des fichiers et [le verrou Python](requirements.txt) pour les bibliothèques. Aucune mise à jour automatique des poids. Lancement depuis la racine. Pas de réentraînement.

## Détection

[lingua-language-detector 2.2.0](https://pypi.org/project/lingua-language-detector/2.2.0/) sous Apache-2.0, environ 162 Mio au téléchargement Windows. Modèles statistiques de caractères intégrés, toutes les langues du paquet en mode économique, sans réseau. Lingua permet une comparaison des deux premiers scores. Une marge sous 0,20 ou moins de 15 caractères déclenche une alerte. Quatre lettres au minimum. Un seul code dominant, y compris en cas de mélange. Les scores relatifs peuvent être excessivement confiants. fastText lid.176 nécessitait un artefact et une intégration supplémentaires, langdetect une gestion explicite de sa variabilité. Ces alternatives n’ont pas été mesurées.

## Traduction

[jncraton/m2m100_418M-ct2-int8](https://huggingface.co/jncraton/m2m100_418M-ct2-int8) révision 7c1b2620, MIT selon la fiche, environ 496 Mo avec vocabulaire. [M2M100](https://huggingface.co/facebook/m2m100_418M), 418 M de paramètres, SentencePiece, CTranslate2 int8, quatre threads et faisceau de trois candidats. Code source préfixé, cible imposée au décodeur, entrée limitée à 450 unités. Identité si même langue. Aucun score de fidélité. Un seul modèle couvre le besoin face à plusieurs paires MarianMT et au volume supérieur de NLLB distilled 600M. Aucune comparaison de qualité entre ces modèles.

## Sentiment

[Conversion ONNX](https://huggingface.co/onnx-community/twitter-xlm-roberta-base-sentiment-ONNX) révision 3112e85d, environ 296 Mo avec tokenizer. [CardiffNLP Twitter XLM-R base sentiment](https://huggingface.co/cardiffnlp/twitter-xlm-roberta-base-sentiment), 12 couches, dimension 768, 12 têtes, ONNX Runtime CPU quantifié, maximum 512 unités. Softmax sur trois logits dans l’ordre négatif, neutre, positif. Le maximum détermine la classe. La fiche de conversion ne précise pas de licence. Garder les poids en dehors de Git et clarifier les droits avant redistribution ou usage commercial. Les avis produits et les tweets diffèrent des réclamations. Les probabilités ne sont pas calibrées sur ce domaine. Un classifieur local à lexique aurait nécessité des données de calibration et une couverture dans chaque langue.

## Périmètre vérifié

Français, anglais, arabe, allemand, espagnol et italien en entrée et cible. Le corpus teste un cycle de six directions et le scénario ajoute arabe vers français. L’évaluation NTREX complète cette première expérience avec les 30 directions distinctes, à langue source imposée. Le sentiment seul peut recevoir d’autres langues sans garantie. Les chargements sont différés, partagés par processus et sérialisés. /ready vérifie la présence des fichiers. Setup et Soutenance vérifient les empreintes.

La priorité dépend du premier groupe lexical correspondant, dans l’ordre fraude ou intrusion, urgence ou blocage, remerciement, puis niveau normal par défaut. Le mot est affiché. Une négation comme « aucune fraude » peut provoquer un faux positif, une périphrase sans mot reconnu un faux négatif. Le sentiment négatif reste visible séparément.

## Revue des licences pour la version 0.9.1

| Composant | Constat | Distribution retenue |
|---|---|---|
| Lingua 2.2.0 | [Apache-2.0](https://pypi.org/project/lingua-language-detector/2.2.0/) | Installation par dépendance, aucun binaire suivi |
| [M2M100 original](https://huggingface.co/facebook/m2m100_418M) et [conversion CT2](https://huggingface.co/jncraton/m2m100_418M-ct2-int8) | MIT déclaré pour les deux | Téléchargement séparé, conserver les mentions MIT en cas de redistribution |
| [Cardiff NLP](https://huggingface.co/cardiffnlp/twitter-xlm-roberta-base-sentiment/tree/f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8) | Aucun champ licence explicite dans les métadonnées consultées à cette révision | Aucun droit de redistribution présumé |
| [Conversion ONNX](https://huggingface.co/onnx-community/twitter-xlm-roberta-base-sentiment-ONNX/tree/3112e85dea04f0019bf01282916588e3c9dd9bc8) | Pas de fiche de modèle ni de licence dédiée dans les fichiers de cette révision | Poids et tokenizer exclus de Git et des images Docker |

Les droits du moteur ONNX Runtime ne déterminent pas ceux des paramètres appris. Une conversion de format ne constitue pas une nouvelle autorisation. Vérifier les conditions avec les ayants droit avant partage des poids ou déploiement externe. Le dépôt ne conserve que les chemins, les empreintes et les révisions. Sous Docker, le répertoire artifacts est monté en lecture seule. Les sources externes de validation et leurs contraintes figurent dans [le protocole](docs/PUBLIC_EVALUATION.md).
