# -*- coding: utf-8 -*-
"""Arma el video de 3:00 con lo que haya y deja huecos negros rotulados.

    python armar-video.py              premontaje completo
    python armar-video.py --plan       solo imprime la tabla y el total
    python armar-video.py --ordenar    renombra los clips al orden del corte

Estructura: los 13 beats de timeline-demo.html. Cada beat puede partirse en
varios planos; el reloj del beat es lo que manda.

Cada plano lista candidatos en orden de preferencia. Gana el primero que
exista en video/. Asi la captura real reemplaza sola a la placa de apoyo el
dia que aparece, sin tocar el script. Si no hay ninguno, queda un fondo negro
rotulado con el nombre y la duracion del hueco.

Audio: si existe D:/demo-video-edit/audio/vo/vo-NN.wav lo pega en el arranque
del beat NN. Si existe audio/musica.mp3 la mezcla de fondo.

Salida: D:/demo-video-edit/export/premontaje.mp4
"""
import glob, io, os, subprocess, sys

DEMO = os.path.dirname(os.path.abspath(__file__))
VIDEO = os.path.join(DEMO, "video")
EDICION = r"D:\demo-video-edit"
AUDIO = os.path.join(EDICION, "audio")
TRABAJO = os.path.join(EDICION, "work")
EXPORT = os.path.join(EDICION, "export")

W, H, FPS = 1920, 1080, 30
FUENTE = "C\\:/Windows/Fonts/segoeuib.ttf"

# beat, duracion (s), [planos]
# plano = (duracion, rotulo del hueco, [candidatos en video/clip-<x>.mp4])
BEATS = [
    (1, 15, [(15, "PLACA IMPACTO", ["impacto"])]),
    (2, 18, [(6, "B-ROLL 02a · DEPENDE DE UNA PERSONA", ["b02a", "01b"]),
             (6, "B-ROLL 02b · EL VETERANO CUENTA", ["b02b", "02"]),
             (6, "B-ROLL 02c · EL NUEVO SE DETIENE", ["b02c", "02b"])]),
    (3, 15, [(5, "B-ROLL 03a · LA DUDA DEMORA", ["b03a"]),
             (5, "B-ROLL 03b · PAPELES", ["b03b", "03"]),
             (5, "B-ROLL 03c · EL CAMION YA SE FUE", ["b03c", "15"])]),
    (4, 12, [(12, "PLACA TITULO", ["titulo"])]),
    (5, 14, [(14, "CAPTURA · QVAC READY SIN INTERNET", ["ready-offline"])]),
    (6, 16, [(16, "CAPTURA · FOTO DEL REMITO Y OCR", ["foto-remito", "ocr-evidencia"])]),
    (7, 16, [(8, "CAPTURA · SKU RESUELTO SOLO", ["match-directo"]),
             (8, "PLACA MAPEO", ["mapeo"])]),
    (8, 14, [(14, "CAPTURA · LA DUDA EXPLICITA", ["duda-explicita"])]),
    (9, 11, [(11, "CAPTURA · ALTA HUMANA DE SKU", ["alta-humana"])]),
    (10, 16, [(8, "CAPTURA · CONTEO POR EVENTOS", ["conteo"]),
              (8, "PLACA FLUJO", ["flujo"])]),
    (11, 13, [(13, "CAPTURA · FALTAN 2", ["faltante", "impacto"])]),
    (12, 12, [(12, "CAPTURA · BORRADOR DEL RECLAMO", ["reclamo-grounded"])]),
    (13, 8, [(8, "PLACA FINAL", ["final"])]),
]


def correr(args):
    r = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if r.returncode != 0:
        sys.stdout.write(r.stdout.decode("utf-8", "replace")[-3000:])
        raise SystemExit("Fallo ffmpeg")


def buscar(candidatos):
    """El primer candidato que exista en video/, o None.

    Acepta cualquier prefijo antes de la clave: clip-titulo.mp4 y
    08-titulo.mp4 son el mismo clip. Asi el numero de orden es cosmetico
    y no rompe la cascada de candidatos.
    """
    for clave in candidatos:
        rutas = sorted(glob.glob(os.path.join(VIDEO, "*-%s.mp4" % clave)))
        if rutas:
            return clave, rutas[0]
    return None, None


