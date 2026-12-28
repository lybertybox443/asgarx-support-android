# Démarrage Android — bilan du lot

Objectif : remettre en ligne le service d’assistance après activation locale, sans redemander les accès facultatifs. Conserver l’arrêt manuel, les avertissements, les autorisations Android et l’approbation des connexions. Arrêt après application sur sources propres, contrôles des chemins de démarrage et revue du diff. Budget de trois passes de correction.

## Références et décision avant modification

- Asgarx `b17a1ff`, dernière publication 1.5.5. Aucune issue ni PR trouvée sur le dépôt. Le script injecte les paramètres dans l’initialisation Flutter uniquement. Adapter aussi l’entrée JNI sans interface.
- [RustDesk 1.5.5](https://github.com/rustdesk/rustdesk/tree/1.5.5) cible l’API 36 et démarre à l’API 22. Conserver [le récepteur existant](https://github.com/rustdesk/rustdesk/pull/3425), [la synchronisation de l’accessibilité](https://github.com/rustdesk/rustdesk/pull/17064) et [le service au premier plan](https://github.com/rustdesk/rustdesk/pull/15603), intégrés. Les PR [15205](https://github.com/rustdesk/rustdesk/pull/15205) et [17724](https://github.com/rustdesk/rustdesk/pull/17724) sont ouvertes. Ne pas importer de variante d’APK ni de modification d’encodage vidéo.
- [Android TV](https://github.com/rustdesk/rustdesk/issues/16235) et [ColorOS](https://github.com/rustdesk/rustdesk/issues/17151) illustrent les limites constructeur. Dissocier la disponibilité du service des réglages facultatifs de batterie et de superposition. Conserver le sélecteur de dossiers [SAF](https://github.com/rustdesk/rustdesk/pull/16644).
- [Android 15](https://developer.android.com/about/versions/15/behavior-changes-15#fgs-boot-completed) limite les services au redémarrage. Utiliser uniquement le mode d’attente déjà déclaré. [MediaProjection](https://developer.android.com/media/grow/media-projection#user_consent) demande l’accord pour chaque nouvelle session. Ne jamais réutiliser un jeton ni simuler un clic.

## Comportement modifié

- `prepare.py` applique `android-host.patch` sur les sources propres. Le serveur Rust lit les mêmes six valeurs par défaut par Flutter et par JNI. Une seule boucle de rendez-vous est lancée par processus, même si Android recrée le service.
- `AndroidManifest.xml` et `BootReceiver.kt` limitent le démarrage au signal système et à l’ouverture locale avec une configuration connue. Le signal de débogage est retiré. Le choix reste désactivé tant que la personne n’a pas activé la fonction.
- `MainActivity.kt` rattache l’interface au service existant et libère la liaison à l’arrêt. `MainService.kt` distingue le service actif de la capture. L’attente ne demande ni capture ni microphone. La notification identifie Asgarx Support.
- `settings_page.dart`, `server_page.dart` et `server_model.dart` partagent le réglage de relance. La demande de notifications est proposée une fois. Le choix des dossiers et la fenêtre flottante sont à la demande. L’autorisation de capture est rattachée à la connexion acceptée. Une connexion disparue ne reçoit aucune réponse positive. La confirmation d’arrêt désactive la relance.
- Le workflow distingue la source 1.5.5 de la révision Android 1.5.5.1. La publication 1.5.5 existante reste intacte. Les versions RustDesk suivantes reprennent leur numéro d’origine, sous réserve que le correctif s’applique.

## Vérifications

Sur une copie propre, exécuter `python3 test_host.py upstream 1.5.5 -v`. Ces trois contrôles de structure vérifient le manifeste, la branche d’attente et les deux entrées Rust. Le workflow les exécute avant l’assemblage. Le script de préparation refuse la réapplication sur un arbre déjà modifié.

Les essais locaux avec dépendances simulées ont couvert le récepteur Kotlin pour les API 22 à 36, le refus du système, le démarrage en double et l’absence de configuration. Les essais Dart sur les méthodes extraites ont couvert l’attente, l’acceptation, le refus, la disparition du client, le transfert de fichiers et l’arrêt. Les six valeurs Rust ont été vérifiées isolément. L’analyse syntaxique et actionlint ont réussi. Ces essais ne compilent pas l’APK complet.

## Validation sur téléphone encore nécessaire

1. Vérifier la mise à jour par-dessus 1.5.5, la conservation de l’identifiant et des paramètres du serveur, puis le cas d’une installation neuve.
2. Activer la relance et les notifications, laisser la superposition désactivée. Redémarrer et déverrouiller. Vérifier la notification Asgarx et la présence en ligne depuis un second appareil, sans lancement de la capture.
3. Rouvrir l’interface deux fois. Vérifier que le service reste en ligne, sans dialogue de dossier ni nouvelle demande de capture. Accepter une connexion connue, refuser la capture puis tester une nouvelle connexion avec accord. Contrôler le tactile uniquement après activation de l’accessibilité.
4. Interrompre puis rétablir le réseau. Confirmer le retour en ligne. Arrêter explicitement le service puis rouvrir et redémarrer. Il doit rester arrêté.
