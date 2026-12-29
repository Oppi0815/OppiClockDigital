import tkinter as tk
import tkinter.font as tkfont
import time
from tkinter import messagebox
from PIL import ImageChops
import json
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageTk
from pathlib import Path
from functools import lru_cache

fenster = tk.Tk()

fenster.title("OppiClock Digital - VFD")
fenster.configure(bg="systemTransparent")
fenster.attributes("-transparent", True)
fenster.resizable(False, False)
fenster.overrideredirect(True)

fenster.geometry("+300+300")
fenster.attributes("-topmost", True)

schrift = tkfont.Font(family="DSEG7 Classic", size=70)
schriftdatei = Path(__file__).with_name("DSEG7Classic-Regular.ttf")
einstellungsdatei = Path.home() / "OppiClock_Digital.json"

farben = {
    "Türkis": {
        "aussen": "#008875",
        "innen": "#00FFCC",
        "grundfarbe": "#45EFD0",
        "schatten": "#009D89",
        "licht": "#E0FFFF"
    },

    "Grün": {
        "aussen": "#007722",
        "innen": "#00FF44",
        "grundfarbe": "#55FF77",
        "schatten": "#009933",
        "licht": "#DDFFDD"
    },

        "Rot": {
        "aussen": "#880000",
        "innen": "#FF1100",
        "grundfarbe": "#FF3322",
        "schatten": "#AA0000",
        "licht": "#FFAAAA"
    },

    "Eisblau": {
        "aussen": "#005588",
        "innen": "#00AAFF",
        "grundfarbe": "#66CCFF",
        "schatten": "#0077AA",
        "licht": "#EEFFFF"
    },

    "Nixie-Orange": {
        "aussen": "#993300",
        "innen": "#FF5500",
        "grundfarbe": "#FF8811",
        "schatten": "#BB4400",
        "licht": "#FFE0AA"
    },

    "Bernstein": {
        "aussen": "#886600",
        "innen": "#FFAA00",
        "grundfarbe": "#FFCC33",
        "schatten": "#BB7700",
        "licht": "#FFF4CC"
    },

    "Weiß": {
        "aussen": "#777777",
        "innen": "#CCCCCC",
        "grundfarbe": "#EEEEEE",
        "schatten": "#AAAAAA",
        "licht": "#FFFFFF"
    },

    "Violett": {
        "aussen": "#550088",
        "innen": "#AA22FF",
        "grundfarbe": "#CC66FF",
        "schatten": "#7722AA",
        "licht": "#FFDDFF"
    }
}

aktuelle_farbe = "Rot"

#print(schriftdatei)
#print(schriftdatei.exists())

canvas = tk.Canvas(
    fenster,
    bg="systemTransparent",
    highlightthickness=0,
    borderwidth=0
)

canvas.pack()

@lru_cache(maxsize=1)
def rahmen_erstellen(bildgroesse):

    breite, hoehe = bildgroesse

    rand = max(4, round(hoehe * 0.07))
    radius = round(hoehe * 0.15)

    b = breite + 2 * rand
    h = hoehe + 2 * rand

    # Faktor für die Kantenglättung
    faktor = 4

    # Hochauflösenden Rahmen erzeugen
    rahmen = Image.new("RGBA", (b * faktor, h * faktor))
    stift = ImageDraw.Draw(rahmen)

    # Hilfsfunktion für die Gehäuseschichten
    def schicht(abstand, r, farbe, oben=None):

        if oben is None:
            oben = abstand

        stift.rounded_rectangle(
            (
                abstand * faktor,
                oben * faktor,
                (b - abstand) * faktor - 1,
                (h - abstand) * faktor - 1
            ),
            radius=max(1, r) * faktor,
            fill=farbe
        )

    # Äußere Metallkante
    schicht(0, radius, "#626568")

    # Dunkler Gehäusekörper
    schicht(1, radius - 1, "#25282B", oben=2)

    # Innere Vertiefung
    schicht(rand - 2, radius - 4, "#080909")

    # Rahmen mit Kantenglättung verkleinern
    rahmen = rahmen.resize(
        (b, h),
        Image.Resampling.LANCZOS
    )

    # Hochauflösende Maske für die Glasscheibe
    maske = Image.new(
        "L",
        (breite * faktor, hoehe * faktor)
    )

    ImageDraw.Draw(maske).rounded_rectangle(
        (0, 0, maske.width - 1, maske.height - 1),
        radius=max(1, radius - rand) * faktor,
        fill=255
    )

        # Maske mit Kantenglättung verkleinern
    maske = maske.resize(
        bildgroesse,
        Image.Resampling.LANCZOS
    )

    return rahmen, maske, rand


