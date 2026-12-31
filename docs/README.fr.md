<p align="center"><img src="../assets/header.png" alt="WotS3 Fixed" width="640"></p>

<p align="center"><a href="../README.md">English</a> · <b>Français</b> · <a href="README.de.md">Deutsch</a> · <a href="README.ja.md">日本語</a></p>

# WotS3 Fixed & WotS3+ Fixed

*Deux correctifs de Melankolio.*

**Correctifs non officiels pour Way of the Samurai 3 (PC, Steam)**

Deux versions, au choix. Les deux réparent les défauts de la version PC, rétablissent ce qui fonctionnait sur PS3 et ajoutent quelques réglages. **WotS3+ Fixed** apporte aussi le contenu de Samurai Dou 3 Plus, sorti sur PS3 au Japon seulement.

## Choisis ta version

| | WotS3 Fixed | WotS3+ Fixed |
|---|---|---|
| **Ce que c'est** | Le jeu d'origine, réparé. L'histoire, le contenu et l'ambiance ne changent pas. | Tout WotS3 Fixed, et en plus [le contenu de Plus](#le-contenu-de-plus-wots3-fixed-seulement), traduit en français, en anglais et en allemand. |
| **Ce qu'il te faut** | Le jeu Steam | Le jeu Steam et [ta propre image disque de Plus](#limage-disque-pour-wots3-fixed) |
| **Espace libre** | 500 Mo | 2,5 Go |
| **Version** | 1.03 | 1.03 |
| **Télécharger** | [Windows](https://github.com/Melankolio/WotS3-Fixed/releases/download/fixed-1.03/WotS3_Fixed_1.03_win64.zip)<br>[Linux et Steam Deck (expérimental)](https://github.com/Melankolio/WotS3-Fixed/releases/download/fixed-1.03/WotS3_Fixed_1.03_linux64.zip) | [Windows](https://github.com/Melankolio/WotS3-Fixed/releases/download/fixed-plus-1.03/WotS3%2B_Fixed_1.03_win64.zip)<br>[Linux et Steam Deck (expérimental)](https://github.com/Melankolio/WotS3-Fixed/releases/download/fixed-plus-1.03/WotS3%2B_Fixed_1.03_linux64.zip) |
| **Petite mise à jour depuis la version précédente** | [Windows](https://github.com/Melankolio/WotS3-Fixed/releases/download/fixed-1.03/WotS3_Fixed_1.03_update_win64.zip)<br>[Linux et Steam Deck (expérimental)](https://github.com/Melankolio/WotS3-Fixed/releases/download/fixed-1.03/WotS3_Fixed_1.03_update_linux64.zip) | [Windows](https://github.com/Melankolio/WotS3-Fixed/releases/download/fixed-plus-1.03/WotS3%2B_Fixed_1.03_update_win64.zip)<br>[Linux et Steam Deck (expérimental)](https://github.com/Melankolio/WotS3-Fixed/releases/download/fixed-plus-1.03/WotS3%2B_Fixed_1.03_update_linux64.zip) |

Tous les paquets demandent un PC 64 bits. N'installe qu'une version à la fois.

## Nouveau dans la 1.03, et comment mettre à jour

La 1.03, pour les deux versions, corrige un plantage rare ainsi que le plantage ou le bruit fort de certaines scènes, ajoute un réglage pour la secousse de la caméra en combat, et rend justes la chute des corps, les écrans et les petites animations au-dessus de 30 images par seconde.

Dans WotS3+ Fixed 1.03, les tenues secrètes des compagnes peuvent aussi être débloquées pour ton personnage : active la tenue dans les Paramètres secrets, puis bats la compagne avec le dos de la lame pendant qu'elle la porte.

Avant cela, la 1.02 a réparé la mémoire de l'épouse en New Game+ (WotS3+ Fixed seulement), et la 1.01 a donné à chaque personnage sa propre ombre (**[images de comparaison, 1.00 et 1.01](https://imgur.com/a/wots3-wots3-fixed-v1-00-vs-v1-01-3TPuIvj)**).

Si tu as la version juste avant (WotS3+ Fixed 1.02, ou WotS3 Fixed 1.01), la petite mise à jour suffit. Pour WotS3+ Fixed, tu n'as plus besoin de l'image disque. Tes sauvegardes et tes réglages sont gardés.

Avec une version plus ancienne, applique dans l'ordre les mises à jour manquantes : WotS3 Fixed [1.01](https://github.com/Melankolio/WotS3-Fixed/releases/tag/fixed-1.01), WotS3+ Fixed [1.01](https://github.com/Melankolio/WotS3-Fixed/releases/tag/fixed-plus-1.01) et [1.02](https://github.com/Melankolio/WotS3-Fixed/releases/tag/fixed-plus-1.02).

1. Extrais la mise à jour, puis mets le dossier `WotS3_Fixed_Update` ou `WotS3+_Fixed_Update` dans le dossier du jeu, à côté de `WayOfTheSamurai3.exe`. Laisse le dossier du correctif à sa place.
2. Ferme le jeu. Sous Windows, double-clique sur `Update.bat` dans ce dossier. Sous Linux, ouvre un terminal dans ce dossier et tape `bash Update.sh`.

Si tes fichiers ne sont pas ceux que la mise à jour attend, elle le dit, en anglais, et ne change rien.

## L'image disque, pour WotS3+ Fixed

WotS3+ Fixed ne contient pas le jeu Plus : il en prend le contenu dans une image disque (.iso) de ton propre exemplaire de Samurai Dou 3 Plus. Il faut le disque PS3 japonais **BLJS50009, version 1.00**, déchiffré. L'installateur la vérifie et refuse toute autre image. Cette page ne dit pas où la trouver.

## Installation

Il y a aussi un [guide sur Steam](https://steamcommunity.com/sharedfiles/filedetails/?id=3867550502), en anglais : installation, mise à jour, réglages conseillés et questions courantes.

1. Pars du jeu Steam, sans autre mod. Si l'autre version est installée, [retire-la](#retirer-le-correctif-ou-changer-de-version) d'abord. En cas de doute, dans Steam : clic droit sur le jeu > Propriétés > Fichiers installés > Vérifier l'intégrité des fichiers du jeu.
2. Extrais le paquet, puis mets le dossier `WotS3_Fixed` ou `WotS3+_Fixed` dans le dossier du jeu, à côté de `WayOfTheSamurai3.exe`. Pour trouver le dossier du jeu, dans Steam : clic droit sur le jeu > Gérer > Parcourir les fichiers locaux.
3. Pour WotS3+ Fixed seulement : mets ton image disque dans le dossier `WotS3+_Fixed`.
4. Ferme le jeu, puis :
   - **Windows** : double-clique sur `Install.bat` dans ce dossier.
   - **Linux** : ouvre un terminal dans ce dossier et tape `bash Install.sh`. Sur Steam Deck, passe d'abord en mode bureau.

WotS3+ Fixed prend jusqu'à trois minutes à s'installer. Si un fichier ou l'image disque n'est pas le bon, l'installateur le dit, en anglais, et laisse le jeu comme il était. Rien n'est téléchargé.

Sous Windows, un antivirus peut donner une fausse alerte, car le programme du jeu est modifié.

Linux : il faut un système 64 bits (x86_64) de 2022 ou plus récent, et Python 3 pour WotS3+ Fixed. Le Steam Deck l'a déjà. L'installation a été essayée sous Linux, mais pas le jeu lui-même : c'est pour cela qu'elle est expérimentale.

## Premier lancement

Lance le jeu depuis Steam. Une barre avance pendant environ une minute : le jeu prépare ses effets graphiques. Cela n'arrive qu'une fois.

Si tu avais réglé la caméra horizontale sur « Inversé » pour compenser le défaut de la version PC, remets-la sur « Normal ».

## Sauvegardes

Celles du jeu Steam conviennent aux deux versions. Gardes-en une copie avant de jouer à WotS3+ Fixed : une fois enregistrée avec du contenu de Plus, une sauvegarde peut faire planter le jeu d'origine et WotS3 Fixed.

## Retirer le correctif, ou changer de version

Ferme le jeu. Sous Windows, double-clique sur `Uninstall.bat` dans le dossier de la version installée. Sous Linux, ouvre un terminal dans ce dossier et tape `bash Uninstall.sh`. Tes fichiers d'origine reviennent. Tes sauvegardes et tes réglages sont gardés. Tu peux ensuite installer l'autre version.

## Signaler un problème

Regarde d'abord les [problèmes connus](https://github.com/Melankolio/WotS3-Fixed/issues/1), puis [ouvre un signalement](https://github.com/Melankolio/WotS3-Fixed/issues/new/choose). Un court formulaire, en anglais, demande ce qu'il faut. Tu peux répondre en français. Il faut un compte GitHub, gratuit.

## Le contenu de Plus (WotS3+ Fixed seulement)

- 40 pièces d'armes, vendues ou trouvées en jeu.
- Seize accessoires et trois objets : huile, pierre à aiguiser et un remède qui ramène la vitalité maximale à 1000.
- Osei, Itsuse, la Princesse et Sensei peuvent devenir ton épouse, avec leurs propres dialogues.
- Plus de récompenses en fin de partie. Les 12 accessoires vendus en contenu payant pour le jeu PC ne sont pas donnés.
- Une cinquième difficulté à débloquer, « Extrême ».
- À partir du niveau 50, le forgeron peut rendre une arme inusable.
- De nouvelles tenues, et une héroïne avec sa propre voix.
- Des tenues secrètes pour les compagnes, à débloquer.
- Tout est traduit en français, en anglais et en allemand, avec les mots de la version officielle. Le texte japonais est celui d'origine.
- **(Nouveau)** Une liste des succès dans le jeu : les 50 de Steam et 10 pour Plus, avec un message à l'écran. Les 10 de Plus n'existent pas sur Steam : le jeu les garde dans une partie inutilisée de System.dat, à côté de tes sauvegardes.
- Le logo de Plus sur l'écran titre, pendant les chargements et dans le menu Pause.

## Ce que la 1.03 corrige et ajoute (les deux versions)

**(PS3)** = fonctionne de nouveau comme sur PS3.   **(Nouveau)** = n'existait pas dans le jeu d'origine.

### Nouveau dans la 1.03

- Corrigé : plantage rare pendant que le jeu chargeait ses sons, surtout au retour à l'écran titre.
- Certaines scènes plantaient ou faisaient un bruit fort, parce que le jeu se perdait dans leur fichier son. La longue scène finale d'une des fins en faisait partie. Elles se jouent maintenant normalement.
- **(Nouveau)** Secousse de la caméra en combat : l'image tremble quand tes coups forts touchent. Choisis Sans, Réduite ou Normale (Paramètres > Caméra). Normale par défaut, comme avant.
- Au-dessus de 30 images par seconde, certaines choses suivaient encore le rythme d'origine. Maintenant : les corps tombent sans à-coups ; le sabre au fourreau ne saute plus à la ceinture quand tu changes de mouvement ; l'écran noir entre deux lieux n'est plus écourté ; dans les boutiques, l'icône de sortie ne disparaît plus et la deuxième réplique du marchand ne reste plus trop longtemps.
- Certains menus, bulles, mini-jeux et petites animations n'avançaient que 30 fois par seconde, quel que soit ton réglage. Ils suivent maintenant ta cadence, avec la même durée.
- Au château, une porte et une jarre pouvaient apparaître au milieu du pont. Elles sont maintenant affichées à leur place, comme les autres objets qu'on peut pousser.

### Nouveau dans la 1.01

- Chaque personnage et chaque tenue a maintenant sa propre ombre. Le jeu n'avait que deux silhouettes pour tout le monde, celles d'un homme de taille moyenne : cela se voyait surtout sur les femmes, les enfants et les personnages très grands. L'ombre d'un personnage plus petit ou plus grand que la normale est aussi à la bonne hauteur.
- Un personnage débloqué que tu joues garde tous ses détails. Son modèle devenait plus grossier dès que la caméra était à 2,5 m.
- Corrigé : plantage quand Windows retire un instant l'affichage pendant une vidéo.

### Son

- **(PS3)** Onze musiques tournent de nouveau en boucle : cartes, nuit, combats et menu. Elles s'arrêtaient à la fin du morceau.
- **(PS3)** La musique du lieu s'efface au début d'un combat, au lieu de continuer sous celle du combat.
- **(PS3)** Direction, distance et volume des sons placés dans le décor.
- **(PS3)** Les bruits de pas gardent le volume prévu.
- **(PS3)** Les sons d'ambiance s'arrêtent quand on quitte leur zone.
- **(PS3)** Quand on passe une partie d'une scène, la suivante joue ses propres voix et sa propre musique.
- Plus de craquement à l'ouverture et à la fermeture du menu Pause.
- Plus de petit bruit sec au départ de certains sons.
- Le jeu ne se ferme plus quand on débranche un casque ou que Windows refuse un son. Relance le jeu pour retrouver le son.

### Stabilité

- Corrigé : plantage à la saisie du nom d'une nouvelle partie.
- Corrigé : plantage rare au départ pour un champ de bataille.
- Corrigé : plantage rare sur l'écran titre.
- Corrigé : plantage quand Windows retire un instant l'affichage (réveil de l'écran, parfois `Alt-Tab`).
- `Alt-Tab` pendant une scène ne la dérègle plus.
- **(Nouveau)** Le jeu peut utiliser jusqu'à 4 Go de mémoire au lieu de 2.

### Fluidité

- **(Nouveau)** Cadence au choix : 30, 60, 90, 120, 150, 180, 210 ou 240 images par seconde, à la vitesse normale du jeu. 60 par défaut. Si la valeur est trop haute pour ton écran, le jeu prend la plus proche en dessous. La V-Sync reste toujours active. Sous 30, le jeu ralentit, comme avant.
- Le jeu n'occupe plus un cœur entier du processeur juste pour attendre l'image suivante : moins de chaleur et de bruit.
- **(PS3)** Plus de saccade à chaque nouvel éclairage : les effets sont préparés une fois, puis gardés.

### Commandes et caméra

- **(PS3)** Caméra horizontale : « Normal » tourne dans le bon sens.
- **(PS3)** Arrêt de la lame à mains nues : à la manette, les sticks suivent maintenant la consigne affichée.
- La caméra suit directement la souris : plus de zone morte, et rien ne se perd quand l'image est lente. **(Nouveau)** Vitesse de la souris de 25 à 300 %.
- **(Nouveau)** Dans les menus, la molette monte et descend, et Échap revient en arrière.
- On passe de la manette au clavier à tout moment, sans redémarrer. Le curseur se cache à la manette.
- **(Nouveau)** Recentrer la caméra derrière le héros : R3 à la manette, R au clavier. Modifiable dans les commandes.
- **(Nouveau)** Clic gauche et clic droit attribuables à une action (attaque, garde...) dans « Configuration des touches ». Chaque action a deux cases : la touche du clavier peut rester. Rien ne change tant que tu ne les attribues pas. Échap annule.

### Menus et textes

- **(PS3)** Lettres accentuées en français et en allemand : même taille et même ligne que les autres.
- Version française : 39 répliques de trois marchands et forgerons étaient restées en anglais. Elles sont traduites.
- Les visages des marchands, forgerons et compagnons ne sont plus flous dans leur menu.
- Version japonaise : deux textes ne se chevauchent plus sur l'écran de résultat.
- Écran titre : le petit carré sombre et les traits parasites autour du menu ont disparu.
- **(Nouveau)** Au moment de quitter : écran titre, bureau ou rester.
- **(Nouveau)** Une explication pour chaque réglage, y compris ceux d'origine, et un onglet Image. Les autres réglages ajoutés sont dans les onglets du jeu : Général (appelé à tort « Audio » à l'origine), Caméra et Affichage.
- **(Nouveau)** Les logos et les films du lancement peuvent être passés.
- **(Nouveau)** Taille du HUD de 50 à 150 %.
- **(Nouveau)** Le jeu peut rester actif en arrière-plan (Paramètres > Affichage). En mode fenêtré ou sans bordure seulement, pas en plein écran.

### Image

- **(Nouveau)** Expérimental : écrans plus larges que le 16:9 (21:9, 32:9). Le décor remplit tout l'écran, le HUD va vers les bords, et ces résolutions sont toujours dans la liste, même sur un écran 16:9. Les cinématiques et les menus du jeu n'ont pas été conçus pour ce format : les menus restent au centre, et les cinématiques peuvent montrer sur les bords des choses qui devaient rester cachées. Pour l'image prévue, choisis une résolution 16:9.
- Les bords des ombres du jeu ne fourmillent plus. **(Nouveau)** Finesse des ombres au choix.
- **(Nouveau)** Échelle de rendu de 50 à 200 % : image plus fine ou jeu plus rapide. 100 % par défaut.
- L'image était un peu floue dans toutes les définitions autres que 720p. Elle est maintenant nette.
- **(Nouveau)** Filtrage anisotrope : 2x, 4x, 8x ou 16x. 16x par défaut.
- **(Nouveau)** Anticrénelage : FXAA ou SMAA. Désactivé par défaut.
- **(Nouveau)** Netteté de l'image : Non, Doux, Moyen ou Fort. « Non » par défaut.
- **(Nouveau)** Le flou de profondeur peut être coupé dans le menu.

## Ce que contiennent les paquets

Les patchs contiennent les différences avec tes propres fichiers. Ils ne servent à rien sans le jeu Steam. Quelques images retouchées sont en entier ou presque : la police, l'écran titre et des images des menus. Les silhouettes d'ombre sont tirées des modèles les plus simples du jeu (et de Plus, dans WotS3+ Fixed), et deux listes de personnages les accompagnent. Dans WotS3+ Fixed, le logo de Plus ainsi que les 60 images et textes japonais de la liste des succès viennent de Plus.

Les patchs ne se lisent pas comme du texte : le dossier `changes` les décrit donc en clair, en anglais. L'installateur de WotS3+ Fixed se lit aussi : `tool/WotS3Plus.cs` sous Windows, `tool/WotS3Plus.py` sous Linux.

## Pour les curieux

La [documentation technique](technical/README.md), en anglais, explique le fonctionnement du jeu et de son moteur, avec les outils qui ont servi à les étudier.

## Remarques

- Les patchs ne marchent qu'avec ta propre copie Steam du jeu.

## Ayants droit, licences et remerciements

- Way of the Samurai 3 et Way of the Samurai 3 Plus appartiennent à leurs ayants droit : **©Spike Chunsoft Co., Ltd. Developed by ACQUIRE Corp. All Rights Reserved.** Version PC par Ghostlight Ltd. Ces patchs ne sont pas officiels : ces sociétés ne les ont ni faits ni approuvés.
- Mon propre travail peut être réutilisé, modifié et partagé librement, à condition de citer Melankolio : licence MIT pour le code, CC BY 4.0 pour les textes. Cela ne couvre rien de ce qui vient du jeu. Détails, en anglais : [droits et licences](../LICENSES.md).
- [Xdelta 3](https://github.com/jmacd/xdelta) 3.3.0, de Joshua MacDonald, applique les patchs : licence Apache 2.0.
- [libsndfile](https://github.com/libsndfile/libsndfile) 1.2.2, d'Erik de Castro Lopo et d'autres auteurs, convertit les voix de l'héroïne dans WotS3+ Fixed : LGPL 2.1. Il contient mpg123 et LAME (LGPL), ainsi que FLAC, Ogg, Opus et Vorbis (BSD).
- Deux des retouches contre le plantage à la saisie du nom viennent de [wardite](https://github.com/nathan-baggs/wardite), de Nathan Baggs : Boost Software License 1.0. Un grand merci.
- Les licences de Xdelta 3 et de libsndfile sont dans le dossier `tool` des paquets.
- Ces patchs ont été construits avec l'aide de Claude, l'IA d'Anthropic, pour l'assistance technique.
