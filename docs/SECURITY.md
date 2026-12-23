# Audit de sécurité du prototype 1.0.0

## Périmètre

Revue du code de l’API, du client, des scripts et des fichiers suivis. Les essais se limitent à des bases jetables locales. Ce contrôle ne certifie ni une production multi-utilisateurs ni la sécurité des dépendances. Référence de conception [OWASP REST Security](https://cheatsheetseries.owasp.org/cheatsheets/REST_Security_Cheat_Sheet.html).

## Mesures et vérifications

| Risque | Mesure et contrôle |
|---|---|
| Compte désactivé gardant un accès | À chaque requête, lecture du rôle, de l’état actif et du numéro de révision en base. PATCH incrémente ce numéro. test_admin_cycle vérifie la révocation, y compris après réactivation. |
| Élévation de privilèges | Vérification côté API du rôle administrateur sur GET, POST et PATCH users et PUT parametres. Refus du retrait de ses propres droits admin. test_admin_only et test_permissions. |
| Dossier d’un autre agent | SQL paramétré par propriétaire. Lecture et suppression interdites renvoient 404. Responsable en lecture transversale, administration en suppression transversale. test_isolation. |
| Saturation | 150 000 octets par requête, y compris en flux sans Content-Length. 1 200 caractères par message, 50 lignes maximum par lot, fichier de 1 Mo et 30 colonnes. Le proxy de confiance Uvicorn est désactivé. 12 connexions et 240 autres requêtes par minute et adresse. test_limit, test_size, test_csv_error. |
| Conservation involontaire | Double décision, choix par message et autorisation globale vérifiée au moment de l’écriture dans une transaction. test_retention. Désactiver ne purge pas les anciennes données. |
| Fuite par journal ou CSV | Réponses de validation génériques, cache HTTP désactivé, identifiants de requête et durées sans corps ni jetons. CSV protégé contre les débuts de formule. test_no_leak, test_export. |
| Fichiers sensibles | Bases, clé aléatoire, identifiants initiaux, poids et corpus publics exclus du suivi. Environnement local sous le profil Windows. Sur Linux droits 0600 pour les fichiers sensibles après initialisation. |
| Compatibilité | Migration additive des tables des comptes existants, contrôle test_legacy_database. Les jetons de 0.9.0 doivent être renouvelés par connexion. |

## Utilisation

Accéder à Administration et modèles puis Accès. Créer un compte non nominatif, sélectionner le compte dans la liste, choisir le rôle et l’état puis appliquer. Un nouveau mot de passe est facultatif. Un changement du compte connecté force la reconnexion. La désactivation conserve l’historique et évite de réattribuer les anciens dossiers à un nouvel utilisateur de même nom. Le mot de passe initial du fichier demo.txt ne suit pas les réinitialisations. Conserver les mots de passe modifiés dans un gestionnaire.

Les réglages de lot limitent le nombre de lignes par fichier dans Streamlit et le nombre d’éléments par requête JSON. Le plafonnement ne limite pas le total des messages d’un utilisateur sur plusieurs requêtes. Une option globale peut interdire toute nouvelle conservation. Les analyses restent alors temporairement visibles dans la session et peuvent être exportées manuellement.

## Risques résiduels

Démonstration sur boucle locale avec données fictives uniquement. Les comptes initiaux de démonstration sont lisibles dans demo.txt par le propriétaire du profil. Le fichier peut être retiré après transfert des mots de passe dans un coffre. La clé JWT hors Git ne chiffre pas SQLite. Les fichiers téléchargés, sauvegardes et exports dépendent de la protection du poste. Pas de garantie de suppression physique des pages SQLite. Ne pas placer LB_DATA dans un dossier synchronisé. La déconnexion efface la session du navigateur, un jeton déjà copié reste valable au plus une heure sauf modification du compte.

Pour un service partagé, prévoir TLS, coffre et rotation, suppression des comptes de démonstration, chiffrement au repos, audit d’administration, quotas par utilisateur et stockage centralisé des limites. Les requêtes Streamlit partagent actuellement l’adresse du serveur. La vérification de présence sur /ready ne remplace ni le contrôle des empreintes ni une inférence. Aucune ouverture CORS permissive. Les ressources de Swagger peuvent nécessiter Internet. Le transfert HTTP du navigateur vers le client et le stockage local ne sont adaptés qu’à un poste de démonstration.
