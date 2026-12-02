"""Genera un clip de b-roll con Veo 3.1 (Gemini API / Google AI Studio).

Uso:  python veo-clip.py 02            # un clip con veo-3.1-fast
      python veo-clip.py 02 --calidad  # usa veo-3.1 completo
      python veo-clip.py --lista       # ver los clips disponibles

Lee GEMINI_API_KEY de la raiz del repo (.env). Deja el .mp4 en _plans/demo/video/.
Requiere credito prepago en el proyecto de AI Studio: Veo no tiene free tier.
"""
import base64
import json
import os
import sys
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
IMGDIR = os.path.join(HERE, "img")
OUTDIR = os.path.join(HERE, "video")

ESTILO = (
    "Warm documentary look, shallow depth of field, muted natural colors, soft film grain. "
    "Continuous motion with no dramatic beginning and no dramatic ending. "
    "Audio: quiet ambient room tone only, no music, no voices, no dialogue."
)

NEG = (
    "music, singing, speech, dialogue, voiceover, narration, subtitles, captions, text overlay, "
    "readable text, logo, watermark, zoom, fast pan, whip pan, jump cut, extra person, "
    "cartoon, cgi, oversaturated, slow motion"
)

CLIPS = {
    "01": dict(
        img="01-camion-llega.png",
        dur=8,  # 1080p solo admite 8 s; el corte final recorta
        prompt=(
            "Live-action documentary footage, handheld and very subtle. Quiet establishing shot of a "
            "cobblestone street at dawn. The small white box truck is already parked and switched off in "
            "front of the shop: it stays in exactly the same position in frame for the entire shot, it "
            "never drives, never rolls, never moves forward or backward, its wheels never turn and it "
            "never leaves the frame. Nothing in the scene changes position. The only motion is atmospheric: "
            "thin morning mist drifting slowly across the empty street, fine dust floating in the low "
            "golden light, and the dawn light creeping almost imperceptibly along the wall and the closed "
            "metal shutters. The stack of cardboard boxes on the sidewalk stays exactly where it is, "
            "untouched; nothing is loaded or unloaded. No person enters the frame; the parked bicycle does "
            "not move. Camera: locked-off wide shot with a barely perceptible handheld drift. No zoom, no "
            "pan, no dolly, no cut."
        ),
        neg=(
            "moving vehicle, truck driving, truck pulling away, truck reversing, truck approaching, "
            "wheels turning, vehicle leaving the frame, empty street without the truck, moving cars, "
            "people, pedestrians, dolly, tracking shot, reframing"
        ),
    ),
    "01b": dict(
        img="02-jorge-baja-cajas.png",
        dur=8,  # 1080p solo admite 8 s; el corte final recorta
        prompt=(
            "Live-action documentary footage, handheld and very subtle. The heavy-set older man in the "
            "dark blue apron and plaid shirt lowers the cardboard box he is holding: he bends his knees, "
            "turns his torso toward the sidewalk, takes one short step and sets the box down next to the "
            "existing stack of boxes. He straightens up slowly, rolls his shoulders once and lets his arms "
            "hang, breathing out. Unhurried routine effort with real weight. He does not speak and does "
            "not address the camera. The truck stays parked with its rear door open; no other person "
            "appears. Same man, same clothes throughout. Camera: static wide shot with a barely "
            "perceptible handheld drift. No zoom, no pan, no cut."
        ),
    ),
    "02": dict(
        img="03-jorge-cuenta.png",
        dur=8,
        prompt=(
            "Live-action documentary footage, handheld and very subtle. In the dim warehouse, the "
            "heavy-set older man in the plaid shirt and blue apron reads the delivery note held in his "
            "hand, then lifts his eyes to the stacked cardboard boxes beside him, giving a small nod for "
            "each box as he counts. He takes the pencil from behind his ear, looks back down and writes "
            "one short mark on the paper, then slides the pencil back behind his ear. Concentrated, "
            "slightly tired expression; a slow blink, a small sigh. He does not speak and does not address "
            "the camera. Same man, same clothes throughout; no other person enters the frame; the boxes "
            "stay in place. The bare hanging bulb overhead sways almost imperceptibly. The writing on the "
            "paper and on the box labels stays out of focus and unreadable at all times. Camera: static "
            "medium shot with a barely perceptible handheld drift. No zoom, no pan, no cut."
        ),
    ),
    "02b": dict(
        img="04-tomas-no-entiende.png",
        dur=8,  # 1080p solo admite 8 s; el corte final recorta
        prompt=(
            "Live-action documentary footage, handheld and very subtle. In the dim warehouse, the young "
            "man in the plain grey t-shirt lowers the hand from the back of his neck, brings the sheet of "
            "paper closer with both hands, turns it over to look at the other side, tilts his head and "
            "frowns harder, then raises his hand again and scratches the back of his neck. Pure body "
            "language confusion: he does not speak, his mouth stays closed, and he does not address the "
            "camera. Same man, same clothes throughout; no other person enters the frame. The bare hanging "
            "bulb overhead sways almost imperceptibly. The handwriting on the sheet stays out of focus and "
            "unreadable at all times. Camera: static medium shot with a barely perceptible handheld drift. "
            "No zoom, no pan, no cut."
        ),
    ),
    "03": dict(
        img="05-papeles.png",
        dur=8,
        prompt=(
            "Live-action documentary footage, handheld and very subtle. Close on the wooden table: the two "
            "hands leaf slowly through the thick stack of old delivery notes. The fingers lift one sheet, "
            "let it settle to the side, lift the next, pause for a beat, go back one sheet. Slow, patient, "
            "tired rhythm, one page at a time. No face and no other body part enters the frame; the pencil "
            "lying on the table never moves. The printed and handwritten text on every sheet stays out of "
            "focus and completely unreadable at all times. Hard warm side light with soft dust in the air. "
            "Camera: static close-up with a barely perceptible handheld drift. No zoom, no pan, no cut, no "
            "rack focus."
        ),
    ),
    "15": dict(
        img="06-camion-se-va.png",
        dur=8,  # 1080p solo admite 8 s; el corte final recorta
        prompt=(
            "Live-action documentary footage, handheld and very subtle. The heavy-set older man in the "
            "plaid shirt and blue apron stands still in the open doorway. His feet stay planted on the same "
            "spot for the entire shot: he never walks, never steps, never turns his body, never turns his "
            "back to camera and never enters the building. The only movements are these: a small satisfied "
            "smile grows on his face, he turns his head a few degrees toward the white box truck driving "
            "away down the street behind him, and he shifts his weight once. He keeps facing the camera "
            "direction the whole time and keeps his chin up; he never looks down at the floor. The phone "
            "stays still in his lowered hand, held against his thigh, its screen never visible to camera "
            "and never turned on. He does not speak and does not address the camera. Same man, same clothes "
            "throughout; no other person enters the frame; the stacked boxes in the foreground stay in "
            "place. Camera: locked-off shot framed through the doorway with a barely perceptible handheld "
            "drift. The door frames stay in exactly the same position in frame. No zoom, no pan, no dolly, "
            "no tracking, no cut."
        ),
        neg=(
            "walking, stepping, taking a step, turning around, turning his back, back to camera, walking "
            "away, entering the building, leaving the frame, looking down at the floor, dolly, tracking "
            "shot, crane, camera travelling sideways, reframing"
        ),
    ),
    # --- B-roll del guion de 13 beats (paquete de Nahuel) ---
    "b02c": dict(
        img="07-jorge-deja-tarea.png",
        dur=8,
        prompt=(
            "Live-action documentary footage, handheld and very subtle. In the narrow store aisle, the "
            "older man with the gray mustache is already turned, looking back over his shoulder toward the "
            "lit doorway at the end of the aisle. He lets go of the cardboard box on the shelf: his hand "
            "slides off it and drops to his side. He breathes out once, straightens up, and begins to turn "
            "his shoulders toward the doorway, taking one short step in that direction. Unhurried, "
            "resigned, a routine interruption. He does not speak and does not address the camera; his "
            "mouth stays closed. Same man, same clothes throughout; no other person enters the frame; the "
            "products on the shelves stay in place. The labels on the shelves stay out of focus and "
            "unreadable at all times. Camera: static medium-wide shot down the aisle with a barely "
            "perceptible handheld drift. No zoom, no pan, no cut."
        ),
        neg=(
            "walking out of frame, leaving the frame, running, turning fully to camera, facing the camera, "
            "second person, dolly, tracking shot, reframing"
        ),
    ),
    "b03a": dict(
        img="08-camion-ya-se-fue.png",
        dur=8,
        prompt=(
            "Live-action documentary footage, handheld and very subtle. Empty neighborhood street. The "
            "small white box truck far down the road continues driving slowly AWAY from the camera, "
            "getting smaller, and finally disappears down the street. Everything else in the scene stays "
            "exactly in place: the two cardboard boxes on the sidewalk in the foreground never move, "
            "nobody comes out of the shop, nobody walks into the frame at any point, no other vehicle "
            "appears. The only additional motion is atmospheric: fine dust in the flat daylight and the "
            "overhead cables swaying almost imperceptibly. Camera: locked-off wide shot with a barely "
            "perceptible handheld drift. No zoom, no pan, no dolly, no cut."
        ),
        neg=(
            "truck approaching, truck reversing, truck stopping, people, pedestrians, person entering the "
            "frame, shopkeeper, boxes being picked up, moving cars, dolly, tracking shot, reframing"
        ),
    ),
    "b03c": dict(
        img="09-evidencia-incompleta.png",
        dur=8,
        prompt=(
            "Live-action documentary footage, handheld and very subtle. Nothing in the stockroom is "
            "touched and nobody appears. The open cardboard box, the sealed boxes and the empty patch of "
            "floor all stay exactly where they are. The only motion is this: the bare hanging bulb sways "
            "almost imperceptibly, shifting the shadows a few millimeters across the concrete floor; the "
            "creased delivery note resting on the box flap lifts very slightly at one corner in a faint "
            "draft and settles back; fine dust drifts slowly through the warm light. The paper stays "
            "angled away from the camera and its text stays out of focus and completely unreadable at all "
            "times. Camera: static close-up with a barely perceptible handheld drift. No zoom, no pan, no "
            "cut, no rack focus."
        ),
        neg=(
            "hands, person, arm entering the frame, box being opened, box being moved, paper being picked "
            "up, product appearing inside the box, dolly, tracking shot, reframing"
        ),
    ),
}


