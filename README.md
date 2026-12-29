# OppiClock Digital

Eine kleine, rahmenlose Desktop-Uhr für **macOS auf Apple Silicon**. Die leuchtenden Ziffern, die schwach sichtbaren ausgeschalteten Segmente und der Lichtreflex auf dem Glas sind klassischen Vakuumfluoreszenzanzeigen (VFD) nachempfunden.

![OppiClock Digital mit türkis leuchtenden Ziffern im schwarzen Gehäuse](docs/anzeige.png)

**[Mac-App herunterladen · v0.4 · Apple Silicon](https://github.com/Oppi0815/OppiClockDigital/releases/download/v0.4/OppiClockDigital-v0.4-macOS-arm64.zip)**

## Installation

1. ZIP-Datei entpacken und **OppiClock Digital.app** in den Ordner **Programme** ziehen.
2. Die App mit einem Doppelklick öffnen. Python und die Schrift sind bereits enthalten.

Die App ist lokal signiert und nicht von Apple notarisiert. macOS kann den Start nach einem Internetdownload blockieren. [Apple erklärt die Sicherheitshinweise für heruntergeladene Apps](https://support.apple.com/de-de/102445).

## Bedienung

| Aktion | Ergebnis |
| --- | --- |
| Linke Maustaste halten und ziehen | Uhr verschieben |
| Über der Uhr scrollen | Anzeige vergrößern oder verkleinern |
| Rechtsklick → Leuchtfarbe | Türkis, Grün, Rot, Eisblau, Nixie-Orange, Bernstein, Weiß oder Violett wählen |
| Rechtsklick → Immer im Vordergrund | Uhr über anderen Fenstern halten oder diese Einstellung aufheben |
| Rechtsklick → Beenden | Position, Größe, Vordergrund und Farbe speichern und die Uhr schließen |

Die Einstellungen stehen in `~/OppiClock_Digital.json`. Für einen Neustart mit Standardwerten die Uhr beenden und diese Datei umbenennen.

## Aus dem Quellcode starten

Das Projekt entstand beim schrittweisen Lernen von Python. Die gesamte Uhr steckt in [uhr.py](uhr.py). Tkinter übernimmt die Bedienung, Pillow zeichnet Lichtschein und Glas. Der Cache in `rahmen_erstellen()` hält das Gehäuse bereit, bis sich die Größe ändert.

Getestet mit Python 3.13 und Tk 8.6 auf macOS. Die transparente Fensterdarstellung nutzt macOS-spezifische Tk-Funktionen. In einem Terminal im Projektordner ausführen:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python uhr.py
```

Die Datei `DSEG7Classic-Regular.ttf` bleibt neben `uhr.py`. Eine systemweite Installation der Schrift ist nicht erforderlich.

### App auf einem Apple-Silicon-Mac bauen

In derselben virtuellen Umgebung ausführen:

```bash
python -m pip install pyinstaller==6.22.3
python -m PyInstaller OppiClockDigital.spec
```

Die App liegt anschließend in `dist/OppiClock Digital.app`.

## Autor und Lizenzen

Entwickelt von Horst Oppermann mit ChatGPT. Der eigene Programmcode steht unter der [MIT-Lizenz](LICENSE). Die Schrift [DSEG7 Classic](https://github.com/keshikan/DSEG) von Keshikan steht unter der [SIL Open Font License 1.1](DSEG-LICENSE.txt). Hinweise zu weiteren Komponenten liegen der ZIP-Datei bei.
