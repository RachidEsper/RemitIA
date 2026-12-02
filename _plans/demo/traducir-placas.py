# -*- coding: utf-8 -*-
"""Pasa el texto visible de las 5 placas al ingles.

    python traducir-placas.py

Todo lo que se ve en el video va en ingles. El guion de voz sigue en espanol
y se traduce aparte, justo antes de grabar.

Traduce texto de nodos, aria-label, title y el texto de los botones. No toca
SKU, codigos de remito, nombres de producto del proveedor ni marcas: QVAC,
FastAPI, R-1842, FLEX-AC-040, demo-main y ACC-DUCH-01 quedan igual.

Es idempotente: correrlo dos veces no rompe nada.
"""
import io, os, re, sys

DEMO = os.path.dirname(os.path.abspath(__file__))
PLACAS = ["placa-impacto.html", "placa-titulo.html", "placa-mapeo.html",
          "placa-flujo.html", "placa-final.html"]

# Orden importante: las frases largas primero, para que no las parta
# un reemplazo de palabra suelta.
GLOSARIO = [
    # titulos de documento
    ("RemitIA | Placa de impacto", "RemitIA | The cost of receiving"),
    ("RemitIA | Recepción guiada por IA local", "RemitIA | Guided receiving with local AI"),
    ("RemitIA | Catálogo cerrado", "RemitIA | Closed catalog"),
    ("RemitIA | Responsabilidades del flujo", "RemitIA | Who does what"),
    ("RemitIA | Escenarios y borrador", "RemitIA | Scenarios and draft"),

    # aria-label largos
    ("La persona fotografía el remito, QVAC lo interpreta localmente y la recepción queda guiada",
     "The person photographs the delivery note, QVAC interprets it locally, and receiving becomes guided"),
    ("Dos líneas del remito viajan a un catálogo cerrado; una coincide y otra requiere decisión humana",
     "Two delivery note lines travel to a closed catalog; one matches, the other needs a human decision"),
    ("QVAC entrega texto OCR y un SKU propuesto; FastAPI valida",
     "QVAC hands over OCR text and a proposed SKU; FastAPI checks it"),
    ("La diferencia calculada por FastAPI llega a la persona",
     "The difference computed by FastAPI reaches the person"),
    ("QVAC interpreta, FastAPI valida y calcula, y una persona decide",
     "QVAC interprets, FastAPI validates and computes, and a person decides"),
    ("Escenarios contractuales del remito y ejemplo explicativo de borrador",
     "Contract scenarios for the delivery note, plus an explanatory draft example"),
    ("Remito con tres cajas, una faltante, y sus consecuencias",
     "Delivery note with three boxes, one missing, and what it costs"),
    ("Remito R-1842, doce esperados y diez recibidos",
     "Delivery note R-1842: twelve expected, ten received"),
    ("Dos cajas presentes y una caja faltante", "Two boxes present, one box missing"),
    ("Fotografía, interpreta, verifica y reclama", "Photograph, interpret, verify, claim"),
    ("Recorrido del remito R-1842", "Delivery note R-1842 journey"),
    ("Ejemplo de borrador no enviado", "Example of an unsent draft"),
    ("Hechos aportados por código", "Facts provided by code"),
    ("Consecuencias", "What it costs"),
    ("Código de barras", "Barcode"),
    ("Selección humana", "Human choice"),
    ("Repetir animación", "Replay"),

    # titulares
    ("La diferencia todavía está en el depósito", "The gap is still on the floor"),
    ("Recepción guiada por IA local", "Guided receiving with local AI"),
    ("Los números nacen en código", "Numbers are born in code"),
    ("Del escenario al borrador", "From scenario to draft"),
    ("Catálogo cerrado", "Closed catalog"),
    ("Solo SKU suministrados", "Supplied SKUs only"),
    ("Placa explicativa", "Explanatory slide"),

    # barra de continuidad
    ("Documento", "Document"),
    ("Interpretar", "Interpret"),
    ("Controlar", "Verify"),
    ("Actuar", "Act"),

    # placa impacto
    ("Remito R-1842", "Delivery note R-1842"),
    ("Flexible inox 40 cm", "Stainless steel hose 40 cm"),
    ("Esperados", "Expected"),
    ("Recibidos", "Received"),
    ("Faltan 2", "2 missing"),
    ("Retrabajo", "Rework"),
    ("Reclamo", "Claim"),
    ("Pérdida", "Loss"),

    # placa titulo
    ("Notebook del depósito", "Warehouse laptop"),
    ("SKU verificado", "SKU verified"),
    ("Diferencia visible", "Difference visible"),
    ("Sin nube", "No cloud"),
    ("Fotografía", "Photograph"),
    ("Interpreta", "Interpret"),
    ("Verifica", "Verify"),
    ("Reclama", "Claim"),
    ("Guiada", "Guided"),

    # texto crudo del remito, tal como lo lee el OCR
    ("FLEX INOX 40", "SS HOSE 40"),
    ("MONOC. MES. BILB C?", "SINK MIXER BILB C?"),

    # placa mapeo
    ("Catálogo demo-main", "demo-main catalog"),
    ("Línea directa", "Direct line"),
    ("Línea ambigua", "Ambiguous line"),
    ("Match directo", "Direct match"),
    ("¿Cromado o negro?", "Chrome or black?"),
    ("Alta humana", "Human-created"),
    ("Proveedor", "Supplier"),
    ("Validado", "Validated"),
    ("Cromado", "Chrome"),
    ("Negro", "Black"),

    # placa flujo
    ("FastAPI valida + calcula", "FastAPI checks + counts"),
    ("QVAC interpreta", "QVAC interprets"),
    ("Confirmar conteo", "Confirm count"),
    ("Persona decide", "Person decides"),
    ("TEXTO OCR", "OCR TEXT"),
    ("SKU PROPUESTO", "PROPOSED SKU"),
    ("FALTAN 2", "2 MISSING"),
    ("No cuenta", "Does not count"),
    ("Esperado", "Expected"),
    ("Contado", "Counted"),

    # placa final
    ("esperábamos 12; recibimos 10.", "we expected 12; we received 10."),
    ("Revisión · borrador grounded", "Review · grounded draft"),
    ("Borrador · no enviado", "Draft · not sent"),
    ("Diferencia · borrador", "Difference · draft"),
    ("Cerrada · sin reclamo", "Closed · no claim"),
    ("Borrador proveedor", "Supplier draft"),
    ("Revisión humana", "Human review"),
    ("Código calcula", "Code computes"),
    ("QVAC redacta", "QVAC drafts"),
    ("Inesperado", "Unexpected"),
    ("Esperadas", "Expected"),
    ("Recibidas", "Received"),
    ("Sobrante", "Over"),
    ("<b>Faltante</b>", "<b>Short</b>"),
    ("<span>Faltante</span>", "<span>Missing</span>"),
    ("Exacto", "Exact"),
    ("Faltan", "Missing"),

    # sueltas que quedan al final para no partir frases
    ("Diferencia", "Difference"),
    ("Recepción", "Receiving"),
    ("Persona", "Person"),
    ("Stock", "Stock"),
]


