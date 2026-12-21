# -*- coding: utf-8 -*-
"""Instructivo: Herramientas del contratista rural (PDF, estilo AgroCore)."""
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph,
                                Spacer, Table, TableStyle, ListFlowable, ListItem)

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "Instructivos", "Instructivo-Herramientas-Contratista.pdf")
LOGO = os.path.join(BASE, "..", "web", "img", "logo-full-256.png")

G900 = colors.HexColor("#14532d"); G700 = colors.HexColor("#15803d")
G600 = colors.HexColor("#16a34a"); G100 = colors.HexColor("#dcfce7")
AMBER_BG = colors.HexColor("#fef3c7"); AMBER_BD = colors.HexColor("#f59e0b"); AMBER_TX = colors.HexColor("#92400e")
BLUE_BG = colors.HexColor("#e0f2fe"); BLUE_BD = colors.HexColor("#38bdf8"); BLUE_TX = colors.HexColor("#075985")
GREEN_BG = colors.HexColor("#dcfce7"); GREEN_BD = colors.HexColor("#16a34a"); GREEN_TX = colors.HexColor("#14532d")
SLATE = colors.HexColor("#475569")

styles = getSampleStyleSheet()
def S(name, **kw): return ParagraphStyle(name, parent=styles["Normal"], **kw)
st_title = S("t", fontName="Helvetica-Bold", fontSize=20, textColor=G900, spaceAfter=2, leading=24)
st_sub   = S("s", fontName="Helvetica", fontSize=10.5, textColor=SLATE, spaceAfter=10, leading=14)
st_intro = S("i", fontName="Helvetica", fontSize=10.5, textColor=colors.HexColor("#1f2937"), leading=15.5, spaceAfter=5)
st_h2    = S("h2", fontName="Helvetica-Bold", fontSize=14, textColor=G700, spaceBefore=12, spaceAfter=5, leading=17)
st_h3    = S("h3", fontName="Helvetica-Bold", fontSize=11, textColor=G900, spaceBefore=7, spaceAfter=3, leading=14)
st_step  = S("step", fontName="Helvetica", fontSize=10.5, textColor=colors.HexColor("#111827"), leading=15.5)

def callout(text, bg, bd, tx):
    p = Paragraph(text, S("c", fontName="Helvetica", fontSize=10, leading=14.5, textColor=tx))
    t = Table([[p]], colWidths=[165*mm])
    t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,-1),bg),("BOX",(0,0),(-1,-1),1.2,bd),
        ("LEFTPADDING",(0,0),(-1,-1),10),("RIGHTPADDING",(0,0),(-1,-1),10),
        ("TOPPADDING",(0,0),(-1,-1),8),("BOTTOMPADDING",(0,0),(-1,-1),8)]))
    return t

def steps(items):
    return ListFlowable([ListItem(Paragraph(t, st_step), value=i+1, leftIndent=6) for i,t in enumerate(items)],
        bulletType="1", bulletFontName="Helvetica-Bold", bulletColor=G600, leftIndent=16,
        bulletFontSize=10.5, spaceBefore=2, spaceAfter=2)

def bullets(items):
    return ListFlowable([ListItem(Paragraph(t, st_step), leftIndent=6) for t in items],
        bulletType="bullet", bulletChar="-", bulletColor=G600, leftIndent=16,
        bulletFontSize=10.5, spaceBefore=1, spaceAfter=1)

def header_footer(canvas, doc):
    canvas.saveState(); w, h = A4
    canvas.setFillColor(G900); canvas.rect(0, h-24*mm, w, 24*mm, fill=1, stroke=0)
    try: canvas.drawImage(LOGO, 15*mm, h-21*mm, width=16*mm, height=13.7*mm, preserveAspectRatio=True, mask='auto')
    except Exception: pass
    canvas.setFillColor(colors.white); canvas.setFont("Helvetica-Bold", 13); canvas.drawString(34*mm, h-15*mm, "AgroCore")
    canvas.setFont("Helvetica", 10); canvas.drawRightString(w-15*mm, h-15*mm, "Instructivo")
    canvas.setStrokeColor(G100); canvas.setLineWidth(0.6); canvas.line(15*mm, 15*mm, w-15*mm, 15*mm)
    canvas.setFillColor(SLATE); canvas.setFont("Helvetica", 8)
    canvas.drawString(15*mm, 10*mm, "AgroCore - El corazon del negocio agricola")
    canvas.drawRightString(w-15*mm, 10*mm, "Pagina %d" % doc.page)
    canvas.restoreState()

