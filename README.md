# Alexa Local Bridge 1.0.0-rc5

Cette version candidate s’installe comme application Home Assistant OS sur amd64 ou aarch64. Elle prépare la configuration Alexa et affiche les états de Home Assistant. Le skill, Lambda et les règles Cloudflare restent indépendants. Ne pas importer ce ZIP dans AWS.

## Ressources

- [Guide RC5](Alexa_Local_Bridge_RC5.pdf) et [historique des versions](alexa_local_bridge/CHANGELOG.md)
- [Contrôles à effectuer sur HAOS](RECETTE.md)
- [Exécutions des tests](https://github.com/HADESIRO/alexa-local-bridge/actions)

Cette application gère les sélections et les sauvegardes locales. Le pilotage vocal dépend du skill Alexa et de Lambda, configurés séparément. Ce dépôt ne contient pas la fonction AWS.

## Première installation

1. Créer une sauvegarde HAOS et exporter le projet de l’ancienne interface au format JSON, si disponible. Extraire l’archive sur ordinateur.
2. Avec Samba Share, copier le dossier alexa_local_bridge dans le partage local_apps. Avec Terminal & SSH, la destination est /local_apps/alexa_local_bridge. Vérifier la présence de config.yaml et Dockerfile directement à ce niveau.
3. Dans Paramètres → Applications → Installer une application, sélectionner ⋮ → Rechercher les mises à jour. Actualiser. Sous Applications locales, sélectionner Alexa Local Bridge et installer. La construction requiert un accès Internet pour Python et websockets.
4. Démarrer le module, vérifier ses journaux, activer le démarrage automatique et l’affichage dans la barre latérale. Ouvrir l’interface via Home Assistant. Le premier diagnostic contrôle la liaison interne et le dossier de données.
5. Ouvrir un projet JSON existant avant de lire les appareils, ou démarrer avec une sélection vide. L’assistant indique la prochaine action. Cocher uniquement les équipements voulus, choisir leurs noms vocaux et vérifier les pièces proposées. Cliquer sur « Vérifier et enregistrer » puis sur « Confirmer l’enregistrement ». Exporter aussi une copie JSON indépendante.

## Mise à jour locale depuis V0.9, RC1, RC2, RC3 ou RC4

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
    node test_assistant.cjs
    python -m pip install PyYAML
    python controle_yaml.py

Les tests simulent le serveur HA et les objets de l’interface. Ils ne valident pas la construction Docker, le navigateur, le véritable Ingress ou les commandes vocales. Utiliser RECETTE.md sur le matériel cible.

## Références

- https://contributors.home-assistant.io/apps/first-app/
- https://contributors.home-assistant.io/apps/guides/ingress/
- https://contributors.home-assistant.io/apps/guides/communication/

## Nouveautés RC5

> Version candidate pour HAOS. L’installation précédente a été confirmée par l’utilisateur. Le fonctionnement de cette nouvelle version sur le matériel reste à vérifier.
## 01   Lire les capacités déclarées
Dans Appareils, lance « Lire les appareils », puis ouvre Assistant. Choisis une pièce et une entité. L’assistant exploite le dernier relevé disponible. Après une modification dans HA, relis les appareils et recalcule le bilan.
Pour les lampes, la luminosité, la couleur et le réglage du blanc dépendent des modes déclarés. Pour les volets, le module lit les indicateurs d’ouverture, de fermeture, de position et d’arrêt. Pour le chauffage, il relève les attributs de mesure et de consigne. Ces indices doivent être confirmés sur l’équipement.
## 02   Renseigner les origines
Choisis Zigbee2MQTT, Tuya Local ou Autre pour les équipements dont tu connais l’intégration. Les projets antérieurs démarrent avec « Non précisée ». Les origines sont conservées dans le projet par identifiant d’entité. Elles restent absentes du YAML Alexa et du diagnostic partagé.
Les capacités sont recalculées à la lecture. Elles ne sont pas incluses dans les sauvegardes. Une restauration des origines est possible via Historique sans remplacer les noms, les pièces ni les sélections.
## 03   Comprendre le tableau
Candidats — le dernier relevé fournit des capacités et les règles locales de classe, d’événements et de contrôle des actions sont satisfaites.
À vérifier — relevé manquant, capacité incertaine, classe modifiée ou état inconnu, absent ou indisponible. Contrôle l’équipement dans Home Assistant.
Bloqués — la classe ou une vérification requise empêche l’export si cette entité est cochée. Ouvre sa fiche et examine la cause. Les compteurs de statut couvrent le filtre complet, y compris les appareils décochés.
> Une entité candidate peut encore avoir un nom en double. Ouvre Bilan pour vérifier les noms et la sélection. Seule une découverte suivie d’un essai vocal confirme le comportement dans Alexa.
---
## 04   Configurer une pièce
Filtre sur une pièce et éventuellement une origine. Choisis un équipement. Le nom proposé associe le type à la pièce ou à une partie de l’identifiant. Si un nom similaire existe dans le projet, un numéro est ajouté. Confirme pour modifier le brouillon ou ouvre la fiche pour saisir un autre nom.
Le bouton de désélection agit seulement sur les appareils correspondant aux deux filtres et exige une pièce nommée. Relis le nombre affiché avant confirmation. Dans Bilan, vérifie les écarts puis confirme l’enregistrement du projet.
## 05   Préparer le YAML
Le fragment par défaut se fusionne sous alexa.smart_home. Utilise la section complète uniquement si la clé alexa est absente. Les deux formats trient les entités par pièce et par nom sans créer de groupes Alexa. Conserve les filtres et paramètres précédents. Vérifie la configuration dans Home Assistant avant de redémarrer.
Le module ne lit pas le YAML actif et ne l’écrit pas. Les références !secret doivent correspondre à des entrées locales si l’option des événements est activée.
## 06   Mettre à jour et revenir en arrière
Exporte le projet JSON, conserve la RC4 et sauvegarde HAOS. Pour une installation depuis GitHub, intègre les fichiers décompressés à la racine du dépôt HADESIRO/alexa-local-bridge. Contrôle les changements et le workflow. Une fois la version disponible sur la branche utilisée, recherche les mises à jour dans HAOS.
En installation locale, arrête le module et remplace seulement /local_apps/alexa_local_bridge avant de reconstruire. Conserve le slug et les données. Ne désinstalle pas le module. Dans les deux cas, vérifie la version affichée, les sélections et l’historique.
En cas de régression, restaure la sauvegarde HAOS antérieure. La RC4 ignore le champ d’origine. Conserve l’export RC5 séparément pour éviter de perdre ce renseignement.
> Tests locaux réussis — 30 tests Python, scénarios JavaScript et lecture des deux formats YAML avec PyYAML. Docker, navigateur, Ingress réel et commandes vocales restent à valider sur cette version.