def gehaeuse(bild):

    vorlage, maske, rand = rahmen_erstellen(bild.size)

    rahmen = vorlage.copy()

    rahmen.paste(bild, (rand, rand), maske)

    return rahmen

def glasscheibe(bild):

    breite, hoehe = bild.size

    # Leichte Glastönung
    glas = Image.new("RGB", bild.size, "#103038")
    bild = Image.blend(bild, glas, 0.06)

    # Spiegelung erzeugen
    reflex = Image.new("L", bild.size, 0)
    zeichnen = ImageDraw.Draw(reflex)

    zeichnen.ellipse(
        (
            -breite * 0.3,
            -hoehe * 1.3,
            breite * 1.3,
            hoehe * 0.48
        ),
        fill=22
    )

    # Spiegelung weichzeichnen
    reflex = reflex.filter(
        ImageFilter.GaussianBlur(hoehe * 0.05)
    )

    bild.paste(
        "#D0F5FF",
        (0, 0, breite, hoehe),
        reflex
    )

    # Randabdunklung
    rand = Image.new("L", bild.size, 0)
    zeichnen = ImageDraw.Draw(rand)

    zeichnen.rounded_rectangle(
        (0, 0, breite - 1, hoehe - 1),
        radius=hoehe * 0.15,
        outline=130,
        width=max(1, round(hoehe * 0.06))
    )

    rand = rand.filter(
        ImageFilter.GaussianBlur(hoehe * 0.06)
    )

    bild.paste(
        "#000000",
        (0, 0, breite, hoehe),
        rand
    )

    return bild


def anzeigen():

    start = time.perf_counter()

    farbe = farben[aktuelle_farbe]

    groesse = schrift.cget("size")

    font = ImageFont.truetype(str(schriftdatei), groesse)

    uhrzeit = time.strftime("%H:%M:%S")

    # Abmessungen berechnen
    links, oben, rechts, unten = font.getbbox("88:88:88")

    rand = round(groesse * 0.24)

    breite = rechts - links + 2 * rand
    hoehe = unten - oben + 2 * rand

    position = (rand - links, rand - oben)

    # Hintergrund erzeugen
    bild = Image.new("RGB", (breite, hoehe), "#030908")
    zeichnen = ImageDraw.Draw(bild)

    # Ausgeschaltete Segmente
    zeichnen.text(
        position,
        "88:88:88",
        font=font,
        fill="#10221F"
    )

    # Leuchtmaske erzeugen
    maske = Image.new("L", bild.size, 0)

    ImageDraw.Draw(maske).text(
        position,
        uhrzeit,
        font=font,
        fill=255
    )

    # Äußerer Lichtschein
    aussen = maske.filter(
        ImageFilter.GaussianBlur(groesse * 0.105)
    )

    bild.paste(farbe["aussen"], (0, 0, breite, hoehe), aussen)

    # Innerer Lichtschein
    innen = maske.filter(
        ImageFilter.GaussianBlur(groesse * 0.028)
    )

    bild.paste(farbe["innen"], (0, 0, breite, hoehe), innen)

       # Grundfarbe der Leuchtsegmente
    bild.paste(farbe["grundfarbe"], (0, 0, breite, hoehe), maske)
    # Stärke des 3D-Effektes
    tiefe = max(1, round(groesse * 0.035))

    # Maske nach unten verschieben
    unten = Image.new("L", bild.size, 0)
    unten.paste(maske, (0, tiefe))

    # Maske nach oben verschieben
    oben = Image.new("L", bild.size, 0)
    oben.paste(maske, (0, -tiefe))

    # Obere und untere Kanten ermitteln
    lichtkante = ImageChops.subtract(maske, unten)
    schattenkante = ImageChops.subtract(maske, oben)

    # Kanten weichzeichnen
    lichtkante = lichtkante.filter(
        ImageFilter.GaussianBlur(tiefe * 0.5)
    )

    schattenkante = schattenkante.filter(
        ImageFilter.GaussianBlur(tiefe * 0.5)
    )

    # Untere dunklere Kante
    bild.paste(farbe["schatten"], (0, 0, breite, hoehe), schattenkante)
    # Obere helle Lichtkante
    bild.paste(farbe["licht"], (0, 0, breite, hoehe), lichtkante)

    # Glasscheibe auflegen
    bild = glasscheibe(bild)

    # Gehäuse hinzufügen
    bild = gehaeuse(bild)

    # Neue Abmessungen übernehmen
    breite, hoehe = bild.size
    # Bild anzeigen
    foto = ImageTk.PhotoImage(bild)

    canvas.configure(width=breite, height=hoehe)
    canvas.delete("all")

    r = round(hoehe * 0.13)

    # Schwarze Grundfläche
    canvas.create_rectangle(
        r, 0, breite-r, hoehe,
        fill="black", outline=""
    )

    canvas.create_rectangle(
        0, r, breite, hoehe-r,
        fill="black", outline=""
    )

    # Vier abgerundete Ecken
    for x, y in [
        (r, r),
        (breite-r, r),
        (r, hoehe-r),
        (breite-r, hoehe-r)
    ]:
        canvas.create_oval(
            x-r, y-r, x+r, y+r,
            fill="black", outline=""
        )

    # Uhr darüberlegen
    canvas.create_image(0, 0, image=foto, anchor="nw")

    canvas.image = foto

    ende = time.perf_counter()
    dauer = (ende - start) * 1000

    print(f"Bildaufbau: {dauer:.3f} ms")