def traducir(ruta):
    fuente = io.open(ruta, encoding="utf-8").read()
    original = fuente
    for es, en in GLOSARIO:
        fuente = fuente.replace(es, en)

    fuente = fuente.replace('<html lang="es">', '<html lang="en">')
    io.open(ruta, "w", encoding="utf-8", newline="\n").write(fuente)
    return original != fuente


def revisar(ruta):
    """Avisa si quedo texto visible con pinta de espanol."""
    fuente = io.open(ruta, encoding="utf-8").read()
    cuerpo = re.search(r"<body[^>]*>(.*?)</body>", fuente, re.S).group(1)
    visible = re.sub(r"<svg.*?</svg>", " ", cuerpo, flags=re.S)
    visible = re.sub(r"<[^>]+>", " ", visible)
    sospechosas = re.findall(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]{3,}", visible)
    marcas = {"QVAC", "FastAPI", "SKU", "OCR", "LLM", "FLEX", "INOX", "MONOC", "MES", "BILB"}
    quedan = [p for p in sospechosas
              if p not in marcas and re.search(r"[áéíóúüñÁÉÍÓÚÑ]", p)]
    return quedan


cambiadas = 0
for nombre in PLACAS:
    ruta = os.path.join(DEMO, nombre)
    toco = traducir(ruta)
    quedan = revisar(ruta)
    cambiadas += 1 if toco else 0
    estado = "traducida" if toco else "sin cambios"
    aviso = ("  <- REVISAR: " + ", ".join(sorted(set(quedan)))) if quedan else ""
    print("%-22s %s%s" % (nombre, estado, aviso))

print("\n%d de %d placas modificadas." % (cambiadas, len(PLACAS)))
if cambiadas:
    print("Ahora: cd D:/demo-video-edit/remotion && python renderizar.py")
