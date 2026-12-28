# Asgarx Support pour Android

Client indépendant dérivé de RustDesk pour les proches utilisant **support.srv1.asgarx.com**. Serveur ID, relais, API HTTPS et clé publique préconfigurés. WebSocket sécurisé sur le port 443. L’acceptation par clic est sélectionnée par défaut. Le partage d’écran et le contrôle nécessitent l’accord de la personne assistée.

[![Compilation Android](https://github.com/lybertybox443/asgarx-support-android/actions/workflows/android.yml/badge.svg)](https://github.com/lybertybox443/asgarx-support-android/actions/workflows/android.yml)

## Installer et recevoir les mises à jour

1. Installer [Obtainium](https://github.com/ImranR98/Obtainium/releases/latest) depuis GitHub, fichier `app-release.apk`.
2. **[Ajouter Asgarx Support à Obtainium](https://apps.obtainium.imranr.dev/redirect?r=obtainium://app/%7B%22id%22%3A%22com.asgarx.support%22%2C%22url%22%3A%22https%3A%2F%2Fgithub.com%2Flybertybox443%2Fasgarx-support-android%22%2C%22author%22%3A%22lybertybox443%22%2C%22name%22%3A%22Asgarx%20Support%22%2C%22preferredApkIndex%22%3A0%2C%22additionalSettings%22%3A%22%7B%5C%22includePrereleases%5C%22%3Afalse%2C%5C%22apkFilterRegEx%5C%22%3A%5C%22asgarx-support-%5B0-9.%5D%2B-universal%5B.%5Dapk%24%5C%22%2C%5C%22versionDetection%5C%22%3Atrue%7D%22%7D)** et confirmer. Si le lien ne s’ouvre pas, télécharger [obtainium.json](https://raw.githubusercontent.com/lybertybox443/asgarx-support-android/main/obtainium.json) et importer ce fichier sous **Importer/Exporter**.
3. Actualiser la fiche dans Obtainium, vérifier la source `lybertybox443/asgarx-support-android` et appuyer sur **Installer**. Autoriser les installations provenant d’Obtainium. L’APK devient disponible après la [première publication réussie](https://github.com/lybertybox443/asgarx-support-android/releases/latest).
4. Activer les vérifications périodiques et les installations silencieuses en arrière-plan dans Obtainium. Autoriser les notifications. [Android 12 et versions ultérieures](https://wiki.obtainium.imranr.dev/app_tracking/) permettent ces installations sous conditions. Si Android demande une confirmation, valider la notification.

L’identifiant `com.asgarx.support` est distinct du client officiel. Les deux peuvent cohabiter. Ce profil remplace le suivi du client officiel pour Asgarx. Il ne migre pas ses données.

## Démarrage automatique à partir de la révision 1.5.5.1

Dans **Partage d’écran**, choisir **Démarrer le service**, cocher **Lancer au démarrage** et confirmer. Le même réglage reste disponible dans les paramètres. Autoriser les notifications pour voir les demandes entrantes. Pour le contrôle tactile, choisir **Contrôle de la saisie** puis activer **Asgarx Support Input** dans l’accessibilité Android.

Après redémarrage et déverrouillage, ou à la prochaine ouverture de l’application, le service activé se met en attente. Le partage d’écran reste inactif jusqu’à autorisation. Vérifier le serveur et l’identité de la personne avant d’accepter une connexion. Android peut exiger une nouvelle validation après une fin de capture, notamment après verrouillage. Refuser une capture demandée en mode attente laisse le service disponible. **Arrêter le service** coupe les connexions et désactive la relance automatique.

La fenêtre flottante, le dossier des journaux et le choix d’un dossier partagé sont facultatifs. Les dossiers se règlent depuis les autorisations du partage d’écran. Si les notifications ont été refusées, les réactiver dans les paramètres Android. Les restrictions d’arrière-plan du constructeur ou un arrêt forcé peuvent empêcher le démarrage. Voir [le bilan et les vérifications](DEMARRAGE.md).

## Compilation et vérification

Le [workflow](.github/workflows/android.yml) vérifie chaque jour à 05 h 27 UTC la dernière version stable publiée par [RustDesk](https://github.com/rustdesk/rustdesk/releases). Exécution manuelle possible dans Actions sur main. Les versions intermédiaires publiées entre deux contrôles peuvent être regroupées. GitHub peut [désactiver les tâches planifiées](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/disable-and-enable-workflows) après 60 jours d’inactivité du dépôt public.

Les sources et sous-modules sont extraits au commit indiqué dans chaque publication. Le fichier [prepare.py](prepare.py) adapte les valeurs par défaut de RustDesk, le nom et l’identifiant Android. Les paramètres restent modifiables. La chaîne de compilation reprend [RustDesk 1.5.5](https://github.com/rustdesk/rustdesk/blob/1.5.5/.github/workflows/flutter-build.yml) et son [pont Flutter](https://github.com/rustdesk/rustdesk/blob/1.5.5/.github/workflows/bridge.yml). Une modification incompatible des sources ou outils peut nécessiter une adaptation.

Pour reconstruire la version non signée, utiliser le commit Asgarx et le commit amont indiqués dans la publication, cloner RustDesk avec ses sous-modules dans `upstream`, exécuter `python3 test_host.py upstream VERSION` puis `python3 prepare.py upstream VERSION` et reproduire les étapes bridge (sources originales), native et assemble du workflow. Utiliser la version RustDesk pour les scripts, donc `1.5.5` pour la révision Asgarx `1.5.5.1`. Le numéro de compilation Android correspond au numéro d’exécution du workflow. Conserver sa progression.

L’APK universel contient les bibliothèques ARM64, ARMv7 et x86-64. La signature se fait sur une machine GitHub Actions distincte avec une clé dédiée. Vérifier le fichier avec `apksigner verify --print-certs fichier.apk` et comparer l’empreinte SHA-256 du certificat à [signing.sha256](signing.sha256). Les modifications de la chaîne de compilation doivent être réservées à des personnes de confiance.

[Licence GNU AGPL v3](LICENCE). Application modifiée par Asgarx à partir du travail des auteurs de RustDesk. Le client et sa signature sont indépendants du projet officiel.
