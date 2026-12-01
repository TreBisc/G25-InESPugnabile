"""Genera firmware/logo.py: la schermata di avvio dell'OLED (128x64, 1 bit per pixel).

Gira sul PC, non sulla scheda. Serve:
- Python con Pillow (pip install pillow);
- rsvg-convert (brew install librsvg) per disegnare il simbolo dal file SVG del brand;
- il font Manrope (Manrope[wght].ttf da https://github.com/google/fonts/tree/main/ofl/manrope).

Uso, dalla cartella inESPugnabile/:
    python3 software/strumenti/genera_logo_oled.py percorso/Manrope[wght].ttf [anteprima.png]

Composizione: simbolo (brand/assets/logo/logo-bianco.svg) al centro in alto e sotto il nome
"InESPugnabile" in Manrope 800 con crenatura -0,045 em, come nel logotipo del brand.
Bianco su nero, come la versione su Inchiostro. "ESP" non e' sottolineato (scelta del gruppo).

Come si ottiene la qualita' su 128x64 pixel a 1 bit:
- simbolo: disegnato 16 volte piu' grande, ridotto facendo la media dei pixel e reso perfettamente
  simmetrico (la meta' destra e' lo specchio della sinistra); a 42 px gli archi sono larghi 3 pixel pieni;
- nome: disegnato gia' alla dimensione del display con l'hinting del font (le aste cadono sulla griglia
  dei pixel), ogni lettera su un pixel intero, poi una soglia sulle sfumature: aste regolari da 2 pixel.
"""

import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFont

LARGHEZZA, ALTEZZA = 128, 64
ALTEZZA_SIMBOLO = 42            #pixel sull'OLED
DIMENSIONE_NOME = 16            #corpo del font in pixel sull'OLED
SPAZIO = 3                      #pixel tra simbolo e nome
SCALA_SIMBOLO = 16              #il simbolo si disegna 16 volte piu' grande e poi si riduce
SOGLIA_SIMBOLO = 128            #0-255: sopra la soglia il pixel si accende
SOGLIA_NOME = 100

CARTELLA = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.normpath(os.path.join(CARTELLA, "..", ".."))
SVG_SIMBOLO = os.path.join(RADICE, "brand", "assets", "logo", "logo-bianco.svg")
USCITA = os.path.join(RADICE, "software", "firmware", "logo.py")


def soglia(immagine, valore):
    return immagine.point(lambda v: 255 if v >= valore else 0).convert("1")


def simbolo():
    #Il simbolo dal suo SVG, bianco su nero, alto ALTEZZA_SIMBOLO pixel e simmetrico
    with tempfile.TemporaryDirectory() as cartella:
        png = os.path.join(cartella, "simbolo.png")
        subprocess.run(["rsvg-convert", "-h", str(ALTEZZA_SIMBOLO * SCALA_SIMBOLO), "-b", "black",
                        SVG_SIMBOLO, "-o", png], check=True)
        grande = Image.open(png).convert("L")
    larghezza = round(grande.width * ALTEZZA_SIMBOLO / grande.height)
    piccolo = soglia(grande.resize((larghezza, ALTEZZA_SIMBOLO), Image.BOX), SOGLIA_SIMBOLO)
    sinistra = piccolo.crop((0, 0, (larghezza + 1) // 2, ALTEZZA_SIMBOLO))
    piccolo.paste(sinistra.transpose(Image.FLIP_LEFT_RIGHT), (larghezza // 2, 0))
    return piccolo


def nome(percorso_font):
    #"InESPugnabile" in Manrope 800 alla dimensione vera, una lettera alla volta su pixel interi,
    #con la crenatura del font tra le coppie di lettere e in piu' -0,045 em come nel brand
    font = ImageFont.truetype(percorso_font, DIMENSIONE_NOME)
    font.set_variation_by_axes([800])
    testo = "InESPugnabile"
    immagine = Image.new("L", (LARGHEZZA + 20, DIMENSIONE_NOME * 2), 0)
    disegno = ImageDraw.Draw(immagine)
    x = 0.0
    for i, lettera in enumerate(testo):
        disegno.text((round(x), 0), lettera, fill=255, font=font)
        x += font.getlength(lettera) - 0.045 * DIMENSIONE_NOME
        if i + 1 < len(testo):
            coppia = testo[i:i + 2]
            x += font.getlength(coppia) - font.getlength(coppia[0]) - font.getlength(coppia[1])
    immagine = soglia(immagine, SOGLIA_NOME)
    return immagine.crop(immagine.getbbox())


def componi(percorso_font):
    tela = Image.new("1", (LARGHEZZA, ALTEZZA), 0)
    s = simbolo()
    n = nome(percorso_font)
    assert n.width <= LARGHEZZA, "il nome non entra nello schermo"
    altezza_blocco = s.height + SPAZIO + n.height
    assert altezza_blocco <= ALTEZZA, "simbolo e nome non entrano nello schermo"
    y = (ALTEZZA - altezza_blocco) // 2
    tela.paste(s, ((LARGHEZZA - s.width) // 2, y))
    tela.paste(n, ((LARGHEZZA - n.width) // 2, y + s.height + SPAZIO))
    return tela


def byte_mono_hlsb(immagine):
    #Formato framebuf.MONO_HLSB: 8 pixel orizzontali per byte, il primo pixel nel bit piu' alto
    dati = bytearray()
    for y in range(ALTEZZA):
        for x0 in range(0, LARGHEZZA, 8):
            byte = 0
            for i in range(8):
                if immagine.getpixel((x0 + i, y)):
                    byte |= 0x80 >> i
            dati.append(byte)
    return dati


def scrivi_logo_py(dati):
    righe = [
        "#InESPugnabile - schermata di avvio dell'OLED, 128x64 pixel",
        "#Generato da software/strumenti/genera_logo_oled.py: non modificarlo a mano.",
        "#Formato framebuf.MONO_HLSB: ogni byte sono 8 pixel in orizzontale (bit alto = pixel a sinistra),",
        "#16 byte per riga del display, 64 righe.",
        "",
        "LARGHEZZA = %d" % LARGHEZZA,
        "ALTEZZA = %d" % ALTEZZA,
        "",
        "LOGO = (",
    ]
    for y in range(ALTEZZA):
        riga = dati[y * 16:(y + 1) * 16]
        righe.append('    b"' + "".join("\\x%02x" % b for b in riga) + '"')
    righe.append(")")
    with open(USCITA, "w") as file:
        file.write("\n".join(righe) + "\n")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    logo = componi(sys.argv[1])
    scrivi_logo_py(byte_mono_hlsb(logo))
    print("Scritto", USCITA)
    if len(sys.argv) > 2:
        logo.convert("L").resize((LARGHEZZA * 4, ALTEZZA * 4), Image.NEAREST).save(sys.argv[2])
        print("Anteprima", sys.argv[2])