def ordenar():
    """Renombra cada clip a <posicion>-<clave>.mp4 y escribe video/orden.txt.

    La posicion sale de BEATS, asi que el orden en el explorador es el orden
    del corte. Un clip que se repite conserva el numero de su primera
    aparicion. Los huecos ocupan numero igual: el salto se ve en orden.txt.
    """
    posicion, lineas, hechos, colocadas = 0, [], [], {}
    for beat, _, ps in BEATS:
        for dur, rotulo, candidatos in ps:
            posicion += 1
            clave, origen = buscar(candidatos)
            if not origen:
                lineas.append("%02d  beat %-2d  %2ds  %-22s %s"
                              % (posicion, beat, dur, "-- POR FILMAR --", rotulo))
                continue
            if clave in colocadas:
                lineas.append("%02d  beat %-2d  %2ds  %-22s %s  (repite %02d)"
                              % (posicion, beat, dur, colocadas[clave], rotulo,
                                 int(colocadas[clave][:2])))
                continue
            destino = os.path.join(VIDEO, "%02d-%s.mp4" % (posicion, clave))
            if os.path.normcase(origen) != os.path.normcase(destino):
                if os.path.exists(destino):
                    os.remove(destino)
                os.replace(origen, destino)
                hechos.append((os.path.basename(origen), os.path.basename(destino)))
            colocadas[clave] = os.path.basename(destino)
            lineas.append("%02d  beat %-2d  %2ds  %-22s %s"
                          % (posicion, beat, dur, os.path.basename(destino), rotulo))

    sueltos = [os.path.basename(r) for r in sorted(glob.glob(os.path.join(VIDEO, "*.mp4")))
               if os.path.basename(r) not in colocadas.values()]

    cabeza = ["Orden de los clips en el corte de 3:00.",
              "Generado por armar-video.py --ordenar. No editar a mano.", ""]
    if sueltos:
        lineas = lineas + ["", "Fuera del corte: " + ", ".join(sueltos)]
    guia = os.path.join(VIDEO, "orden.txt")
    with io.open(guia, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(cabeza + lineas) + "\n")

    for a, b in hechos:
        print("  %-22s ->  %s" % (a, b))
    print("")
    print("%d renombrados. Orden completo en video/orden.txt" % len(hechos))
    if sueltos:
        print("Fuera del corte: %s" % ", ".join(sueltos))


def escapar(texto):
    return texto.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")


