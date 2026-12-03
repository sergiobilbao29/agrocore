# -*- coding: utf-8 -*-
"""Instructivo: Carga de Ticket (menú Comercial, empresas de Fábrica).
Ingreso de insumos/granos, Egreso de productos y Canje en una sola carga.
  - Instructivo-Carga-de-Ticket.pdf
"""
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph,
                                Table, TableStyle, ListFlowable, ListItem)

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTDIR = os.path.join(BASE, "Instructivos")
LOGO = os.path.join(BASE, "..", "web", "img", "logo-full-256.png")

G900 = colors.HexColor("#14532d"); G700 = colors.HexColor("#15803d")
G600 = colors.HexColor("#16a34a"); G100 = colors.HexColor("#dcfce7")
AMBER_BG = colors.HexColor("#fef3c7"); AMBER_BD = colors.HexColor("#f59e0b"); AMBER_TX = colors.HexColor("#92400e")
BLUE_BG = colors.HexColor("#e0f2fe"); BLUE_BD = colors.HexColor("#38bdf8"); BLUE_TX = colors.HexColor("#075985")
SLATE = colors.HexColor("#475569")

styles = getSampleStyleSheet()
def S(name, **kw): return ParagraphStyle(name, parent=styles["Normal"], **kw)
st_title = S("t", fontName="Helvetica-Bold", fontSize=20, textColor=G900, spaceAfter=2, leading=24)
st_sub   = S("s", fontName="Helvetica", fontSize=11, textColor=SLATE, spaceAfter=10, leading=15)
st_intro = S("i", fontName="Helvetica", fontSize=10.5, textColor=colors.HexColor("#1f2937"), leading=16, spaceAfter=6)
st_h2    = S("h2", fontName="Helvetica-Bold", fontSize=13, textColor=G700, spaceBefore=12, spaceAfter=6, leading=17)
st_h3    = S("h3", fontName="Helvetica-Bold", fontSize=11.5, textColor=G900, spaceBefore=8, spaceAfter=3, leading=15)
st_step  = S("step", fontName="Helvetica", fontSize=10.5, textColor=colors.HexColor("#111827"), leading=16)
st_faq_q = S("faqq", fontName="Helvetica-Bold", fontSize=10.5, textColor=G900, leading=15, spaceBefore=6)
st_faq_a = S("faqa", fontName="Helvetica", fontSize=10.5, textColor=colors.HexColor("#1f2937"), leading=15)

KIND = {"g": (G100, G600, G900), "a": (AMBER_BG, AMBER_BD, AMBER_TX), "b": (BLUE_BG, BLUE_BD, BLUE_TX)}

def callout(text, kind="g"):
    bg, bd, tx = KIND[kind]
    p = Paragraph(text, S("c", fontName="Helvetica", fontSize=10, leading=15, textColor=tx))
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
        bulletType="bullet", bulletChar="•", bulletColor=G600, leftIndent=16,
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
    canvas.drawString(15*mm, 10*mm, "AgroCore - El corazón del negocio agrícola")
    canvas.drawRightString(w-15*mm, 10*mm, "Página %d" % doc.page)
    canvas.restoreState()

def build(filename, title, subtitle, blocks):
    out = os.path.join(OUTDIR, filename)
    doc = BaseDocTemplate(out, pagesize=A4, leftMargin=15*mm, rightMargin=15*mm, topMargin=30*mm, bottomMargin=20*mm)
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id='f')
    doc.addPageTemplates([PageTemplate(id='main', frames=[frame], onPage=header_footer)])
    E = [Paragraph(title, st_title), Paragraph(subtitle, st_sub)]
    for kind, val in blocks:
        if kind == "intro":   E.append(Paragraph(val, st_intro))
        elif kind == "h2":    E.append(Paragraph(val, st_h2))
        elif kind == "h3":    E.append(Paragraph(val, st_h3))
        elif kind == "steps": E.append(steps(val))
        elif kind == "bullets": E.append(bullets(val))
        elif kind == "call":  E.append(callout(val[0], val[1]))
        elif kind == "faq":
            E.append(Paragraph("Preguntas frecuentes", st_h2))
            for q, a in val:
                E.append(Paragraph(q, st_faq_q)); E.append(Paragraph(a, st_faq_a))
    doc.build(E)
    print("PDF generado:", out)

