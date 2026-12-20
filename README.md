# Alexa Local Bridge 1.0.0-rc4

Cette version candidate s’installe comme application Home Assistant OS sur amd64 ou aarch64. Elle prépare la configuration Alexa et affiche les états de Home Assistant. Le skill, Lambda et les règles Cloudflare restent indépendants. Ne pas importer ce ZIP dans AWS.

## Ressources

- [Guide RC4](Alexa_Local_Bridge_RC4.pdf) et [historique des versions](alexa_local_bridge/CHANGELOG.md)
- [Contrôles à effectuer sur HAOS](RECETTE.md)
- [Exécutions des tests](https://github.com/HADESIRO/alexa-local-bridge/actions)

Cette application gère les sélections et les sauvegardes locales. Le pilotage vocal dépend du skill Alexa et de Lambda, configurés séparément. Ce dépôt ne contient pas la fonction AWS.

## Première installation

1. Créer une sauvegarde HAOS et exporter le projet de l’ancienne interface au format JSON, si disponible. Extraire l’archive sur ordinateur.
2. Avec Samba Share, copier le dossier alexa_local_bridge dans le partage local_apps. Avec Terminal & SSH, la destination est /local_apps/alexa_local_bridge. Vérifier la présence de config.yaml et Dockerfile directement à ce niveau.
3. Dans Paramètres → Applications → Installer une application, sélectionner ⋮ → Rechercher les mises à jour. Actualiser. Sous Applications locales, sélectionner Alexa Local Bridge et installer. La construction requiert un accès Internet pour Python et websockets.
4. Démarrer le module, vérifier ses journaux, activer le démarrage automatique et l’affichage dans la barre latérale. Ouvrir l’interface via Home Assistant. Le premier diagnostic contrôle la liaison interne et le dossier de données.
5. Ouvrir un projet JSON existant avant de lire les appareils, ou démarrer avec une sélection vide. L’assistant indique la prochaine action. Cocher uniquement les équipements voulus, choisir leurs noms vocaux et vérifier les pièces proposées. Cliquer sur « Vérifier et enregistrer » puis sur « Confirmer l’enregistrement ». Exporter aussi une copie JSON indépendante.

## Mise à jour locale depuis V0.9, RC1, RC2 ou RC3

Sauvegarder et exporter le projet, arrêter le module sans le désinstaller, remplacer les fichiers du même dossier local et rechercher les mises à jour. Installer la mise à jour ou reconstruire le module local. Conserver le même slug. Les pièces non vides de RC1 restent prioritaires. Les champs vides peuvent reprendre la pièce de Home Assistant. Vérifier les noms, puis enregistrer une fois le nouveau projet. Les actions de lecture et les exports ne changent pas la configuration du skill.

## Utilisation

- Appareils. Rechercher un nom, filtrer par type ou par pièce. Le filtre visuel ne modifie pas les cases cochées. Tout décocher agit sur la liste entière. Le serveur demande les pièces à Home Assistant au démarrage puis toutes les deux minutes. En cas d’échec, il conserve les dernières valeurs en mémoire. Une saisie manuelle est prioritaire. Utiliser « Suivre HA » pour reprendre la synchronisation. Si nécessaire, quitter le champ de saisie et relire les appareils après la synchronisation. Enregistrer pour conserver les choix. Aucun groupe Alexa ni aucune affectation dans Home Assistant ne sont modifiés. Les appareils d’un nouveau relevé sont rapprochés par entity_id. Relancer la lecture pour intégrer les nouveaux appareils.
- YAML. Le téléchargement donne un fragment sous alexa.smart_home. Sauvegarder la configuration réelle et fusionner les champs à la main. Conserver les anciens filtres et éviter les clés en double. Vérifier le YAML avant de redémarrer HA. Les secrets restent sur HAOS. Les contrôles de noms et de classes ne garantissent pas la compatibilité avec tous les équipements.
- Suivi. Le collecteur reçoit les événements WebSocket internes. L’interface lit le cache toutes les deux secondes et affiche les 100 derniers changements d’état et 30 mesures de ping. La pause suspend la lecture dans l’onglet. Les mesures décrivent la liaison interne avec HA. Elles ne couvrent pas les appels vocaux. L’historique est perdu après redémarrage.
- Journaux. Import manuel des fichiers CloudWatch V0.5. Les autres versions peuvent ne pas être reconnues. Les pistes proposées dépendent des lignes importées. Pour un 403, comparer l’heure avec les événements de sécurité Cloudflare avant de modifier une règle. Aucun accès direct à AWS.
- Diagnostic. Actualiser pour consulter la disponibilité du service local, le statut WebSocket, le nombre d’entités, la dernière latence et les droits apparents du dossier. Un état en ligne ne confirme ni la liaison OAuth ni les services Internet. Si le jeton interne est refusé, contrôler homeassistant_api et redémarrer l’application. Ne pas transmettre de jeton personnel.

## Restauration

Les administrateurs partagent le même projet. Dans Historique, sélectionne la source puis prépare une reprise partielle ou complète. Vérifie le Bilan avant de confirmer. Le format JSON exporté reste en version 1.0. Conserve une sauvegarde externe HAOS.

## Permissions

Le processus reçoit SUPERVISOR_TOKEN avec des droits administrateur via homeassistant_api. Le programme limite ses commandes Core à l’inventaire, aux événements, aux pings et à un modèle fixe pour lire les pièces. Le jeton reste côté serveur. Les accès HTTP sont limités à l’adresse interne du Supervisor. Ne pas publier le port 8099. Aucun accès hôte ou montage du répertoire de configuration demandé. Cette application lit des états de toute l’installation parmi les domaines gérés, y compris les équipements non sélectionnés pour Alexa.

## Publication et tests

Le workflow .github/workflows/controle.yml lance les tests, construit une image sur Linux amd64 et vérifie les imports dans le conteneur. Il ne publie aucune image. Il reste à exécuter sur GitHub. Le dépôt de référence est [HADESIRO/alexa-local-bridge](https://github.com/HADESIRO/alexa-local-bridge). Ne pas publier d’export d’installation personnelle. Le fichier config.yaml ne référence aucune image préconstruite. L’installation locale est le chemin prévu pour cette candidate.

Tests locaux depuis la racine du dossier extrait, sous Linux avec Python 3.12, websockets 16 et Node.js

    PYTHONPATH=alexa_local_bridge python -m unittest -v
    node test_logique.cjs

Les tests simulent le serveur HA et les objets de l’interface. Ils ne valident pas la construction Docker, le navigateur, le véritable Ingress ou les commandes vocales. Utiliser RECETTE.md sur le matériel cible.

## Références

- https://contributors.home-assistant.io/apps/first-app/
- https://contributors.home-assistant.io/apps/guides/ingress/
- https://contributors.home-assistant.io/apps/guides/communication/

## Nouveautés RC4

> Version candidate pour Home Assistant OS. La RC4 conserve les cinq derniers projets remplacés. Aucune modification du skill, de Lambda ou du tunnel n’est nécessaire pour cette mise à jour.
## 01   Retrouver un projet
Ouvre Historique. La première ligne N−1 correspond au projet qui précédait le dernier enregistrement. Les lignes suivantes remontent dans le temps. Les dates s’affichent dans le fuseau du navigateur. Les anciennes copies RC3 peuvent ne pas être datées.
Le premier enregistrement crée le projet courant. Le deuxième crée la première sauvegarde. Lorsque cinq anciennes versions sont déjà présentes, la prochaine écriture retire la plus ancienne de la liste. Une tentative refusée pour conflit ne fait pas tourner cette liste.
## 02   Comparer deux versions
Choisis une sauvegarde dans Source A et une autre dans B. Tu peux aussi garder le projet visible à l’écran comme référence B. Clique sur « Comparer A → B ». Le signe + indique une entrée présente uniquement dans B et le signe − une entrée présente uniquement dans A.
Exemple. A contient « Lampe bureau » et B contient « Lampe lecture ». La comparaison affiche le changement de nom. Pour retrouver le premier nom, conserve A comme source et coche uniquement « Noms vocaux ».
## 03   Choisir ce qui sera repris
La reprise partielle cible tous les appareils dont l’identifiant est commun au projet ouvert et à A. Elle permet de reprendre les noms, les pièces et leur mode manuel, les sélections ou les réglages généraux. La reprise des réglages réinitialise la validation des événements pour permettre un nouveau contrôle.
« Charger tout A » remplace aussi la liste d’appareils à l’écran. B sert uniquement à la comparaison. Les appareils supprimés de HA ne sont pas recréés. Vérifie les actions des scènes et scripts et la validité des anciens réglages avant utilisation.
> Exporte d’abord les changements non enregistrés. La reprise suspend le suivi et ouvre le Bilan. Vérifie la liste puis confirme l’enregistrement. Pour abandonner, recharge la page avant de confirmer.
---
## 04   Migrer depuis la RC3
1. Crée une sauvegarde HAOS et exporte le projet courant en JSON. Conserve le paquet RC3 et note le nombre d’appareils cochés. Arrête le module sans le désinstaller.
2. Extrais le ZIP et remplace uniquement le dossier /local_apps/alexa_local_bridge. Conserve le même slug et le répertoire de données. Recherche les mises à jour locales, installe la mise à jour ou reconstruis le module, puis redémarre-le.
3. Vérifie le chargement du projet et de la copie RC3 éventuelle dans Historique. Le premier enregistrement RC4 reprend cette copie dans le nouvel historique. Le fichier antérieur project.previous.json reste sur disque sans être actualisé.
## 05   Lire le diagnostic
La note sur trois vérifie la connexion interne, la synchronisation des pièces et le stockage. Le compteur de sauvegardes est distinct. Un bon résultat local ne confirme ni la liaison OAuth, ni Cloudflare, ni la commande vocale.
Le rapport JSON reprend la version, des statuts normalisés, le nombre d’entités et de sauvegardes et le dernier ping. Il ne contient pas les noms, pièces, identifiants, journaux ou jetons. Ces agrégats peuvent indiquer la taille de l’installation. Relis l’aperçu avant de partager le fichier.
## 06   Stockage et reprise de secours
La RC4 prépare le projet et les cinq versions dans un fichier temporaire, synchronise son contenu puis remplace /data/project.json. Prévois de la place pour le fichier courant et la nouvelle copie. Un seul JSON exporté ne transporte pas l’historique.
En cas de corruption ou de perte du stockage, restaure une sauvegarde HAOS externe. Pour revenir à la RC3, privilégie la sauvegarde réalisée avant migration. Relis les appareils, compare les sélections et teste une commande sans risque.
> 25 tests Python réussis et scénarios JavaScript simulés réussis. Les essais Docker, navigateur, Ingress réel et commande vocale sur le matériel restent ouverts.
