# Modèles CPU et politique de décision

Aya Qabil · Prototype universitaire. Voir [le manifeste](models.lock.json) pour les octets, SHA-256 et révisions complètes des fichiers et [le verrou Python](requirements.txt) pour les bibliothèques. Aucune mise à jour automatique des poids. Lancement depuis la racine. Pas de réentraînement.

## Détection

[lingua-language-detector 2.2.0](https://pypi.org/project/lingua-language-detector/2.2.0/) sous Apache-2.0, environ 162 Mio au téléchargement Windows. Modèles statistiques de caractères intégrés, toutes les langues du paquet en mode économique, sans réseau. Lingua permet une comparaison des deux premiers scores. Une marge sous 0,20 ou moins de 15 caractères déclenche une alerte. Quatre lettres au minimum. Un seul code dominant, y compris en cas de mélange. Les scores relatifs peuvent être excessivement confiants. fastText lid.176 nécessitait un artefact et une intégration supplémentaires, langdetect une gestion explicite de sa variabilité. Ces alternatives n’ont pas été mesurées.

## Traduction

[jncraton/m2m100_418M-ct2-int8](https://huggingface.co/jncraton/m2m100_418M-ct2-int8) révision 7c1b2620, MIT selon la fiche, environ 496 Mo avec vocabulaire. [M2M100](https://huggingface.co/facebook/m2m100_418M), 418 M de paramètres, SentencePiece, CTranslate2 int8, quatre threads et faisceau de trois candidats. Code source préfixé, cible imposée au décodeur, entrée limitée à 450 unités. Identité si même langue. Aucun score de fidélité. Un seul modèle couvre le besoin face à plusieurs paires MarianMT et au volume supérieur de NLLB distilled 600M. Aucune comparaison de qualité entre ces modèles.

## Sentiment

[Conversion ONNX](https://huggingface.co/onnx-community/twitter-xlm-roberta-base-sentiment-ONNX) révision 3112e85d, environ 296 Mo avec tokenizer. [CardiffNLP Twitter XLM-R base sentiment](https://huggingface.co/cardiffnlp/twitter-xlm-roberta-base-sentiment), 12 couches, dimension 768, 12 têtes, ONNX Runtime CPU quantifié, maximum 512 unités. Softmax sur trois logits dans l’ordre négatif, neutre, positif. Le maximum détermine la classe. La fiche de conversion ne précise pas de licence. Garder les poids en dehors de Git et clarifier les droits avant redistribution ou usage commercial. Les avis produits et les tweets diffèrent des réclamations. Les probabilités ne sont pas calibrées sur ce domaine. Un classifieur local à lexique aurait nécessité des données de calibration et une couverture dans chaque langue.

## Périmètre vérifié

Français, anglais, arabe, allemand, espagnol et italien en entrée et cible. Le corpus teste un cycle de six directions et le scénario ajoute arabe vers français. Les 30 directions distinctes n’ont pas toutes été évaluées. Le sentiment seul peut recevoir d’autres langues sans garantie. Les chargements sont différés, partagés par processus et sérialisés. /ready vérifie la présence des fichiers. Setup et Soutenance vérifient les empreintes.

La priorité dépend du premier groupe lexical correspondant, dans l’ordre fraude ou intrusion, urgence ou blocage, remerciement, puis niveau normal par défaut. Le mot est affiché. Une négation comme « aucune fraude » peut provoquer un faux positif, une périphrase sans mot reconnu un faux négatif. Le sentiment négatif reste visible séparément.