def build():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    doc = BaseDocTemplate(OUT, pagesize=A4, leftMargin=15*mm, rightMargin=15*mm, topMargin=30*mm, bottomMargin=20*mm)
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id='f')
    doc.addPageTemplates([PageTemplate(id='main', frames=[frame], onPage=header_footer)])
    E = []
    E.append(Paragraph("Herramientas para contratistas rurales", st_title))
    E.append(Paragraph("Cuatro herramientas dentro de Servicios a terceros: poner la tarifa, controlar el gasoil, "
                       "no olvidarte un service y dejar todo por escrito.", st_sub))
    E.append(Paragraph(
        "Entra a <b>Servicios a terceros</b> y vas a ver cuatro botones arriba a la izquierda: "
        "<b>Calculadora de tarifa</b>, <b>Gasoil y horas</b>, <b>Mantenimiento</b> y <b>Contrato y mensajes</b>. "
        "Cada una guarda tus datos en este equipo y arma un PDF para imprimir o mandar por WhatsApp.", st_intro))
    E.append(callout("<b>Importante:</b> los valores que trae cada herramienta son de referencia (listas de FACMA/UATRE y "
                     "promedios). Entra, revisa que coincidan con tu caso y cambialos. La cuenta la hace el sistema; "
                     "los numeros los ponés vos.", AMBER_BG, AMBER_BD, AMBER_TX))

    # 1. Calculadora
    E.append(Paragraph("1. Calculadora de tarifa del contratista", st_h2))
    E.append(Paragraph("Para saber cuanto cobrar por hectarea (o por rollo) sin trabajar a perdida.", st_intro))
    E.append(Paragraph("Como se usa", st_h3))
    E.append(steps([
        "Abri <b>Calculadora de tarifa</b> y elegi la labor (cosecha, siembra, pulverizacion, picado o rollos).",
        "Arriba estan los valores generales: dolar, gasoil, cargas sociales, ingresos brutos y el margen de ganancia que querés.",
        "Abajo, los datos de la maquina: valor, anios de vida, repuestos, seguro, unidades por anio, gasoil por unidad y el sueldo del personal.",
        "El sistema calcula solo el <b>costo por hectarea</b>, la <b>tarifa sugerida</b> (ya con tu margen e ingresos brutos) y la <b>ganancia</b>.",
        "Tambien te muestra el <b>punto de equilibrio</b>: cuantas hectareas necesitas para cubrir los costos fijos.",
        "Toca <b>PDF</b> para tener la lista de tarifas de todas las labores en una hoja.",
    ]))
    E.append(callout("La tarifa que da es <b>sin IVA</b>. El punto de equilibrio te dice el minimo de trabajo que "
                     "justifica subir la maquina al carreton.", BLUE_BG, BLUE_BD, BLUE_TX))

    # 2. Gasoil y horas
    E.append(Paragraph("2. Control de gasoil y horas", st_h2))
    E.append(Paragraph("Para ver si una maquina esta gastando de mas o rindiendo de menos, trabajo por trabajo.", st_intro))
    E.append(Paragraph("Como se usa", st_h3))
    E.append(steps([
        "Abri <b>Gasoil y horas</b>. En <b>Maquinas y valores esperados</b> revisa el gasoil por hectarea y las hectareas por hora que esperas de cada maquina (ya vienen cargadas; cambialas si hace falta).",
        "Toca <b>+ Fila</b> y carga el trabajo: fecha, maquina, cliente, lote, hectareas hechas, horas de motor y litros cargados.",
        "El sistema calcula solo los <b>litros por hectarea</b> (lo que gastaste) y las <b>hectareas por hora</b> (lo que rendiste).",
        "Compara cada valor con lo esperado: si gastas mucho mas o rendis mucho menos, lo marca en <b>rojo</b>.",
        "Abajo ves los totales de la temporada y con <b>PDF</b> lo imprimis o lo mandas.",
    ]))
    E.append(callout("Un consumo en rojo suele avisar antes que el mecanico: filtro sucio, cuchillas gastadas o una picadura "
                     "en una manguera. Miralo seguido.", GREEN_BG, GREEN_BD, GREEN_TX))

    # 3. Mantenimiento
    E.append(Paragraph("3. Plan de mantenimiento por maquina", st_h2))
    E.append(Paragraph("Para que no se te pase ningun service en plena campania.", st_intro))
    E.append(Paragraph("Como se usa", st_h3))
    E.append(steps([
        "Abri <b>Mantenimiento</b>. En <b>Maquinas</b> poné el <b>horimetro de hoy</b> de cada equipo (las horas que marca el tablero).",
        "Toca <b>+ Tarea</b> y carga cada service: la maquina, que es (aceite, filtros, engrase...), <b>cada cuantas horas</b> se hace y en <b>que hora fue el ultimo</b>.",
        "El sistema calcula el <b>proximo</b> service y <b>cuantas horas faltan</b>.",
        "Ordena la lista por urgencia y pinta el estado: verde <b>Al dia</b>, amarillo <b>Proximo</b>, rojo <b>Vencido</b>.",
        "Podés poner el costo estimado de cada tarea y sacar el <b>PDF</b> para el taller.",
    ]))
    E.append(callout("Cada vez que hagas un service, volve y actualiza el <b>ultimo (hs)</b> de esa tarea y el <b>horimetro</b> "
                     "de la maquina. Con eso el calculo siempre queda al dia.", AMBER_BG, AMBER_BD, AMBER_TX))

    # 4. Contrato y mensajes
    E.append(Paragraph("4. Contrato de labores y mensajes de cobro", st_h2))
    E.append(Paragraph("Para dejar por escrito precio, plazo, ajuste por gasoil y forma de pago, y para cobrar sin pelearte.", st_intro))
    E.append(Paragraph("Como se usa", st_h3))
    E.append(steps([
        "Abri <b>Contrato y mensajes</b> y completa los datos: las partes, el campo, la labor, la tarifa, la forma de pago, traslados y esperas.",
        "Toca <b>Generar contrato PDF</b>: arma un modelo de contrato de 13 clausulas con tus datos cargados, listo para imprimir y firmar en dos ejemplares.",
        "Toca <b>Mensajes de WhatsApp</b>: tenés seis mensajes listos (pasar la tarifa, cuando te piden bajar el precio, mandar la orden terminada, recordar un pago amable, recordar un pago firme y arreglar un pago a cosecha).",
        "Cada mensaje trae tus datos. Toca <b>Copiar</b> y pegalo en WhatsApp. Lo que quede con guiones, cambialo por los numeros del momento.",
    ]))
    E.append(callout("El contrato es un <b>modelo orientativo</b> para adaptar a tu caso. No reemplaza el consejo de tu "
                     "abogado o tu contador, sobre todo en IVA, sellos y la ley de agroquimicos de tu provincia.", BLUE_BG, BLUE_BD, BLUE_TX))

    E.append(Spacer(1, 6))
    E.append(callout("<b>Las cuatro juntas:</b> saca la tarifa con la Calculadora, dejala por escrito con el Contrato, "
                     "controla el gasoil mientras trabajas y no te olvides los services con el Mantenimiento. "
                     "Todo desde Servicios a terceros.", GREEN_BG, GREEN_BD, GREEN_TX))

    doc.build(E)
    print("OK ->", OUT)

if __name__ == "__main__":
    build()
