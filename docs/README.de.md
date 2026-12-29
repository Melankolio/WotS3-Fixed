<p align="center"><img src="../assets/header.png" alt="WotS3 Fixed" width="640"></p>

<p align="center"><a href="../README.md">English</a> · <a href="README.fr.md">Français</a> · <b>Deutsch</b> · <a href="README.ja.md">日本語</a></p>

# WotS3 Fixed

*Ein Fix von Melankolio.*

**Inoffizieller Fix für Way of the Samurai 3 (PC, Steam)**

Er behebt die Fehler der PC-Version, stellt wieder her, was auf der PS3 funktionierte, und fügt einige Einstellungen hinzu. Geschichte, Inhalt und Stimmung des Spiels bleiben unverändert.

## Download

Lade **`WotS3_Fixed_1.00.zip`** aus der [neuesten Version](https://github.com/Melankolio/WotS3-Fixed/releases/latest) herunter und entpacke die Datei.

## Installation

1. Voraussetzung ist das Steam-Spiel ohne andere Mods. Im Zweifel in Steam: Rechtsklick auf das Spiel > Eigenschaften > Installierte Dateien > Dateien auf Fehler überprüfen.
2. Lege den Ordner `WotS3_Fixed` in den Spielordner, neben `WayOfTheSamurai3.exe`.
3. Beende das Spiel und doppelklicke im Ordner `WotS3_Fixed` auf `Install.bat`.

Ist eine Datei nicht im Originalzustand, meldet `Install.bat` das und lässt das Spiel unverändert. Die Meldungen sind auf Englisch.

## Erster Start

Starte das Spiel über Steam. Etwa eine Minute lang füllt sich ein Balken: Das Spiel bereitet seine Grafikeffekte vor. Das geschieht nur einmal.

Falls du die horizontale Kamera auf „Invertiert“ gestellt hattest, um den Fehler der PC-Version auszugleichen, stelle sie wieder auf „Normal“.

## Spielstände

Spielstände des Steam-Spiels funktionieren. Spielstände mit Inhalten aus Way of the Samurai 3 Plus können das Spiel abstürzen lassen.

## Entfernen

Beende das Spiel und doppelklicke im Ordner `WotS3_Fixed` auf `Uninstall.bat`: Deine Originaldateien kommen zurück. Spielstände und Einstellungen bleiben erhalten.

## Was 1.00 behebt und hinzufügt

**(PS3)** = funktioniert wieder wie auf der PS3.   **(Neu)** = gab es im Originalspiel nicht.

### Ton

- **(PS3)** Elf Musikstücke laufen wieder in Schleife: Karten, Nacht, Kämpfe und Menü. Vorher endeten sie mit dem Stück.
- **(PS3)** Die Musik des Ortes blendet zu Kampfbeginn aus, statt unter der Kampfmusik weiterzulaufen.
- **(PS3)** Richtung, Entfernung und Lautstärke der Geräusche in der Spielwelt.
- **(PS3)** Schritte behalten ihre vorgesehene Lautstärke.
- **(PS3)** Umgebungsgeräusche enden, wenn man ihren Bereich verlässt.
- **(PS3)** Überspringt man einen Teil einer Szene, spielt der nächste seine eigenen Stimmen und seine eigene Musik.
- Kein Knacken mehr beim Öffnen und Schließen des Pausemenüs.
- Kein kurzes Klicken mehr beim Start mancher Geräusche.
- Das Spiel schließt sich nicht mehr, wenn ein Kopfhörer abgezogen wird oder Windows einen Ton ablehnt. Starte das Spiel neu, um den Ton zurückzubekommen.

### Stabilität

- Behoben: Absturz bei der Namenseingabe eines neuen Spiels.
- Behoben: seltener Absturz beim Aufbruch zu einem Schlachtfeld.
- Behoben: seltener Absturz auf dem Titelbild.
- `Alt-Tab` während einer Szene bringt sie nicht mehr durcheinander.
- **(Neu)** Das Spiel kann bis zu 4 GB Speicher statt 2 nutzen.

### Flüssigkeit

- **(Neu)** Bildrate nach Wahl: 30, 60, 90, 120, 150, 180, 210 oder 240, bei normaler Spielgeschwindigkeit. Standard ist 60. Ist der Wert zu hoch für deinen Bildschirm, nimmt das Spiel den nächstniedrigeren. V-Sync ist immer aktiv. Unter 30 läuft das Spiel langsamer, wie zuvor.
- **(PS3)** Kein Ruckeln mehr bei jeder neuen Beleuchtung: Die Effekte werden einmal vorbereitet und behalten.

### Steuerung und Kamera

- **(PS3)** Horizontale Kamera: „Normal“ dreht in die richtige Richtung.
- **(PS3)** Klinge mit bloßen Händen fangen: Mit dem Gamepad folgen die Sticks nun der Anweisung auf dem Bildschirm.
- Die Kamera folgt der Maus direkt: keine tote Zone mehr, und bei langsamem Bild geht nichts verloren. **(Neu)** Mausgeschwindigkeit von 25 bis 300 %.
- **(Neu)** In den Menüs geht das Mausrad nach oben und unten, Esc geht zurück.
- Jederzeit zwischen Gamepad und Tastatur wechseln, ohne Neustart. Mit dem Gamepad verschwindet der Mauszeiger.
- **(Neu)** Kamera hinter dem Helden zentrieren: R3 am Gamepad, R auf der Tastatur. In der Steuerung änderbar.
- **(Neu)** Linke und rechte Maustaste lassen sich unter „Tastaturbelegung bearbaiten“ einer Aktion zuweisen (Angriff, Abwehr...). Jede Aktion hat zwei Felder, die Taste kann also bleiben. Ohne Zuweisung ändert sich nichts. Esc bricht ab.

### Menüs und Texte

- **(PS3)** Umlaute und Buchstaben mit Akzent im Deutschen und Französischen: gleiche Größe und gleiche Zeile wie die anderen.
- Französische Version: 39 Sätze von drei Händlern und Schmieden waren englisch geblieben. Sie sind jetzt übersetzt.
- Die Gesichter von Händlern, Schmieden und Begleitern sind in ihren Menüs nicht mehr unscharf.
- Japanische Version: Zwei Texte überlappen sich auf dem Ergebnisbildschirm nicht mehr.
- Titelbild: Das kleine dunkle Quadrat und die störenden Linien am Menü sind verschwunden.
- **(Neu)** Beim Beenden: Titelbild, Desktop oder Bleiben.
- **(Neu)** Eine Erklärung zu jeder Einstellung, auch zu den ursprünglichen, und ein Reiter „Bild“. Die übrigen neuen Einstellungen stehen in den Reitern des Spiels: Allgemein (ursprünglich fälschlich „Sound“), Kamera und Anzeige.
- **(Neu)** Logos und Videos beim Start lassen sich überspringen.
- **(Neu)** HUD-Größe von 50 bis 150 %.
- **(Neu)** Das Spiel kann im Hintergrund weiterlaufen (Einstellungen > Anzeige). Nur im Fenster oder randlos, nicht im Vollbild.

### Bild

- **(Neu)** Experimentell: Bildschirme breiter als 16:9 (21:9, 32:9). Die Umgebung füllt den ganzen Bildschirm, das HUD rückt an die Ränder, und diese Auflösungen stehen immer in der Liste, auch auf einem 16:9-Bildschirm. Die Zwischensequenzen und Menüs des Spiels wurden nicht für dieses Format entworfen: Die Menüs bleiben in der Mitte, und in Zwischensequenzen können an den Rändern Dinge zu sehen sein, die verborgen bleiben sollten. Für das vorgesehene Bild eine 16:9-Auflösung wählen.
- Die Ränder der Spielschatten flimmern nicht mehr. **(Neu)** Schattenqualität wählbar.
- **(Neu)** Renderskalierung von 50 bis 200 %: feineres Bild oder schnelleres Spiel. Standard ist 100 %.
- Das Bild war in jeder anderen Auflösung als 720p leicht unscharf. Jetzt ist es scharf.
- **(Neu)** Anisotrope Filterung: 2x, 4x, 8x oder 16x. Standard ist 16x.
- **(Neu)** Kantenglättung: FXAA oder SMAA. Standardmäßig aus.
- **(Neu)** Bildschärfe: Aus, Leicht, Mittel oder Stark. Standardmäßig aus.
- **(Neu)** Die Tiefenunschärfe lässt sich im Menü abschalten.

## Was die Patches enthalten

Die Patches im Ordner `patches` enthalten nur die Unterschiede zu deinen eigenen Dateien. Sie sind nicht als Text lesbar. Deshalb beschreibt der Ordner `changes` sie im Klartext, auf Englisch: geänderte Dateien, Adressen im Programm, Grafikcode, Musikschleifen, übersetzte Sätze.

Ohne das Originalspiel sind sie nutzlos. Nur das Bild der Schriftart ist vollständig enthalten, weil ihre Buchstaben neu gezeichnet wurden.

Xdelta 3 von Joshua MacDonald wendet die Patches an. Die Lizenz liegt im Ordner `tool`.

## Hinweise

- Die Patches funktionieren nur mit deiner eigenen Steam-Kopie des Spiels.
- Inoffizieller Fan-Fix. Way of the Samurai 3 ist eine Marke der jeweiligen Inhaber.
