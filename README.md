# Alexa Local Bridge 1.0.0-rc6

Cette version candidate s’installe comme application Home Assistant OS sur amd64 ou aarch64. Elle prépare la configuration Alexa et affiche les états de Home Assistant. Le skill, Lambda et les règles Cloudflare restent indépendants. Ne pas importer ce ZIP dans AWS.

## Ressources

- [Guide RC6](Alexa_Local_Bridge_RC6.pdf) et [historique des versions](alexa_local_bridge/CHANGELOG.md)
- [Contrôles à effectuer sur HAOS](RECETTE.md)
- [Exécutions des tests](https://github.com/HADESIRO/alexa-local-bridge/actions)

Cette application gère les sélections et les sauvegardes locales. Le pilotage vocal dépend du skill Alexa et de Lambda, configurés séparément. Ce dépôt ne contient pas la fonction AWS.

## Accès rapide

Dans la fiche HAOS de l’application, active **Afficher dans la barre latérale** depuis un compte administrateur. Ouvre ensuite **Alexa Local Bridge → Maintenance**.

[Documentation officielle Ingress](https://contributors.home-assistant.io/apps/guides/ingress/)

## Première installation

1. Créer une sauvegarde HAOS et exporter le projet de l’ancienne interface au format JSON, si disponible. Extraire l’archive sur ordinateur.
2. Avec Samba Share, copier le dossier alexa_local_bridge dans le partage local_apps. Avec Terminal & SSH, la destination est /local_apps/alexa_local_bridge. Vérifier la présence de config.yaml et Dockerfile directement à ce niveau.
3. Dans Paramètres → Applications → Installer une application, sélectionner ⋮ → Rechercher les mises à jour. Actualiser. Sous Applications locales, sélectionner Alexa Local Bridge et installer. La construction requiert un accès Internet pour Python, websockets et ReportLab.
4. Démarrer le module, vérifier ses journaux, activer le démarrage automatique et l’affichage dans la barre latérale. Ouvrir l’interface via Home Assistant. Le premier diagnostic contrôle la liaison interne et le dossier de données.
5. Ouvrir un projet JSON existant avant de lire les appareils, ou démarrer avec une sélection vide. L’assistant indique la prochaine action. Cocher uniquement les équipements voulus, choisir leurs noms vocaux et vérifier les pièces proposées. Cliquer sur « Vérifier et enregistrer » puis sur « Confirmer l’enregistrement ». Exporter aussi une copie JSON indépendante.

## Mise à jour locale depuis V0.9, RC1, RC2, RC3, RC4 ou RC5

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

    python -m pip install -r alexa_local_bridge/requirements.txt
    PYTHONPATH=alexa_local_bridge python -m unittest -v
    node test_logique.cjs
    node test_assistant.cjs
    python -m pip install PyYAML
    python controle_yaml.py

Les tests simulent le serveur HA et les objets de l’interface. Ils ne valident pas la construction Docker, le navigateur, le véritable Ingress ou les commandes vocales. Utiliser RECETTE.md sur le matériel cible.

## Références

- https://contributors.home-assistant.io/apps/first-app/
- https://contributors.home-assistant.io/apps/guides/ingress/
- https://contributors.home-assistant.io/apps/guides/communication/

## Nouveautés RC6

> Version candidate HAOS. Le module affiche un tableau de maintenance local. Les nouvelles lectures ne modifient ni les appareils ni le filtre Alexa. Le titre de la barre latérale est « Alexa Local Bridge ».
## 01   Activer la barre latérale
Depuis un compte administrateur, ouvre Paramètres → Applications → Alexa Local Bridge. Démarre l’application, active « Afficher dans la barre latérale » sur sa fiche, puis sélectionne Alexa Local Bridge dans le menu de gauche. Ce choix se fait dans HAOS et peut déjà être disponible sur la RC5.
Si l’entrée manque, ouvre d’abord l’interface Web depuis la fiche. Vérifie la version et les journaux, actualise la page puis contrôle que le panneau est visible dans tes préférences. L’accès Ingress reste réservé aux administrateurs et ne demande aucune ouverture de port.
## 02   Suivre les batteries
Ouvre Maintenance. Le relevé s’actualise toutes les 15 secondes sur cet onglet. Le seuil initial est de 20 % inclus. Choisis une autre valeur entre 10 et 40 % pour la session. Les alertes sont affichées dans le tableau. Aucun message, notification mobile ou ordre Alexa n’est envoyé.
Le module lit les capteurs de batterie exprimés en pourcentage, les signaux binaires de pile faible et l’attribut battery_level des entités suivies. Un signal binaire actif déclenche toujours une alerte. Une mesure invalide ou exprimée en volts reste sans pourcentage.
## 03   Interpréter le tableau
Le filtre Anomalies regroupe les batteries faibles, les mesures manquantes et les états à vérifier. Le filtre Batteries affiche aussi les valeurs normales. Les compteurs et les exports conservent leur périmètre complet.
Les tableaux utilisent les pièces HA et les choix manuels du projet enregistré. Dans Assistant, attribue Wi-Fi, Zigbee2MQTT ou Tuya Local puis confirme dans Bilan. Les capteurs sans affectation restent sans origine. Chaque origine est comptée séparément.
> Les chiffres portent sur les entités. Une lampe et son capteur de pile peuvent compter deux fois. La part disponible décrit le relevé courant. Elle ne représente pas un taux de fonctionnement sur une journée.
---
## 04   Consulter les changements
Le tableau suit les éclairages, les interrupteurs, les volets, le chauffage, les interrupteurs virtuels, les capteurs binaires, les températures et les batteries. Les scènes et scripts sont exclus de ce calcul.
L’historique retient en mémoire les 200 dernières transitions de disponibilité observées, horodatées en UTC. Les passages marche / arrêt ordinaires sont ignorés. Une entité indisponible ne prouve pas une panne du réseau. Vérifie son état dans HA et la liaison du matériel concerné.
Le redémarrage du module efface cet historique. Une reconnexion recharge les états connus sans inventer d’incident pendant la coupure. En cas de perte de connexion, les dernières valeurs peuvent être anciennes.
## 05   Exporter les rapports
Les boutons Rapport CSV et Rapport PDF demandent un nouveau relevé du cache local avec le seuil choisi. Chaque fichier contient le détail, les synthèses par pièce et par origine et les transitions conservées. Le CSV utilise UTF-8 et le séparateur point-virgule. Utilise-le pour conserver les caractères que la police PDF ne restitue pas.
Les exports incluent les noms et identifiants du logement. Garde-les privés. Pour un échange de support, préfère le rapport JSON agrégé de Diagnostic après relecture.
## 06   Installer et revenir en arrière
Sauvegarde HAOS, le projet JSON et la version précédente. Pour une installation GitHub, mets les fichiers extraits à la racine du dépôt en conservant les dossiers. Vérifie notamment maintenance.py, requirements.txt, Dockerfile et config.yaml dans alexa_local_bridge. Contrôle les tests GitHub Actions puis recherche les mises à jour dans HAOS.
En installation locale, arrête le module et remplace uniquement son dossier dans /local_apps/ avant reconstruction. Conserve les données. Le premier démarrage nécessite la construction avec ReportLab. Pour revenir en arrière, restaure la sauvegarde HAOS précédente. Les anciennes versions ne reconnaissent pas l’origine Wi-Fi.
> 39 tests Python et scénarios JavaScript et YAML réussis localement. Docker, Ingress, la barre latérale et le rendu sur téléphone restent à contrôler sur l’installation cible.