# ============================================================
# CARGA DE TICKET (menú Comercial, empresas de Fábrica)
# ============================================================
build("Instructivo-Carga-de-Ticket.pdf",
  "Carga de Ticket",
  "Ingreso de insumos/granos, egreso de productos y canje — en una sola carga (empresas de Fábrica)",
  [
    ("intro", "La pantalla <b>Carga de ticket</b> sirve para registrar de <b>una sola vez</b> lo que entra y sale de la planta, "
              "sin ir módulo por módulo. En la misma carga elegís el tipo (<b>Ingreso</b>, <b>Egreso</b> o <b>Canje</b>), "
              "el <b>cliente/proveedor</b> (va directo a su cuenta), el <b>producto</b> (mueve stock), la <b>pesada</b> y la "
              "<b>calidad</b> del grano, y cómo se paga. Está en <b>Comercial &rarr; Carga de ticket</b> (solo en empresas de Fábrica)."),
    ("call", ("Cada ticket hace solo tres cosas: <b>mueve el stock</b>, impacta en la <b>cuenta del contacto</b> y, si se paga en el "
              "momento, registra el <b>cobro/pago</b>. No hace falta cargar nada por separado.", "g")),

    ("h2", "Cargar un ticket paso a paso"),
    ("steps", [
        "Entrá a <b>Comercial &rarr; Carga de ticket</b> y tocá <b>Nuevo ticket</b>.",
        "Arriba elegí el <b>tipo</b>: <b>Ingreso</b> (entra insumo/grano de un <b>proveedor</b>), <b>Egreso</b> (sale un producto a un "
        "<b>cliente</b>) o <b>Canje</b>.",
        "Poné la <b>Fecha</b> y el <b>N° de ticket</b> (el del comprobante de balanza).",
        "Elegí el <b>cliente o proveedor</b> de la lista (si no está, escribí el nombre; para dejar saldo “a cuenta” conviene "
        "que esté cargado como contacto).",
        "Elegí el <b>producto</b> (soja, maíz, carbonato, expeller, aceite…) y el <b>depósito</b> donde entra/sale el stock.",
        "Cargá la <b>pesada</b>: <b>Bruto</b> y <b>Tara</b> (el <b>Neto</b> se calcula solo = bruto − tara; lo podés ajustar), y si "
        "corresponde un <b>% de merma</b>. Abajo se muestra el <b>Neto final</b> en kilos (lo que mueve stock y cuenta).",
        "Si es grano, abrí <b>Calidad de granos</b> y cargá lo que tengas: <b>humedad, mat. extraña, tierra, granos dañados/"
        "negros/verdes, amohosados, olor</b>. Es opcional pero queda guardado.",
        "Elegí la <b>Condición de pago</b> (ver abajo) y, si es contado, el <b>método</b> (efectivo, cheque o transferencia).",
        "Tocá <b>Guardar ticket</b>. Listo: queda en la lista y ya impactó el stock y la cuenta del contacto.",
    ]),

    ("h2", "La condición de pago (qué pasa con la plata)"),
    ("bullets", [
        "<b>A cuenta (queda en kg):</b> no se paga en el momento; el saldo queda <b>en kilos de grano</b> en la cuenta del contacto, "
        "para liquidar o canjear después. (Necesita un contacto cargado.)",
        "<b>Contado:</b> se paga/cobra ahora. Elegís <b>efectivo</b> (va a la caja), <b>cheque</b> (queda en cartera) o "
        "<b>transferencia</b> (a una cuenta bancaria). Podés cargar la <b>cotización</b> ($/tn), el <b>descuento</b> y el <b>monto</b> "
        "(se calcula solo y lo podés ajustar).",
        "<b>15 / 30 días:</b> queda como <b>deuda en pesos</b> con <b>vencimiento</b> (aparece en la Agenda y en Flujo de fondos).",
    ]),

    ("h2", "Canje"),
    ("intro", "En <b>Canje</b> el contacto deja grano y se lleva un producto (expeller, aceite…). Además del grano que recibe, "
              "cargás el <b>producto que entrega la planta</b>, el <b>% / paridad</b> y los <b>kilos a entregar</b>. Si el mismo día "
              "<b>entrega y retira</b>, podés poner los <b>dos N° de ticket</b> (entrega y retiro) en la misma operación."),

    ("h2", "Desde la Ficha del Cliente/Proveedor"),
    ("bullets", [
        "En <b>Comercial &rarr; Ficha Cliente/Proveedor</b>, con un contacto abierto, el botón <b>Cargar ticket</b> abre el "
        "formulario ya con ese contacto puesto.",
        "Más abajo, la ficha muestra <b>Tickets de este contacto</b> con todo lo que cargó (fecha, tipo, N°, producto, neto y "
        "condición).",
        "Los movimientos de cada ticket (en <b>pesos</b> y en <b>kilos</b>) también se ven en la misma ficha.",
    ]),
    ("call", ("La pantalla <b>Carga de ticket</b> es para la carga rápida (llegó el camión, cargás sin buscar primero el "
              "contacto) y para ver <b>todos</b> los tickets de la planta. La <b>Ficha</b> es para ver y cargar lo de <b>un</b> contacto.", "b")),

    ("faq", [
        ("¿Por qué no me aparece “Carga de ticket” en el menú?",
         "Es una pantalla de <b>empresas de Fábrica</b>. En empresas comunes no se muestra."),
        ("Cargué un ticket mal, ¿cómo lo saco?",
         "Desde la lista, el botón de la <b>papelera</b> (última columna) borra el ticket y <b>revierte</b> el stock y la cuenta "
         "corriente que había generado."),
        ("¿La “calidad” es obligatoria?",
         "No. Cargá lo que tengas; si no ponés nada, el ticket igual se guarda."),
        ("Puse “a cuenta” pero no me deja sin elegir contacto.",
         "El saldo en kilos necesita un <b>cliente/proveedor registrado</b> (la cuenta corriente va contra ese contacto). Elegílo de la "
         "lista o cargálo primero en Clientes/Proveedores."),
    ]),
  ])
