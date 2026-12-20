# V1.0 RC5 — Assistant des équipements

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