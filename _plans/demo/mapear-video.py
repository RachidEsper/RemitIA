# -*- coding: utf-8 -*-
"""
Reescribe el bloque MEDIA de timeline-demo.html leyendo la carpeta video/.

Corrélo cada vez que generás, renombrás o descartás un clip:

    python mapear-video.py

Convención de nombres en video/:
  - clip-<clave>.mp4                 -> el take bueno (gana siempre)
  - clip-<clave>-loquesea.mp4        -> otro take del mismo clip
  - cualquier nombre con "descarte"  -> lo ignora
Si hay varios takes de una clave y ninguno es el nombre exacto, gana el más nuevo.

Claves: 01, 01b, 02, 02b, 03, 04 ... 16 (el id de la fila sin la "c").
"""
import io
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
VIDEO = os.path.join(HERE, "video")
HTML = os.path.join(HERE, "timeline-demo.html")

# Orden de las filas en el timeline.
CLAVES = ["01", "01b", "02", "02b", "03", "04", "05", "06", "07", "07b", "08",
          "09", "10", "11", "12", "13", "14", "15", "16"]

# Imagen clave de cada clip (poster del video y miniatura de la fila).
POSTERS = {
    "01":  "img/01-camion-llega.png",
    "01b": "img/02-jorge-baja-cajas.png",
    "02":  "img/03-jorge-cuenta.png",
    "02b": "img/04-tomas-no-entiende.png",
    "03":  "img/05-papeles.png",
    "15":  "img/06-camion-se-va.png",
}

# Placa HTML que se usa mientras no exista el mp4 grabado.
PLACAS = {
    "04": ("placa-titulo.html", "Placa"),
    "07": ("placa-flujo.html", "Placa flujo"),
    "07b": ("placa-mapeo.html", "Placa mapeo"),
    "16": ("placa-final.html", "Placa"),
}


def mejor_take(clave):
    """Devuelve el archivo de video que corresponde a la clave, o None."""
    if not os.path.isdir(VIDEO):
        return None
    exacto = "clip-" + clave + ".mp4"
    candidatos = []
    for nombre in os.listdir(VIDEO):
        if not nombre.lower().endswith(".mp4"):
            continue
        if "descarte" in nombre.lower():
            continue
        if nombre == exacto:
            return exacto
        # clip-01-algo.mp4 pertenece a 01; clip-01b.mp4 NO pertenece a 01.
        if re.match(r"^clip-" + re.escape(clave) + r"[-_.]", nombre):
            candidatos.append(nombre)
    if not candidatos:
        return None
    candidatos.sort(key=lambda n: os.path.getmtime(os.path.join(VIDEO, n)), reverse=True)
    return candidatos[0]


def existe(rel):
    return os.path.isfile(os.path.join(HERE, rel.replace("/", os.sep)))


def main():
    lineas = []
    resumen = []
    for clave in CLAVES:
        cid = "c" + clave
        take = mejor_take(clave)
        poster = POSTERS.get(clave)
        placa = PLACAS.get(clave)

        if take:
            campos = ["video: '" + "video/" + take + "'"]
            if poster and existe(poster):
                campos.append("poster: '" + poster + "'")
            resumen.append("%-5s video/%s" % (cid, take))
        elif placa and existe(placa[0]):
            campos = ["page:  '" + placa[0] + "'", "tag: '" + placa[1] + "'"]
            resumen.append("%-5s %s" % (cid, placa[0]))
        else:
            resumen.append("%-5s (sin material)" % cid)
            continue

        lineas.append("\t\t%-5s { %s }," % (cid + ":", ", ".join(campos)))

    if lineas:
        lineas[-1] = lineas[-1].rstrip(",")

    bloque = "\tconst MEDIA = {\n" + "\n".join(lineas) + "\n\t};"

    s = io.open(HTML, encoding="utf-8").read()
    nuevo, n = re.subn(r"\tconst MEDIA = \{.*?\n\t\};", lambda _: bloque, s,
                       count=1, flags=re.S)
    if n != 1:
        raise SystemExit("No encontré el bloque MEDIA en " + HTML)
    io.open(HTML, "w", encoding="utf-8", newline="\n").write(nuevo)

    print("\n".join(resumen))
    print("\nMEDIA actualizado en timeline-demo.html. Recargá con Ctrl+F5.")


if __name__ == "__main__":
    main()