def leer_key():
    ruta = os.path.join(ROOT, ".env")
    for linea in open(ruta, encoding="utf-8"):
        if linea.startswith("GEMINI_API_KEY="):
            return linea.split("=", 1)[1].strip().strip('"').strip("'")
    sys.exit("No encontre GEMINI_API_KEY en " + ruta)


def pedir(url, key, body=None):
    datos = json.dumps(body).encode() if body is not None else None
    cab = {"x-goog-api-key": key}
    if datos:
        cab["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=datos, headers=cab)
    try:
        return json.load(urllib.request.urlopen(req, timeout=180))
    except urllib.error.HTTPError as e:
        cuerpo = e.read().decode()
        try:
            msg = json.loads(cuerpo)["error"]["message"]
        except Exception:
            msg = cuerpo[:500]
        sys.exit("\nHTTP " + str(e.code) + ": " + msg)


def buscar_uri(obj):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == "uri" and isinstance(v, str):
                return v
            hallado = buscar_uri(v)
            if hallado:
                return hallado
    elif isinstance(obj, list):
        for v in obj:
            hallado = buscar_uri(v)
            if hallado:
                return hallado
    return None


def main():
    args = sys.argv[1:]
    if not args or "--lista" in args:
        for nombre, c in CLIPS.items():
            print("  " + nombre.ljust(4) + " " + c["img"].ljust(26) + " " + str(c["dur"]) + "s")
        return

    clip = args[0]
    if clip not in CLIPS:
        sys.exit("Clip desconocido: " + clip + ". Opciones: " + ", ".join(CLIPS))
    modelo = "veo-3.1-generate-preview" if "--calidad" in args else "veo-3.1-fast-generate-preview"

    c = CLIPS[clip]
    key = leer_key()
    img = os.path.join(IMGDIR, c["img"])
    b64 = base64.b64encode(open(img, "rb").read()).decode()

    body = {
        "instances": [
            {
                "prompt": c["prompt"] + " " + ESTILO,
                "image": {"bytesBase64Encoded": b64, "mimeType": "image/png"},
            }
        ],
        "parameters": {
            "aspectRatio": "16:9",
            "resolution": "1080p",
            "durationSeconds": c["dur"],
            "negativePrompt": NEG + (", " + c["neg"] if c.get("neg") else ""),
        },
    }

    print("Clip " + clip + " | " + c["img"] + " | " + str(c["dur"]) + "s | " + modelo)
    base = "https://generativelanguage.googleapis.com/v1beta"
    op = pedir(base + "/models/" + modelo + ":predictLongRunning", key, body)
    nombre_op = op["name"]
    print("Operacion: " + nombre_op)

    for i in range(120):
        time.sleep(10)
        estado = pedir(base + "/" + nombre_op, key)
        if not estado.get("done"):
            print("  esperando... " + str((i + 1) * 10) + "s")
            continue
        if "error" in estado:
            sys.exit("Fallo la generacion: " + json.dumps(estado["error"]))
        uri = buscar_uri(estado.get("response", {}))
        if not uri:
            sys.exit("Sin URI de video en la respuesta:\n" + json.dumps(estado)[:1000])
        os.makedirs(OUTDIR, exist_ok=True)
        salida = os.path.join(OUTDIR, "clip-" + clip + ".mp4")
        req = urllib.request.Request(uri, headers={"x-goog-api-key": key})
        with urllib.request.urlopen(req, timeout=600) as r, open(salida, "wb") as f:
            f.write(r.read())
        print("Listo: " + salida + " (" + format(os.path.getsize(salida) / 1e6, ".1f") + " MB)")
        return

    sys.exit("Timeout: la operacion no termino en 20 minutos")


if __name__ == "__main__":
    main()
