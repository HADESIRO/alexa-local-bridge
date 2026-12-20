# V1.0 RC4 — Historique et restauration sélective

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