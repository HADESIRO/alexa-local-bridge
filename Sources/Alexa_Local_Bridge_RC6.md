# V1.0 RC6 — Maintenance et barre latérale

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