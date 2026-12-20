# Validation avant diffusion stable

Date, version HAOS, version Core, architecture, navigateur et résultat à relever sur place. Ne pas joindre de jetons, secrets ou URL Ingress.

- [ ] Export JSON et sauvegarde HAOS disponibles avant l’installation.
- [ ] Construction Docker réussie et démarrage sans erreur.
- [ ] Accès par Ingress et affichage mobile et ordinateur vérifiés.
- [ ] Diagnostic accessible et statut En direct avec mesures de ping.
- [ ] Inventaire cohérent avec les domaines pris en charge.
- [ ] Projet V0.9 importé ou relu avec noms et sélections préservés.
- [ ] Pièces personnalisées conservées après nouvelle lecture puis redémarrage.
- [ ] Deux sauvegardes successives puis restauration de la première testées sur un projet d’essai.
- [ ] Un conflit entre deux onglets préserve la sauvegarde la plus récente.
- [ ] Export JSON et réimportation vérifiés.
- [ ] Fragment YAML vérifié sans modification involontaire des entités existantes.
- [ ] Une lampe modifiée dans HA apparaît dans Suivi et l’historique.
- [ ] Démarrage automatique et reconnexion WebSocket vérifiés.
- [ ] Commande Alexa existante toujours fonctionnelle.
- [ ] Restauration de secours documentée et contrôlée.

Une validation matérielle porte uniquement sur l’architecture effectivement testée.

## Contrôles propres à la RC2

- [ ] Importer une copie RC1 et comparer les sélections, noms et pièces personnalisées.
- [ ] Utiliser une entité de test sans automatisation liée à sa pièce. Noter sa pièce initiale. Activer « Suivre HA », modifier sa pièce dans HA et vérifier le résultat après un cycle de deux minutes, suivi actif et champ de saisie quitté.
- [ ] Saisir une pièce personnalisée dans le module. Rétablir la pièce initiale dans HA. Vérifier après un cycle que la personnalisation reste en place, puis réactiver « Suivre HA » et comparer avec HA.
- [ ] Enregistrer et redémarrer le module. Contrôler le projet et la synchronisation.
- [ ] Importer un journal V0.5 anonymisé avec un statut 403. Vérifier la piste Cloudflare sans changer la protection du domaine.

## Contrôles RC3 à exécuter sur une copie de test

- [ ] Après migration, comparer la sélection RC2 avant de lire les appareils.
- [ ] Tester Éclairage salon et Eclairage-salon, puis vérifier que décocher une ligne supprime le signalement. Tester également deux noms identiques et le blocage YAML.
- [ ] Vérifier les états inconnus et indisponibles sur des entités de test. Vérifier la distinction entre suivi en pause et inventaire à jour.
- [ ] Modifier un nom, une pièce et la région. Vérifier le détail avant confirmation. Annuler en revenant aux appareils et vérifier que le projet sur disque reste inchangé.
- [ ] Confirmer et vérifier l’absence de différences après rechargement. Comparer les noms après redémarrage.
- [ ] Tester deux onglets puis restaurer la sauvegarde précédente via Diagnostic.
- [ ] Vérifier la navigation et la saisie sur téléphone et ordinateur.
- [ ] Exécuter controle_mobile.py avec Playwright et Chromium installés. Vérifier aussi la construction Docker et Ingress.
- [ ] Retester découverte et commande vocale de référence. Noter date, version et preuves anonymisées.

## RC4 — sur une copie de test

- [ ] Importer le projet et la version précédente RC3, puis redémarrer et vérifier les valeurs.
- [ ] Sauvegarder sept variantes. Vérifier la rétention des cinq précédentes et l’ordre des dates.
- [ ] Comparer A et B. Reprendre uniquement les noms de A. Contrôler que les pièces, les sélections et les autres appareils restent intacts.
- [ ] Vérifier qu’une reprise non confirmée est annulée par rechargement. Confirmer ensuite une reprise complète et tester le retour à N−1.
- [ ] Ouvrir Diagnostic. Relire le rapport JSON, vérifier l’absence de données nominatives.
- [ ] Vérifier le menu Historique sur smartphone, le déploiement Docker et Ingress puis la commande vocale de référence.

## RC5 — assistant et compatibilité

- [ ] Noter le mode d’installation, l’architecture et les versions de HAOS et Core. Exporter le projet et sauvegarder HAOS.
- [ ] Vérifier noms, pièces, sélection et historique après migration depuis RC4.
- [ ] Lire HA, ouvrir Assistant et comparer une lampe avec ses modes de couleur déclarés dans HA.
- [ ] Renseigner une origine Zigbee2MQTT et une origine Tuya Local. Vérifier les compteurs par pièce, recharger puis restaurer uniquement les origines.
- [ ] Tester deux noms similaires, la proposition de remplacement, l’annulation et les noms existants.
- [ ] Vérifier sur une copie la désélection limitée à la pièce et à l’origine choisies.
- [ ] Vérifier les deux formats YAML sans remplacer les autres filtres. Exécuter le contrôle de configuration dans HA.
- [ ] Vérifier l’interface mobile, la découverte, une commande Zigbee et une commande Tuya puis le retour arrière.

## RC6 — maintenance et panneau HAOS

- [ ] Sauvegarder HAOS et exporter le projet courant avant la mise à jour. Vérifier la construction et le démarrage de la RC6.
- [ ] Activer le panneau administrateur sur la fiche du module. Tester le masquage, la réactivation et la navigation mobile via Ingress.
- [ ] Vérifier les sélections et l’historique des projets. Comparer les origines après sauvegarde puis réouverture.
- [ ] Comparer une batterie HA en % et un signal binaire avec Maintenance. Changer le seuil et vérifier que le YAML est inchangé.
- [ ] Sur une entité de test, vérifier une indisponibilité puis un retour. Comparer les horaires UTC. Vérifier que les états marche / arrêt ne créent pas de déconnexions.
- [ ] Télécharger les rapports CSV et PDF et comparer les totaux. Conserver les fichiers hors du dépôt.
- [ ] Vérifier la reprise après redémarrage, la remise à zéro de l’historique de disponibilité et les commandes vocales de référence.