def normalizar(origen, destino, dur):
    """Escala, recorta a dur y agrega audio mudo. Si el clip es corto, congela el final."""
    filtro = (
        "scale=%d:%d:force_original_aspect_ratio=decrease,"
        "pad=%d:%d:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=%d,"
        "tpad=stop_mode=clone:stop_duration=30,trim=duration=%s,setpts=PTS-STARTPTS"
        % (W, H, W, H, FPS, dur)
    )
    correr(["ffmpeg", "-y", "-i", origen,
            "-f", "lavfi", "-t", str(dur), "-i", "anullsrc=r=48000:cl=stereo",
            "-filter_complex", "[0:v]%s[v]" % filtro,
            "-map", "[v]", "-map", "1:a",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-t", str(dur), destino])


def hueco(destino, dur, rotulo):
    """Fondo negro con el nombre del plano y una barra que avanza."""
    txt = escapar(rotulo)
    filtro = (
        "drawbox=x=0:y=0:w=%d:h=%d:color=0x0b1628:t=fill,"
        "drawtext=fontfile='%s':text='%s':fontcolor=0x2dd4e8:fontsize=52:"
        "x=(w-text_w)/2:y=(h-text_h)/2-40,"
        "drawtext=fontfile='%s':text='PENDIENTE DE FILMAR · %ss':fontcolor=0x61758a:"
        "fontsize=30:x=(w-text_w)/2:y=(h-text_h)/2+60,"
        "drawbox=x=0:y=h-8:w='iw*t/%d':h=8:color=0x2dd4e8:t=fill"
        % (W, H, FUENTE, txt, FUENTE, dur, dur)
    )
    correr(["ffmpeg", "-y",
            "-f", "lavfi", "-t", str(dur), "-i", "color=c=black:s=%dx%d:r=%d" % (W, H, FPS),
            "-f", "lavfi", "-t", str(dur), "-i", "anullsrc=r=48000:cl=stereo",
            "-filter_complex", "[0:v]%s[v]" % filtro,
            "-map", "[v]", "-map", "1:a",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-t", str(dur), destino])


def mezclar_audio(mudo, salida, marcas, total):
    """Pega cada vo-NN.wav en el arranque de su beat y suma la musica."""
    vo = os.path.join(AUDIO, "vo")
    pistas, filtros, etiquetas = [], [], []
    for beat, inicio in marcas:
        ruta = os.path.join(vo, "vo-%02d.wav" % beat)
        if not os.path.exists(ruta):
            continue
        i = len(pistas) + 1
        pistas += ["-i", ruta]
        filtros.append("[%d:a]adelay=%d|%d[a%d]" % (i, int(inicio * 1000), int(inicio * 1000), i))
        etiquetas.append("[a%d]" % i)

    musica = os.path.join(AUDIO, "musica.mp3")
    if os.path.exists(musica):
        i = len(pistas) + 1
        pistas += ["-i", musica]
        filtros.append("[%d:a]volume=0.18,afade=t=out:st=%d:d=6[a%d]" % (i, total - 6, i))
        etiquetas.append("[a%d]" % i)

    if not etiquetas:
        os.replace(mudo, salida)
        print("Sin voz ni musica todavia: el corte queda mudo.")
        return

    filtros.append("[0:a]volume=0[base]")
    cadena = ";".join(filtros) + ";[base]" + "".join(etiquetas) + \
             "amix=inputs=%d:normalize=0:duration=first[out]" % (len(etiquetas) + 1)
    correr(["ffmpeg", "-y", "-i", mudo] + pistas +
           ["-filter_complex", cadena, "-map", "0:v", "-map", "[out]",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", salida])
    print("Voz: %d bloques. Musica: %s." % (
        len([1 for b, _ in marcas if os.path.exists(os.path.join(vo, "vo-%02d.wav" % b))]),
        "si" if os.path.exists(musica) else "no"))


def main():
    if "--ordenar" in sys.argv:
        ordenar()
        return

    total = sum(d for _, d, _ in BEATS)
    planos = [p for _, _, ps in BEATS for p in ps]
    faltan = [r for d, r, c in planos if not buscar(c)[1]]
    print("Beats: %d   Planos: %d   Total: %d s (%d:%02d)"
          % (len(BEATS), len(planos), total, total // 60, total % 60))
    print("Listos: %d   Huecos: %d" % (len(planos) - len(faltan), len(faltan)))
    for r in faltan:
        print("   falta  %s" % r)

    for beat, dur, ps in BEATS:
        if sum(d for d, _, _ in ps) != dur:
            raise SystemExit("El beat %d no cierra: %d s de planos contra %d s"
                             % (beat, sum(d for d, _, _ in ps), dur))
    if "--plan" in sys.argv:
        return

    for d in (TRABAJO, EXPORT):
        os.makedirs(d, exist_ok=True)

    marcas, reloj, lista, n = [], 0.0, [], 0
    for beat, _, ps in BEATS:
        marcas.append((beat, reloj))
        for dur, rotulo, candidatos in ps:
            clave, origen = buscar(candidatos)
            destino = os.path.join(TRABAJO, "%02d-%s.mp4" % (n, clave or "hueco"))
            if origen:
                normalizar(origen, destino, dur)
            else:
                hueco(destino, dur, rotulo)
            lista.append(destino)
            reloj += dur
            n += 1
            print("  %5.1fs  beat %-2d  %s" % (reloj, beat, clave or "HUECO: " + rotulo))

    guia = os.path.join(TRABAJO, "lista.txt")
    with open(guia, "w", encoding="utf-8") as f:
        for r in lista:
            f.write("file '%s'\n" % r.replace("\\", "/"))

    mudo = os.path.join(TRABAJO, "mudo.mp4")
    correr(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", guia, "-c", "copy", mudo])

    salida = os.path.join(EXPORT, "premontaje.mp4")
    mezclar_audio(mudo, salida, marcas, total)
    print("\n-> %s" % salida)


main()
