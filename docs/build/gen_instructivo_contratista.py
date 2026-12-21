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
        "Si la tarifa te cierra, toca <b>Usar de precio de referencia</b>: queda guardada en el <b>catalogo de labores</b> y aparece sola cuando cargas un servicio o en Sociedades.",
    ]))
    E.append(callout("La tarifa que da es <b>sin IVA</b>. El punto de equilibrio te dice el minimo de trabajo que "
                     "justifica subir la maquina al carreton.", BLUE_BG, BLUE_BD, BLUE_TX))

    # 2. Gasoil y horas
    E.append(Paragraph("2. Control de gasoil y horas", st_h2))
    E.append(Paragraph("Para ver si una maquina esta gastando de mas o rindiendo de menos, trabajo por trabajo. "
                       "Usa tus maquinas, clientes y campos reales del sistema.", st_intro))
    E.append(Paragraph("Primero (una sola vez): el consumo esperado", st_h3))
    E.append(steps([
        "Abri <b>Gasoil y horas</b> y toca <b>Consumos esperados</b>. Para cada maquina de Activos poné el <b>gasoil por hectarea</b> y las <b>hectareas por hora</b> que esperas (de referencia: cosechadora 10,6 L/ha y 4 ha/h; sembradora 6 y 6; pulverizadora 1 y 30; picadora 30 y 2; rotoenfardadora 1,2 y 25). Se guardan en la ficha de la maquina.",
    ]))
    E.append(Paragraph("Despues: cada trabajo", st_h3))
    E.append(steps([
        "Toca <b>+ Nuevo trabajo</b> y elegi la <b>maquina</b> (de Activos y maquinaria), el <b>cliente</b> y el <b>campo/lote</b> del sistema.",
        "Carga las <b>hectareas</b> hechas, las <b>horas de motor</b> y los <b>litros</b> de gasoil cargados.",
        "Si queres, marca <b>Descontar el gasoil del stock</b> y elegi el articulo (combustible) y el deposito: esos litros salen del stock. Y poné el <b>horimetro al terminar</b> para actualizar las horas de la maquina.",
        "El sistema calcula solo los <b>litros/ha</b> y las <b>ha/hora</b> y los compara con lo esperado: si se va, lo marca en <b>rojo</b>.",
        "Abajo ves los totales y con <b>PDF</b> lo imprimis o lo mandas.",
    ]))
    E.append(callout("Un consumo en rojo suele avisar antes que el mecanico: filtro sucio, cuchillas gastadas o una picadura "
                     "en una manguera. Como el gasoil sale del stock y las horas actualizan la maquina, el resto del sistema "
                     "queda al dia solo.", GREEN_BG, GREEN_BD, GREEN_TX))

    # 3. Mantenimiento
    E.append(Paragraph("3. Plan de mantenimiento por maquina", st_h2))
    E.append(Paragraph("Para que no se te pase ningun service en plena campania. Trabaja con TUS maquinas reales "
                       "de Activos y maquinaria: no se carga nada dos veces.", st_intro))
    E.append(Paragraph("Como se usa", st_h3))
    E.append(steps([
        "Abri <b>Mantenimiento</b>. Vas a ver las maquinas que ya tenes cargadas en <b>Activos y maquinaria</b> (si no tenes ninguna, con <b>+ Maquina</b> la cargas ahi mismo).",
        "En cada maquina, toca <b>Horas</b> para poner el <b>horimetro de hoy</b> (lo que marca el tablero).",
        "Toca <b>Service</b> para registrar un mantenimiento: fecha, tipo (aceite, filtros, engrase...), la lectura de horas, taller y costo, y sobre todo <b>a los cuantas horas</b> toca el proximo.",
        "El sistema calcula solo <b>cuanto falta</b> para el proximo y pinta el estado: verde <b>Al dia</b>, amarillo <b>Proximo</b>, rojo <b>Vencido</b>.",
        "Con <b>Historial</b> ves todos los services de esa maquina. Con <b>PDF</b> sacas el plan para el taller.",
    ]))
    E.append(callout("Lo que cargues aca queda tambien en <b>Activos y maquinaria</b> y en el tablero de alertas del sistema: "
                     "es el mismo dato, visto desde el lugar del contratista.", GREEN_BG, GREEN_BD, GREEN_TX))

    # 4. Contrato y mensajes
    E.append(Paragraph("4. Contrato de labores y mensajes de cobro", st_h2))
    E.append(Paragraph("Para dejar por escrito precio, plazo, ajuste por gasoil y forma de pago, y para cobrar sin pelearte.", st_intro))
    E.append(Paragraph("Como se usa", st_h3))
    E.append(steps([
        "Abri <b>Contrato y mensajes</b>. El <b>contratista</b> ya viene con el nombre de tu empresa.",
        "Elegi el <b>cliente</b> de tu base: se completan solos su nombre, CUIT y domicilio.",
        "Escribi la <b>labor</b> (se sugiere desde el catalogo) y toca el boton <b>calculadora</b> al lado de la tarifa para traerla de la Calculadora. Completa campo, forma de pago, traslados y esperas.",
        "Toca <b>Generar contrato PDF</b>: arma el contrato de 13 clausulas con tus datos, listo para imprimir y firmar en dos ejemplares.",
        "Toca <b>Mensajes de WhatsApp</b>: seis mensajes listos. Para los de <b>cobro</b>, elegi arriba una <b>factura impaga</b> del cliente y se completan solos el N de factura, el total y la fecha. Toca <b>Copiar</b> y pegalo.",
    ]))
    E.append(callout("El contrato es un <b>modelo orientativo</b> para adaptar a tu caso. No reemplaza el consejo de tu "
                     "abogado o tu contador, sobre todo en IVA, sellos y la ley de agroquimicos de tu provincia.", BLUE_BG, BLUE_BD, BLUE_TX))

    # 5. Presupuesto / cotizacion
    E.append(Paragraph("5. Presupuesto / cotizacion rapida", st_h2))
    E.append(Paragraph("Para mandarle el presupuesto a un cliente en un minuto, por PDF o WhatsApp.", st_intro))
    E.append(Paragraph("Como se usa", st_h3))
    E.append(steps([
        "Abri <b>Presupuesto</b> y elegi el <b>cliente</b> de tu base.",
        "Carga cada <b>labor</b> (se sugiere del catalogo con su tarifa) y las <b>hectareas</b> o rollos. Podes sumar un <b>traslado</b> aparte.",
        "Abajo ves el <b>neto, el IVA y el total</b> calculados solos.",
        "Toca <b>PDF</b> para el presupuesto con tus datos y los del cliente, o <b>WhatsApp</b> para copiar el mensaje y pegarlo.",
    ]))
    E.append(callout("Las tarifas salen del catalogo de labores. Cargalas una vez (o traelas de la Calculadora con "
                     "\"Usar de precio de referencia\") y despues cada presupuesto sale solo.", BLUE_BG, BLUE_BD, BLUE_TX))

    # 6. Traslado y flete
    E.append(Paragraph("6. Traslado y flete de la maquina", st_h2))
    E.append(Paragraph("Para cobrar bien el traslado y saber si conviene mover la maquina vos o contratar un fletero.", st_intro))
    E.append(Paragraph("Como se usa", st_h3))
    E.append(steps([
        "Abri <b>Traslado y flete</b> y carga el viaje: km de ida (cargado) y de vuelta (vacio) y los dias que lleva.",
        "Carga el camion y el carreton (consumo, valor, km de vida, cubiertas/service), el chofer (jornal + cargas), la escolta, los permisos, peajes y viaticos.",
        "El sistema te da el <b>costo del traslado</b>, la <b>tarifa a cobrar</b> por viaje y por km (con tu margen), y lo compara con lo que te cobraria un <b>fletero</b>.",
        "Toca <b>PDF</b> para el detalle. Los valores de referencia los cambias por los tuyos.",
    ]))

    # 7. Recambio de maquina
    E.append(Paragraph("7. Recambio de maquina: la cambio, la arreglo o la vendo", st_h2))
    E.append(Paragraph("Para decidir con numeros antes de firmar una cosechadora o un tractor.", st_intro))
    E.append(Paragraph("Como se usa", st_h3))
    E.append(steps([
        "Abri <b>Recambio de maquina</b>. Arriba carga tus datos generales (dolar, gasoil, hectareas por anio).",
        "En las cuatro columnas carga cada opcion: <b>la arreglo y sigo</b>, <b>compro nueva</b>, <b>compro usada</b> y <b>la vendo y contrato a otro</b> (precio, lo que te dan por la tuya, financiacion, taller, residual...). Los valores van en dolares.",
        "El sistema calcula el <b>costo por hectarea a 5 anios</b> de cada opcion y te marca <b>cual conviene</b>.",
        "Destilda \"comparar\" en la opcion que no te interese. Toca <b>PDF</b> para llevarlo.",
    ]))
    E.append(callout("Son valores de referencia y un modelo para orientarte. La decision final conviene charlarla con tu "
                     "contador, sobre todo por la financiacion y los impuestos.", BLUE_BG, BLUE_BD, BLUE_TX))

    E.append(Spacer(1, 6))
    E.append(callout("<b>Todo junto:</b> saca la tarifa con la Calculadora, armas el presupuesto y lo mandas por WhatsApp, "
                     "lo dejas por escrito con el Contrato, controlas el gasoil y los services, cobras bien el traslado y "
                     "decidis el recambio de la maquina con numeros. Todo desde Servicios a terceros.", GREEN_BG, GREEN_BD, GREEN_TX))

    doc.build(E)
    print("OK ->", OUT)

if __name__ == "__main__":
    build()