def uhrzeit_aktualisieren():
    anzeigen()
    fenster.after(1000, uhrzeit_aktualisieren)

def maus_druecken(event):
    fenster.start_x = event.x
    fenster.start_y = event.y


def maus_bewegen(event):
    x = event.x_root - fenster.start_x
    y = event.y_root - fenster.start_y

    fenster.geometry(f"+{x}+{y}")

def einstellungen_laden():
    global aktuelle_farbe

    if einstellungsdatei.exists():

        with open(einstellungsdatei, "r", encoding="utf-8") as datei:
            daten = json.load(datei)

        x = daten["position_x"]
        y = daten["position_y"]

        fenster.geometry(f"+{x}+{y}")

        schrift.configure(size=daten["schriftgroesse"])

        vordergrund.set(daten["vordergrund"])
        fenster.attributes("-topmost", vordergrund.get())
        aktuelle_farbe = daten.get("leuchtfarbe", "Türkis")

        if aktuelle_farbe not in farben:
            aktuelle_farbe = "Türkis"

        farbauswahl.set(aktuelle_farbe)

        #print("Einstellungen geladen")

def einstellungen_speichern():

    daten = {
        "position_x": fenster.winfo_x(),
        "position_y": fenster.winfo_y(),
        "schriftgroesse": schrift.cget("size"),
        "vordergrund": vordergrund.get(),
        "leuchtfarbe": aktuelle_farbe
    }

    with open(einstellungsdatei, "w", encoding="utf-8") as datei:
        json.dump(daten, datei, indent=4)

    print("Einstellungen gespeichert")

def beenden(event=None):
    einstellungen_speichern()
    fenster.destroy()

def farbe_aendern():
    global aktuelle_farbe

    aktuelle_farbe = farbauswahl.get()

    anzeigen()

def vordergrund_aendern():
    fenster.attributes("-topmost", vordergrund.get())

def information():
    messagebox.showinfo(
        "Über OppiClock Digital",
        "OppiClock Digital\n"
        "Version 0.4\n\n"
        "Entwickelt von Horst Oppermann mit ChatGPT\n"
        "Dezember 2026\n\n"
        "Digitale VFD-Retro-Uhr"
    )


def menue_anzeigen(event):
    menue.tk_popup(event.x_root, event.y_root)


def skalieren(event):
    groesse = schrift.cget("size")

    if event.delta > 0:
        groesse += 2
    else:
        groesse -= 2

    groesse = max(10, min(200, groesse))

    schrift.configure(size=groesse)
    anzeigen()

# Variable für Vordergrund
vordergrund = tk.BooleanVar(value=True)
farbauswahl = tk.StringVar(value=aktuelle_farbe)

# Rechtsklick-Menü erstellen
menue = tk.Menu(fenster, tearoff=False)
farbmenue = tk.Menu(menue, tearoff=False)

for name in farben:
    farbmenue.add_radiobutton(
        label=name,
        variable=farbauswahl,
        value=name,
        command=farbe_aendern
    )

menue.add_cascade(
    label="Leuchtfarbe",
    menu=farbmenue
)

menue.add_checkbutton(
    label="Immer im Vordergrund",
    variable=vordergrund,
    command=vordergrund_aendern
)

menue.add_separator()

menue.add_command(
    label="Über OppiClock Digital",
    command=information
)

menue.add_separator()

menue.add_command(
    label="Beenden",
    command=beenden
)

einstellungen_laden()
uhrzeit_aktualisieren()

fenster.bind("<MouseWheel>", skalieren)
fenster.bind("<Button-1>", maus_druecken)
fenster.bind("<B1-Motion>", maus_bewegen)
fenster.bind("<Button-2>", menue_anzeigen)
fenster.bind("<Button-3>", menue_anzeigen)
fenster.bind("<Escape>", beenden)

#print("Uhr erfolgreich gestartet", flush=True)

fenster.mainloop()