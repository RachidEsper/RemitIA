# -*- coding: utf-8 -*-
"""Genera las imagenes clave del b-roll con Gemini (gemini-2.5-flash-image).

Uso:  python gen-imagen.py b02c          un clip
      python gen-imagen.py b02c b03a     varios
      python gen-imagen.py --lista       ver los disponibles

Cada imagen es el primer frame de su clip. Despues se anima con veo-clip.py.
Lee GEMINI_API_KEY del .env en la raiz del repo. Deja los .png en _plans/demo/img/.
"""
import base64, json, os, sys, urllib.error, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
IMGDIR = os.path.join(HERE, "img")

# Bloques fijos: se pegan en todo prompt donde correspondan.
ESTILO = (
    "Warm documentary film look: early-morning golden light, handheld camera framing, shallow depth "
    "of field, natural muted colors, subtle film grain. Photorealistic cinematic still, 16:9. The "
    "image fills the entire frame edge to edge: no black bars, no letterboxing, no borders. No "
    "readable text anywhere, no logos, no screens, no phones."
)
ESTILO_TARDE = (
    "Warm documentary film look: flat mid-morning daylight with short shadows, handheld camera "
    "framing, shallow depth of field, natural muted colors, subtle film grain. Photorealistic "
    "cinematic still, 16:9. The image fills the entire frame edge to edge: no black bars, no "
    "letterboxing, no borders. No readable text anywhere, no logos, no screens, no phones."
)
JORGE = (
    "a heavyset man around 60 years old, short gray hair, thick gray mustache, tanned skin, wearing "
    "a dark blue work apron over a rolled-up plaid shirt, a pencil tucked behind his ear"
)

CLIPS = {
    # Beat 02 (0:15-0:33): "si esta, tiene que abandonar otra tarea para ayudarlo".
    # De espaldas y tres cuartos: cumple el gate de no volver a una persona "el experto" de la historia.
    "b02c": dict(
        img="07-jorge-deja-tarea.png",
        ref="03-jorge-cuenta.png",
        prompt=(
            "Using the exact same man from the reference image - same build, same short gray hair, same "
            "THICK GRAY MUSTACHE clearly visible, same dark blue apron over a rolled-up plaid shirt - show "
            "him in the narrow sales floor of a small neighborhood hardware store, seen in a three-quarter "
            "rear view from behind and to the side. He was restocking a shelf: one hand still rests on an "
            "unopened cardboard box half pushed into the shelf beside him. He has ALREADY STOPPED and "
            "TURNED HIS HEAD sharply over his shoulder, looking away from the shelf and toward an open "
            "doorway at the far end of the aisle where warm light spills out of the stockroom. His face is "
            "seen in profile from behind, partially lit, the gray mustache visible in silhouette against "
            "the light. His expression is patient resignation at being interrupted. His weight is already "
            "shifting toward the doorway, shoulders dropped. No other person is visible in the frame. "
            "Medium-wide shot down the aisle. "
            + ESTILO
        ),
    ),
    # Beat 03 (0:33-0:48): "el camion ya se fue, la evidencia se perdio".
    "b03a": dict(
        img="08-camion-ya-se-fue.png",
        prompt=(
            "A quiet South American neighborhood street outside a modest corner store, empty of people. "
            "Low painted plaster walls, security bars on the windows, overhead power cables strung across "
            "the street, a narrow cracked sidewalk, no lawns. A small white delivery box truck is already "
            "far down the road, seen from its REAR with the closed back doors facing the camera, small in "
            "the frame and clearly leaving. On the sidewalk in the foreground, a few sealed cardboard "
            "boxes sit alone next to the open shop doorway, nobody attending them. The scene reads as time "
            "having passed: the light is higher and flatter than at sunrise, the shadows are short. Nobody "
            "is in the frame. Wide shot from the sidewalk. "
            + ESTILO_TARDE
        ),
    ),
    # Beat 03: la evidencia que quedo, sin producto identificable.
    "b03c": dict(
        img="09-evidencia-incompleta.png",
        prompt=(
            "Real photograph, shot on a full-frame camera with a 50mm lens - not a render, not CGI, not an "
            "illustration. Close-up inside a cramped store stockroom: one cardboard box sits open on the "
            "worn concrete floor, its flaps folded back, and the inside holds only crumpled packing paper "
            "- no product of any kind is visible inside. A creased paper delivery note rests ON TOP of one "
            "folded flap of the box, steeply angled away from the camera so its surface catches no light "
            "and no text is ever readable. Next to the open box, a short stack of sealed boxes, and beside "
            "them a bare patch of empty floor where more boxes should have been. No hands and no person in "
            "the frame. Warm light from a single hanging bulb, real dust in the air, natural photographic "
            "noise and imperfect surfaces. "
            + ESTILO
        ),
    ),
}

MODELOS = ["gemini-2.5-flash-image", "gemini-2.5-flash-image-preview"]


def leer_key():
    ruta = os.path.join(ROOT, ".env")
    for linea in open(ruta, encoding="utf-8"):
        if linea.startswith("GEMINI_API_KEY="):
            return linea.split("=", 1)[1].strip().strip('"').strip("'")
    sys.exit("No encontre GEMINI_API_KEY en " + ruta)


def generar(nombre, c, key):
    partes = []
    if c.get("ref"):
        ref = os.path.join(IMGDIR, c["ref"])
        if not os.path.exists(ref):
            sys.exit("Falta la imagen de referencia: " + c["ref"])
        partes.append({"inline_data": {
            "mime_type": "image/png",
            "data": base64.b64encode(open(ref, "rb").read()).decode(),
        }})
    partes.append({"text": c["prompt"]})

    body = json.dumps({
        "contents": [{"parts": partes}],
        "generationConfig": {"imageConfig": {"aspectRatio": "16:9"}},
    }).encode()

    ultimo = ""
    for modelo in MODELOS:
        url = "https://generativelanguage.googleapis.com/v1beta/models/" + modelo + ":generateContent"
        req = urllib.request.Request(url, data=body, headers={
            "x-goog-api-key": key, "Content-Type": "application/json"})
        try:
            r = json.load(urllib.request.urlopen(req, timeout=180))
        except urllib.error.HTTPError as e:
            ultimo = modelo + " -> HTTP " + str(e.code) + ": " + e.read().decode()[:300]
            continue
        datos = None
        for p in r.get("candidates", [{}])[0].get("content", {}).get("parts", []):
            datos = (p.get("inlineData") or p.get("inline_data") or {}).get("data")
            if datos:
                break
        if not datos:
            ultimo = modelo + " -> respuesta sin imagen"
            continue
        destino = os.path.join(IMGDIR, c["img"])
        open(destino, "wb").write(base64.b64decode(datos))
        return c["img"] + " OK (" + modelo + ", " + str(len(datos) * 3 // 4096) + " KB)"
    sys.exit(nombre + " FALLO: " + ultimo)


def main():
    args = sys.argv[1:]
    if not args or "--lista" in args:
        for n, c in CLIPS.items():
            ref = " ref:" + c["ref"] if c.get("ref") else ""
            print("  " + n.ljust(6) + c["img"].ljust(30) + ref)
        return
    key = leer_key()
    for n in args:
        if n not in CLIPS:
            sys.exit("Clip desconocido: " + n + ". Opciones: " + ", ".join(CLIPS))
        print(generar(n, CLIPS[n], key))


main()
