# Autorennen für FreeGEOS

**Version 1.0.1 (2. Januar 2027):** Autorennen hat jetzt eine echte Hilfe. F1, das
Fragezeichen in der Titelleiste und **Spiel, Hilfe** öffnen sie, ein laufendes
Rennen macht dabei Pause. Das alte Anleitungsfenster entfällt.

Sechs Tiere fahren um die Wette: Hase Hoppel, Frosch Quaki, Schwein Rosa, Bär
Brummi, Katze Minka und Huhn Berta. In den Geschenken auf der Bahn stecken
Chili, Bananen, Riesenhupen und Seifenblasen, manchmal läuft eine Kuh über die
Straße, und Elli Elster berichtet live.

![Autorennen in FreeGEOS](bilder/autorennen.gif)

| 1024 x 768 | VGA 640 x 480, 16 Farben |
|---|---|
| ![1024 x 768](bilder/spiel.png) | ![VGA](bilder/vga-16-farben.png) |

## Installation

`fertig/rennen.geo` in den Ordner `WORLD` kopieren und **Autorennen** öffnen.
`rennenec.geo` ist die Fehlerprüf-Version. Die Hilfe `fertig/RENNENH.000` („Autorennen
Hilfe“) kommt nach `USERDATA\HELP`.

![Hilfe](bilder/hilfe.png)

## Regeln

- Drei Runden, sechs Autos. Platz 1, 2 und 3 bringen drei, zwei und einen Stern.
- Zwölf Strecken: Wiese, Strand, Schnee (dort rutscht es) und Zuckerland. Am
  Anfang sind drei offen; jede mit Stern geschaffte öffnet eine weitere.
- Neben der Straße geht es nur langsam voran, Abkürzen zählt nicht. Wer sich
  verfährt, schwebt auf die Bahn zurück.
- Schanzen machen Luftsprünge. Tiere haben Vorfahrt.

| Extra | Wirkung |
|---|---|
| Chili | feuriger Schub |
| Banane | fällt hinter das Auto; wer darüberfährt, dreht sich |
| Riesenhupe | alle in der Nähe hüpfen vor Schreck |
| Seifenblase | schützt einmal vor Banane, Hupe und Tieren |

## Bedienung

| Eingabe | Wirkung |
|---|---|
| Pfeil links, rechts | lenken |
| Pfeil hoch, runter | Gas; bremsen und rückwärts |
| Leertaste oder Eingabe | Extra benutzen |
| A, D, W, S und Q oder Tab | dasselbe für Spieler 2 |
| Maustaste halten | das Auto fährt zum Mauszeiger; kurzer Klick: Extra |
| 1 / 2 | neues Spiel für einen oder zwei Spieler |
| F / R / N, F2 | Fahrer / Strecke auswählen / von vorn |
| P oder Esc | Pause |
| G / T / V | Gas von selbst / Töne / volle Fenstergröße |
| F1 | Hilfe |

Im Menü Optionen lassen sich gemütliche, flotte oder rasende Gegner einstellen.

Sterne und schnellste Runden stehen in `USERDATA\RENNEN.DAT`, in der `GEOS.INI`
unter `[Autorennen]` nur vier kurze Optionen.

## Quelltext

| Datei | Inhalt |
|---|---|
| `rennen.goc` | Klassen, Menüs, Zustand, Nachrichten – **hier anfangen** |
| `rnlogik.goh` | Spielablauf: Ampel, Rennen, Ziel, Tafeln, Eingaben |
| `rnfahr.goh` | wie die Autos fahren: Lenken, Rutschen, Rempeln, Gegner |
| `rnbeweg.goh` | Extras, Tier auf der Straße, Elli, Funken, Konfetti |
| `rnbild.goh` | Landschaft, Strecke und was sich geändert hat |
| `rntafel.goh` | Leiste, Knöpfe, Sprechblase, Tafeln |
| `rnmal.goh`, `rnasm.h` | Rechnen, Bilder im Speicher zusammensetzen |
| `rnton.goh` | Klänge |
| `datei.goh` | Datenblöcke in `USERDATA\RENNEN.DAT`; in mehreren Programmen gleich |
| `rnstreck.goh` | Strecken, erzeugt von `tools/strecken.py` |
| `rnsprite.goh`, `rnicon.goh` | erzeugt von `tools/make_sprites.py`, `make_icon.py` |

Die Namen folgen den Handbüchern zum PC/GEOS-SDK:

| Art | Beispiel |
|---|---|
| Klassen, Objekte | `RennenFieldClass`, `RennenField` – Programmname voran |
| Nachrichten | `MSG_RENNEN_FIELD_TICK` |
| Funktionen | `CarMove`, `TrackGetPosition`, `PanelOpen` – das Modul voran |
| Variablen | `trackNumber`, `figureScale` – klein begonnen |
| Konstanten, Makros | `NUM_CARS`, `SFX_HORN`, `PIX_X()` |

Vor jeder Funktion steht ein Kopf mit Zweck, Parametern, Rückgabe, Vorgehen und
Aufrufern. Bei jeder globalen Variablen steht, was sie bedeutet und in welcher
Einheit. Die Werte zum Fahrgefühl stehen gesammelt am Anfang von `rnfahr.goh`.

![Strecken](bilder/strecken.png)

Neue Strecken: in `tools/strecken.py` ein paar Eckpunkte eintragen. Das Werkzeug
rundet die Kurven, prüft Radius und Abstände und sucht freie Stellen für Schanzen,
Geschenke, Tribüne und Elli. Die Autos rechnet `tools/autos.c` aus kleinen
Raummodellen in 13 Richtungen. Alle Texte liegen in Ressourcen (ResEdit), Schrift
ist die Systemschrift. Kennung `RENN`, Hersteller-ID 16506.

## Hilfe bauen

Der Text steht in `hilfe/autorennen.txt`, daraus wird die Hilfedatei:

```
python3 tools/hilfe.py hilfe/autorennen.txt "Autorennen Hilfe" fertig/RENNENH.000
```

## Bauen

```
copy Rennen %LOCAL_ROOT%\Appl\Rennen
cd %LOCAL_ROOT%\Appl\Rennen
mkmf
pmake depend
pmake rennenec.geo
pmake rennen.geo
```

## Geprüft

In FreeGEOS (CI-latest, Dezember 2026) unter DOSBox 0.74 mit 60 000 Zyklen:
1024 x 768 mit 64K Farben, 800 x 600 mit 64K und 256 Farben, 1280 x 1024 mit 256
Farben, VGA 640 x 480 mit 16 Farben. Auf dem Fehlerprüf-Kernel: Tastatur, Maus,
zwei Tasten gleichzeitig, 420 zufällige Eingaben, Beenden mit Sichern. Alle
zwölf Strecken wurden mit einem selbstfahrenden Auto bis ins Ziel gefahren; auch
die Animation oben stammt von ihm. Die Klänge sind noch nicht angehört.

2026-27 © Johannes Möller, Syhra – Apache-Lizenz 2.0
