# Évaluation externe reproductible

## Protocole fixé avant lecture des résultats

Les 24 messages initiaux restent inchangés. Aucun ajustement des modèles, du seuil de détection ou des règles de priorité sur les jeux publics. Sélection déterministe avec Python 3.12 et graine 16. Les révisions, chemins et SHA-256 des douze fichiers sont consignés dans [le manifeste](../evaluation/public_sources.json). Seuls les résultats numériques, les étiquettes et les indices figurent dans Git.

### Détection et sentiment

[Cardiff NLP, Tweet Sentiment Multilingual](https://huggingface.co/datasets/cardiffnlp/tweet_sentiment_multilingual), partition test exclusivement, arabe, anglais, français, allemand, italien et espagnol. Pour chaque langue, échantillonnage sans remise de 10 messages par étiquette, dans l’ordre négatif, neutre, positif, soit 180 observations. La langue du sous-ensemble sert de référence. Les abstentions et les langues prédites hors des six sont des erreurs. Le macro-F1 langue porte sur les six classes attendues, la dernière ligne et colonne de la matrice regroupe le hors-périmètre. Le macro-F1 du sentiment porte sur trois classes. Les deux modèles sont testés séparément pour ne pas supprimer les erreurs de langue.

Il s’agit d’un jeu indépendant des auteurs du prototype et des 24 phrases, issu de la même famille de travaux que le classifieur. L’absence de recoupement avec le préentraînement n’est pas démontrée. Les tweets ne représentent pas une population de clients. Respecter les conditions par sous-corpus et les conditions Twitter indiquées dans la fiche. Ne pas redistribuer les textes.

### Traduction

[Microsoft Translator, NTREX-128](https://github.com/MicrosoftTranslator/NTREX), newstest2019, [CC BY-SA 4.0](https://github.com/MicrosoftTranslator/NTREX/blob/main/LICENSE.md). Le fichier source anglais et les cinq traductions humaines sont alignés par numéro de ligne. Trois indices identiques pour toutes les directions sont tirés sans remise. La langue source de référence est fournie au moteur afin de séparer la traduction de la détection. Le système traduit directement chaque paire ordonnée de langues distinctes, soit 30 directions et 90 sorties. Les paires non anglophones comparent deux traductions humaines de la même source anglaise.

SacreBLEU 2.5.1, BLEU de corpus avec tokenisation intl et ordre effectif, chrF par défaut sur caractères. Les signatures figurent dans le JSON. Les moyennes accordent le même poids à chaque direction. Ces scores de 0 à 100 mesurent le recouvrement avec une référence unique. Trois segments par paire ne permettent ni classement fiable des langues ni affirmation de fidélité sémantique. Les temps de ce passage incluent la concurrence des autres vérifications. Ils ne remplacent pas la mesure de latence de référence.

### Reproduction

Depuis la racine après Setup.cmd, utiliser un environnement distinct pour les métriques.

```powershell
uv venv --python 3.12 .local/repro
uv pip install --python .local/repro/Scripts/python.exe -r requirements.txt -r requirements-eval.txt
uv pip check --python .local/repro/Scripts/python.exe
.local\repro\Scripts\python.exe public_data.py
.local\repro\Scripts\python.exe evaluate_public.py
```

Les textes bruts sont mis en cache dans .local/public. Ne pas partager ce dossier. Les résultats ne fournissent aucune référence externe d’urgence. La priorité reste évaluée sur le jeu synthétique et sur des tests métier.
