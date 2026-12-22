# Gestion locale

Dans la barre latérale, ouvrir Administration et modèles, puis Accès avec le rôle admin. Choisir un nom de 3 à 32 caractères minuscules, chiffres ou tirets bas. Le mot de passe comporte de 10 à 128 caractères. La création d’un nom existant renvoie 409. Sélectionner ensuite le compte pour suspendre son accès, le réactiver, changer son rôle ou renouveler son mot de passe. Toute modification révoque ses sessions. Une suspension ne supprime aucun dossier.

| Route /api/v1 | Accès | Effet |
|---|---|---|
| GET users | admin | Nom, rôle et état uniquement |
| POST users | admin | Création avec username, password et role |
| PATCH users/{name} | admin | role et active obligatoires, password facultatif |
| PUT parametres | admin | retention booléen et batch_max entier de 1 à 50 |
| GET modeles | connecté | Réglages actifs et état de chargement |
| GET historique et statistiques | agent | Ses propres analyses |
| GET historique et statistiques | responsable ou admin | Ensemble des analyses |
| DELETE historique/{id} | propriétaire ou admin | Suppression de la ligne ciblée |

Le blocage de la conservation prend effet à l’écriture. La réouverture de la conservation laisse la case d’enregistrement à la discrétion de l’utilisateur. La migration ajoute active et revision sans remplacer les utilisateurs historiques. Pour une sauvegarde cohérente, arrêter le projet avant une copie privée du répertoire de données. Ne pas placer cette copie dans le dépôt.
