<p align="center"><img src="../assets/header.png" alt="WotS3 Fixed" width="640"></p>

<p align="center"><a href="../README.md">English</a> · <b>Français</b> · <a href="README.de.md">Deutsch</a> · <a href="README.ja.md">日本語</a></p>

# WotS3 Fixed

*Un correctif de Melankolio.*

**Correctif non officiel pour Way of the Samurai 3 (PC, Steam)**

Il répare les défauts de la version PC, rétablit ce qui fonctionnait sur PS3 et ajoute quelques réglages. L'histoire, le contenu et l'ambiance du jeu ne changent pas.

## Téléchargement

Prends **`WotS3_Fixed_1.00.zip`** dans la [dernière version publiée](https://github.com/Melankolio/WotS3-Fixed/releases/latest) et extrais-le.

## Installation

1. Pars du jeu Steam, sans autre mod. En cas de doute, dans Steam : clic droit sur le jeu > Propriétés > Fichiers installés > Vérifier l'intégrité des fichiers du jeu.
2. Mets le dossier `WotS3_Fixed` dans le dossier du jeu, à côté de `WayOfTheSamurai3.exe`.
3. Ferme le jeu, puis double-clique sur `Install.bat` dans le dossier `WotS3_Fixed`.

Si un fichier n'est pas celui d'origine, `Install.bat` le dit et laisse le jeu comme il était. Ses messages sont en anglais.

## Premier lancement

Lance le jeu depuis Steam. Une barre avance pendant environ une minute : le jeu prépare ses effets graphiques. Cela n'arrive qu'une fois.

Si tu avais réglé la caméra horizontale sur « Inversé » pour compenser le défaut de la version PC, remets-la sur « Normal ».

## Sauvegardes

Celles du jeu Steam conviennent. Celles faites avec du contenu de Way of the Samurai 3 Plus peuvent faire planter le jeu.

## Retirer le correctif

Ferme le jeu, puis double-clique sur `Uninstall.bat` dans le dossier `WotS3_Fixed` : tes fichiers d'origine reviennent. Tes sauvegardes et tes réglages sont gardés.

## Ce que la 1.00 corrige et ajoute

**(PS3)** = fonctionne de nouveau comme sur PS3.   **(Nouveau)** = n'existait pas dans le jeu d'origine.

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
- `Alt-Tab` pendant une scène ne la dérègle plus.
- **(Nouveau)** Le jeu peut utiliser jusqu'à 4 Go de mémoire au lieu de 2.

### Fluidité

- **(Nouveau)** Cadence au choix : 30, 60, 90, 120, 150, 180, 210 ou 240 images par seconde, à la vitesse normale du jeu. 60 par défaut. Si la valeur est trop haute pour ton écran, le jeu prend la plus proche en dessous. La V-Sync reste toujours active. Sous 30, le jeu ralentit, comme avant.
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

- **(Nouveau)** Expérimental : écrans plus larges que le 16:9 (21:9, 32:9). Le décor remplit tout l'écran, le HUD va vers les bords, et ces résolutions sont toujours dans la liste, même sur un écran 16:9. Les cinématiques et les menus du jeu n'ont pas été conçus pour ce format : les menus restent au centre, et les cinématiques peuvent montrer sur les bords des choses qui devaient rester cachées. Pour l'image prévue, choisissez une résolution 16:9.
- Les bords des ombres du jeu ne fourmillent plus. **(Nouveau)** Finesse des ombres au choix.
- **(Nouveau)** Échelle de rendu de 50 à 200 % : image plus fine ou jeu plus rapide. 100 % par défaut.
- L'image était un peu floue dans toutes les définitions autres que 720p. Elle est maintenant nette.
- **(Nouveau)** Filtrage anisotrope : 2x, 4x, 8x ou 16x. 16x par défaut.
- **(Nouveau)** Anticrénelage : FXAA ou SMAA. Désactivé par défaut.
- **(Nouveau)** Netteté de l'image : Non, Doux, Moyen ou Fort. « Non » par défaut.
- **(Nouveau)** Le flou de profondeur peut être coupé dans le menu.

## Ce que contiennent les patchs

Les patchs du dossier `patches` ne contiennent que les différences avec tes propres fichiers. Ils ne se lisent pas comme du texte : le dossier `changes` les décrit donc en clair, en anglais (fichiers modifiés, adresses dans le programme, code graphique, boucles des musiques, répliques traduites).

Ils ne servent à rien sans le jeu d'origine. La seule image fournie en entier est la police, car ses lettres ont été redessinées.

Xdelta 3, de Joshua MacDonald, applique les patchs. Sa licence est dans le dossier `tool`.

## Remarques

- Les patchs ne marchent qu'avec ta propre copie Steam du jeu.
- Correctif de fan, non officiel. Way of the Samurai 3 est une marque de ses propriétaires respectifs.
