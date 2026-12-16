# -*- coding: utf-8 -*-
"""
Gera a apresentacao "Rompimento de Abertura e Maxima do Dia" em .pptx.

Uso:
    python apresentacao/build_rompimento.py

Saida:
    apresentacao/Rompimento-Abertura-e-Maxima-do-Dia.pptx
"""

from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

# --------------------------------------------------------------------------
# Tema (mesmas cores do site TradeVault)
# --------------------------------------------------------------------------
BG = RGBColor(0x06, 0x09, 0x0F)
BG2 = RGBColor(0x0B, 0x11, 0x1B)
CARD = RGBColor(0x10, 0x18, 0x27)
CARD2 = RGBColor(0x14, 0x1D, 0x2E)
LINE = RGBColor(0x1E, 0x2A, 0x3D)
TXT = RGBColor(0xE8, 0xEE, 0xF8)
MUTED = RGBColor(0x8A, 0x97, 0xAD)
DIM = RGBColor(0x5F, 0x6B, 0x80)
GREEN = RGBColor(0x00, 0xE5, 0x8A)
RED = RGBColor(0xFF, 0x4D, 0x6D)
GOLD = RGBColor(0xFF, 0xCE, 0x4D)
BLUE = RGBColor(0x4D, 0x9B, 0xFF)

FONT = "Segoe UI"
MONO = "Consolas"

W, H = 13.333, 7.5
MX = 0.75  # margem lateral

prs = Presentation()
prs.slide_width = Inches(W)
prs.slide_height = Inches(H)
BLANK = prs.slide_layouts[6]


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------
def rect(slide, x, y, w, h, fill, line=None, radius=None, dash=None):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.shadow.inherit = False
    if fill is None:
        shp.fill.background()
    else:
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line
        shp.line.width = Pt(1)
        if dash:
            shp.line.dash_style = dash
    if radius and shape_type == MSO_SHAPE.ROUNDED_RECTANGLE:
        shp.adjustments[0] = radius
    if shp.has_text_frame:
        shp.text_frame.word_wrap = True
    return shp


def set_alpha(shape, pct):
    """pct = opacidade em % (0-100)."""
    try:
        spPr = shape.fill._xPr
        solid = spPr.find(qn("a:solidFill"))
        clr = solid[0]
        alpha = etree.SubElement(clr, qn("a:alpha"))
        alpha.set("val", str(int(pct * 1000)))
    except Exception:
        pass


def text(slide, x, y, w, h, size=16, color=TXT, bold=False, font=FONT,
         align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, spacing=1.0):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = spacing
    r = p.add_run()
    r.text = ""
    f = r.font
    f.name = font
    f.size = Pt(size)
    f.bold = bold
    f.color.rgb = color
    return tf


def add_para(tf, size=16, color=TXT, bold=False, font=FONT, align=PP_ALIGN.LEFT,
             space_before=0, space_after=0, spacing=1.12, bullet=None,
             bullet_color=None, first=False):
    p = tf.paragraphs[0] if first else tf.add_paragraph()
    p.alignment = align
    p.line_spacing = spacing
    p.space_before = Pt(space_before)
    p.space_after = Pt(space_after)
    if bullet:
        pPr = p._p.get_or_add_pPr()
        mar = Inches(0.24)
        pPr.set("marL", str(int(mar)))
        pPr.set("indent", str(-int(mar)))
        if bullet_color is not None:
            buClr = etree.SubElement(pPr, qn("a:buClr"))
            etree.SubElement(buClr, qn("a:srgbClr")).set("val", str(bullet_color))
        etree.SubElement(pPr, qn("a:buFont")).set("typeface", "Arial")
        etree.SubElement(pPr, qn("a:buChar")).set("char", bullet)
    return p


def run(p, txt, size=None, color=None, bold=None, font=None):
    r = p.add_run()
    r.text = txt
    f = r.font
    if font:
        f.name = font
    if size:
        f.size = Pt(size)
    if bold is not None:
        f.bold = bold
    if color is not None:
        f.color.rgb = color
    return r


def slide_bg(slide, color=BG):
    bg = rect(slide, 0, 0, W, H, color)
    slide.shapes._spTree.remove(bg._element)
    slide.shapes._spTree.insert(2, bg._element)


def new_slide(kicker=None, title=None, subtitle=None, page=None):
    s = prs.slides.add_slide(BLANK)
    slide_bg(s)
    # barra de acento no topo
    rect(s, 0, 0, W, 0.055, GREEN)
    if kicker:
        t = text(s, MX, 0.42, 10.5, 0.28, size=11.5, color=GREEN, bold=True, font=MONO)
        t.paragraphs[0].runs[0].text = kicker.upper()
    if title:
        t = text(s, MX, 0.74, 11.9, 0.72, size=31, color=TXT, bold=True, spacing=0.95)
        t.paragraphs[0].runs[0].text = title
        rect(s, MX, 1.5, 1.15, 0.045, GREEN)
    if subtitle:
        t = text(s, MX, 1.64, 11.9, 0.34, size=14.5, color=MUTED)
        t.paragraphs[0].runs[0].text = subtitle
    if page:
        t = text(s, 11.95, 6.98, 0.65, 0.25, size=10, color=DIM, font=MONO,
                 align=PP_ALIGN.RIGHT)
        t.paragraphs[0].runs[0].text = f"{page:02d}"
        b = text(s, MX, 6.98, 4.0, 0.25, size=9, color=DIM, font=MONO)
        b.paragraphs[0].runs[0].text = "TRADEVAULT"
    return s


def card(slide, x, y, w, h, fill=CARD, line=LINE, radius=0.04):
    return rect(slide, x, y, w, h, fill, line, radius=radius)


def tag(slide, x, y, label, color=GREEN):
    w = 0.16 + 0.082 * len(label)
    shp = rect(slide, x, y, w, 0.3, color, radius=0.5)
    set_alpha(shp, 12)
    shp.line.color.rgb = color
    shp.line.width = Pt(0.75)
    set_alpha_line(shp, 55)
    tf = shp.text_frame
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = label
    r.font.name = MONO
    r.font.size = Pt(9.5)
    r.font.bold = True
    r.font.color.rgb = color
    return shp


def set_alpha_line(shape, pct):
    try:
        ln = shape.line._get_or_add_ln()
        solid = ln.find(qn("a:solidFill"))
        clr = solid[0]
        alpha = etree.SubElement(clr, qn("a:alpha"))
        alpha.set("val", str(int(pct * 1000)))
    except Exception:
        pass


# --------------------------------------------------------------------------
# Grafico de candles
# --------------------------------------------------------------------------
def candle_chart(slide, x, y, w, h, candles, levels=(), caption=None):
    card(slide, x, y, w, h, CARD, LINE, radius=0.035)
    pl, pr, pt, pb = 0.34, 1.18, 0.55, 0.42
    px, py = x + pl, y + pt
    pw, ph = w - pl - pr, h - pt - pb

    vals = [c[2] for c in candles] + [c[1] for c in candles]
    vals += [lv[0] for lv in levels]
    lo, hi = min(vals), max(vals)
    span = (hi - lo) or 1
    lo -= span * 0.10
    hi += span * 0.10
    span = hi - lo

    def Y(p):
        return py + ph - (p - lo) / span * ph

    # grid
    for i in range(1, 5):
        gy = py + ph * i / 5
        rect(slide, px, gy, pw, 0.006, RGBColor(0x15, 0x1E, 0x2D))

    # niveis
    for price, label, color in levels:
        ly = Y(price)
        rect(slide, px, ly, pw, 0.012, color)
        lb = text(slide, px + pw + 0.12, ly - 0.1, pr - 0.16, 0.22, size=8,
                  color=color, font=MONO, bold=True)
        lb.paragraphs[0].runs[0].text = label

    n = len(candles)
    step = pw / n
    bw = min(step * 0.52, 0.24)
    for i, (o, hgh, low, c) in enumerate(candles):
        cx = px + step * (i + 0.5)
        up = c >= o
        col = GREEN if up else RED
        top, bot = Y(max(o, c)), Y(min(o, c))
        # pavio
        rect(slide, cx - 0.006, Y(hgh), 0.012, max(Y(low) - Y(hgh), 0.02), col)
        # corpo
        body_h = max(bot - top, 0.035)
        body = rect(slide, cx - bw / 2, top, bw, body_h, col, radius=0.25)
        body.line.fill.background()

    if caption:
        lb = text(slide, x + 0.3, y + h - 0.34, w - 0.6, 0.22, size=9,
                  color=DIM, font=MONO)
        lb.paragraphs[0].runs[0].text = caption


# --------------------------------------------------------------------------
# 01 - Capa
# --------------------------------------------------------------------------
s = prs.slides.add_slide(BLANK)
slide_bg(s)

rect(s, 0, 0, 0.12, H, GREEN)
rect(s, 7.18, 1.35, 0.012, 4.8, LINE)

badge = text(s, MX, 1.28, 8.0, 0.3, size=11, color=GREEN, bold=True, font=MONO)
badge.paragraphs[0].runs[0].text = "ESTRATEGIA  •  DAY TRADE  •  WIN / WDO"

t = text(s, MX, 1.78, 7.15, 2.9, size=45, color=TXT, bold=True, spacing=0.94)
p = t.paragraphs[0]
run(p, "Rompimento de\n", 45, TXT, True)
run(p, "Abertura e ", 45, TXT, True)
run(p, "Máxima", 45, GREEN, True)
run(p, "\ndo Dia", 45, TXT, True)

sub = text(s, MX, 4.62, 6.55, 0.95, size=15.5, color=MUTED, spacing=1.25)
sub.paragraphs[0].runs[0].text = (
    "Comprar ou vender? Regras objetivas para operar o rompimento "
    "com nível, stop e alvo definidos antes do mercado abrir."
)

rect(s, MX, 5.78, 4.6, 0.03, LINE)

meta = text(s, MX, 5.98, 6.6, 0.6, size=11, color=DIM, font=MONO, spacing=1.35)
meta.paragraphs[0].runs[0].text = "13 SLIDES  |  ABERTURA 9:00  |  RISCO 1% AO DIA"
p2 = add_para(meta, size=10, color=DIM, font=MONO, space_before=4)
run(p2, "Material educacional. Não é recomendação de investimento.", 10, DIM)

# painel decorativo com o rompimento
candles = [
    (100.0, 100.4, 99.6, 99.9), (99.9, 100.2, 99.5, 100.1),
    (100.1, 100.5, 99.8, 99.9), (99.9, 100.3, 99.7, 100.2),
    (100.2, 100.9, 100.1, 100.8), (100.8, 101.3, 100.6, 101.1),
    (101.1, 101.2, 100.7, 100.9), (100.9, 101.6, 100.8, 101.5),
    (101.5, 102.0, 101.3, 101.9), (101.9, 102.1, 101.6, 101.8),
    (101.8, 102.4, 101.7, 102.3), (102.3, 102.6, 102.0, 102.2),
    (102.2, 102.8, 102.1, 102.7), (102.7, 103.0, 102.4, 102.9),
]
candle_chart(s, 7.55, 1.55, 5.05, 4.35, candles,
             levels=[(100.5, "MÁX. DO RANGE", GOLD)], caption="ROMPIMENTO COM CONTINUAÇÃO")

# --------------------------------------------------------------------------
# 02 - O que e rompimento
# --------------------------------------------------------------------------
s = new_slide("CONCEITO", "O que é rompimento",
              "É o preço superando um nível que vinha sendo respeitado — e ficando lá.", page=2)

left = card(s, MX, 2.15, 7.35, 4.45)
tf = text(s, MX + 0.45, 2.42, 6.45, 3.9, size=15.5, color=TXT)
p = tf.paragraphs[0]
run(p, "Rompimento é aceitação, não pavio.", 15.5, TXT, True)
p2 = add_para(tf, size=14.5, color=MUTED, space_before=7, spacing=1.28)
run(p2, "O nível é visível para todo o mercado. Quando ele cede, as ordens "
        "stop acumuladas alimentam o movimento.", 14.5, MUTED)

items = [
    ("Nível visível", "Todo mundo vê o mesmo preço. Isso cria uma decisão coletiva.", GREEN),
    ("Fechamento fora", "Candle fechando além do nível vale mais que um pavio de 2 segundos.", GOLD),
    ("Quem rompe, manda", "Rompimento com volume define o viés do dia com mais frequência.", BLUE),
]
yy = 3.8
for ttl, desc, col in items:
    rect(s, MX + 0.45, yy + 0.07, 0.035, 0.66, col)
    t1 = text(s, MX + 0.68, yy, 6.2, 0.3, size=14, color=TXT, bold=True)
    t1.paragraphs[0].runs[0].text = ttl
    t2 = text(s, MX + 0.68, yy + 0.3, 6.2, 0.45, size=12.5, color=MUTED, spacing=1.18)
    t2.paragraphs[0].runs[0].text = desc
    yy += 0.88

right = card(s, 8.5, 2.15, 4.1, 4.45, CARD2)
tag(s, 8.82, 2.45, "ATENÇÃO", RED)
t = text(s, 8.82, 2.95, 3.45, 0.4, size=17, color=TXT, bold=True)
t.paragraphs[0].runs[0].text = "Pavio não é rompimento"
t2 = text(s, 8.82, 3.45, 3.45, 2.5, size=13, color=MUTED, spacing=1.3)
t2.paragraphs[0].runs[0].text = (
    "Preço furou e voltou para dentro do range: isso é liquidez sendo "
    "capturada, não continuação. O rompimento válido tem fechamento, "
    "volume e o nível virando suporte (ou resistência)."
)
t3 = text(s, 8.82, 5.72, 3.45, 0.5, size=12, color=GREEN, bold=True, font=MONO)
t3.paragraphs[0].runs[0].text = "REGRA: SEM FECHAMENTO, SEM TRADE."

# --------------------------------------------------------------------------
# 03 - Os tres niveis do dia
# --------------------------------------------------------------------------
s = new_slide("MAPA DO DIA", "Os três níveis que importam",
              "Toda decisão de compra ou venda nasce da relação do preço com eles.", page=3)

# diagrama
diag = card(s, MX, 2.15, 6.55, 4.4, BG2, LINE)
rect(s, 1.45, 2.72, 0.035, 3.2, LINE)
levels_diag = [
    ("MÁXIMA DO DIA", 2.95, GOLD, "compra acima"),
    ("ABERTURA", 4.35, BLUE, "viés do dia"),
    ("MÍNIMA DO DIA", 5.75, RED, "venda abaixo"),
]
for label, yv, col, note in levels_diag:
    rect(s, 1.45, yv, 4.4, 0.018, col, dash=MSO_LINE_DASH_STYLE.DASH)
    lt = text(s, 1.62, yv - 0.34, 2.9, 0.26, size=10, color=col, bold=True, font=MONO)
    lt.paragraphs[0].runs[0].text = label
    nt = text(s, 3.35, yv + 0.07, 2.35, 0.26, size=9.5, color=DIM, font=MONO,
              align=PP_ALIGN.RIGHT)
    nt.paragraphs[0].runs[0].text = note

# seta de preco (lado direito do grafico)
rect(s, 6.0, 3.05, 0.03, 2.62, GREEN)
arrow2 = s.shapes.add_shape(MSO_SHAPE.ISOSCELES_TRIANGLE, Inches(5.915), Inches(2.86),
                            Inches(0.2), Inches(0.2))
arrow2.fill.solid()
arrow2.fill.fore_color.rgb = GREEN
arrow2.line.fill.background()
arrow2.shadow.inherit = False

leg = text(s, 1.62, 6.14, 5.3, 0.3, size=9.5, color=DIM, font=MONO)
leg.paragraphs[0].runs[0].text = "PREÇO SUBINDO  →  ACIMA DA ABERTURA = COMPRADORES"

cards = [
    ("Máxima do dia (HOD)", GOLD,
     "Rompimento para cima é sinal de compra. Abaixo dela o viés é neutro: "
     "não há motivo para comprar no meio do range."),
    ("Abertura", BLUE,
     "Primeiro preço do dia. Acima da abertura, compradores no controle; "
     "abaixo, vendedores. É o divisor de águas do pregão."),
    ("Mínima do dia (LOD)", RED,
     "Rompimento para baixo é sinal de venda. Fechou abaixo, a expectativa "
     "é continuação — não é hora de procurar fundo."),
]
yy = 2.15
for ttl, col, desc in cards:
    card(s, 7.6, yy, 5.0, 1.34, CARD)
    rect(s, 7.6, yy, 0.045, 1.34, col)
    t1 = text(s, 7.92, yy + 0.19, 4.4, 0.3, size=14.5, color=TXT, bold=True)
    t1.paragraphs[0].runs[0].text = ttl
    t2 = text(s, 7.92, yy + 0.53, 4.42, 0.7, size=12, color=MUTED, spacing=1.22)
    t2.paragraphs[0].runs[0].text = desc
    yy += 1.52

# --------------------------------------------------------------------------
# 04 - Range de abertura
# --------------------------------------------------------------------------
s = new_slide("SETUP 1", "Range de abertura (ORB)",
              "Marcar a faixa dos primeiros minutos e operar apenas o fechamento fora dela.", page=4)

steps = [
    ("9:00 – 9:15", "MARCAÇÃO", "Anote a máxima e a mínima dos primeiros 15 minutos. "
                                "Essa faixa é o range. Nada de operar dentro dele."),
    ("9:15 – 10:30", "JANELA", "O rompimento com fechamento fora do range é o gatilho. "
                               "Depois das 10:30 o sinal perde qualidade."),
    ("Fim do dia", "DESCARTE", "Range muito largo (maior que o range médio dos últimos "
                               "dias) engole o stop. Ignore o setup."),
]
xx = MX
for hora, ttl, desc in steps:
    card(s, xx, 2.15, 3.86, 2.3, CARD)
    ht = text(s, xx + 0.3, 2.4, 3.3, 0.32, size=13, color=GREEN, bold=True, font=MONO)
    ht.paragraphs[0].runs[0].text = hora
    t1 = text(s, xx + 0.3, 2.78, 3.3, 0.3, size=13, color=TXT, bold=True)
    t1.paragraphs[0].runs[0].text = ttl
    t2 = text(s, xx + 0.3, 3.14, 3.28, 1.2, size=12, color=MUTED, spacing=1.25)
    t2.paragraphs[0].runs[0].text = desc
    xx += 4.02

band = card(s, MX, 4.78, 11.83, 1.72, CARD2)
rect(s, MX, 4.78, 0.05, 1.72, GOLD)
t = text(s, MX + 0.35, 5.0, 11.1, 0.32, size=13.5, color=GOLD, bold=True)
t.paragraphs[0].runs[0].text = "A regra que evita a maior parte das perdas:"
t2 = text(s, MX + 0.35, 5.42, 11.1, 0.85, size=14, color=TXT, spacing=1.28)
t2.paragraphs[0].runs[0].text = (
    "Se o preço está no meio do range, você não tem trade. Só existe operação "
    "no fechamento fora da faixa — e o stop vai do outro lado do range."
)

# --------------------------------------------------------------------------
# 05 - Setup de compra
# --------------------------------------------------------------------------
s = new_slide("SETUP 2", "Rompimento de alta: COMPRA",
              "Seis confirmações. Faltando uma, o trade não existe.", page=5)

items = [
    ("1", "Viés definido", "Preço acima da abertura e do fechamento anterior."),
    ("2", "Fechamento fora", "Candle fechou acima da máxima do range/do dia."),
    ("3", "Volume", "Candle de rompimento com volume acima da média."),
    ("4", "Entrada", "No fechamento do candle ou no retest do nível."),
    ("5", "Stop", "Abaixo da mínima do candle de rompimento."),
    ("6", "Alvo", "1,5× a 2× o risco. Parcial em 1× o risco."),
]
yy = 2.05
for num, ttl, desc in items:
    card(s, MX, yy, 7.35, 0.68, CARD)
    nt = text(s, MX + 0.18, yy + 0.15, 0.4, 0.35, size=15, color=GREEN,
              bold=True, font=MONO)
    nt.paragraphs[0].runs[0].text = num
    t1 = text(s, MX + 0.62, yy + 0.09, 2.0, 0.28, size=13.5, color=TXT, bold=True)
    t1.paragraphs[0].runs[0].text = ttl
    t2 = text(s, MX + 2.55, yy + 0.09, 4.55, 0.5, size=11.5, color=MUTED, spacing=1.15)
    t2.paragraphs[0].runs[0].text = desc
    yy += 0.755

candles = [
    (100.0, 100.4, 99.6, 99.9), (99.9, 100.2, 99.5, 100.1),
    (100.1, 100.5, 99.8, 99.9), (99.9, 100.3, 99.7, 100.2),
    (100.2, 100.9, 100.1, 100.8), (100.8, 101.3, 100.6, 101.1),
    (101.1, 101.2, 100.7, 100.9), (100.9, 101.6, 100.8, 101.5),
    (101.5, 102.0, 101.3, 101.9), (101.9, 102.1, 101.6, 101.8),
    (101.8, 102.4, 101.7, 102.3), (102.3, 102.6, 102.0, 102.2),
]
candle_chart(s, 8.45, 2.05, 4.15, 4.75, candles,
             levels=[(100.5, "ENTRADA", GOLD), (100.1, "STOP", RED),
                     (101.7, "ALVO 1,5×", GREEN)],
             caption="COMPRA NO FECHAMENTO ACIMA DO RANGE")

# --------------------------------------------------------------------------
# 06 - Setup de venda
# --------------------------------------------------------------------------
s = new_slide("SETUP 3", "Rompimento de baixa: VENDA",
              "O espelho da compra. Mesma disciplina, direção contrária.", page=6)

items = [
    ("1", "Viés definido", "Preço abaixo da abertura e do fechamento anterior."),
    ("2", "Fechamento fora", "Candle fechou abaixo da mínima do range/do dia."),
    ("3", "Volume", "Candle de rompimento com volume acima da média."),
    ("4", "Entrada", "No fechamento do candle ou no retest do nível."),
    ("5", "Stop", "Acima da máxima do candle de rompimento."),
    ("6", "Alvo", "1,5× a 2× o risco. Parcial em 1× o risco."),
]
yy = 2.05
for num, ttl, desc in items:
    card(s, MX, yy, 7.35, 0.68, CARD)
    nt = text(s, MX + 0.18, yy + 0.15, 0.4, 0.35, size=15, color=RED,
              bold=True, font=MONO)
    nt.paragraphs[0].runs[0].text = num
    t1 = text(s, MX + 0.62, yy + 0.09, 2.0, 0.28, size=13.5, color=TXT, bold=True)
    t1.paragraphs[0].runs[0].text = ttl
    t2 = text(s, MX + 2.55, yy + 0.09, 4.55, 0.5, size=11.5, color=MUTED, spacing=1.15)
    t2.paragraphs[0].runs[0].text = desc
    yy += 0.755

candles = [
    (103.0, 103.4, 102.6, 102.9), (102.9, 103.2, 102.5, 103.1),
    (103.1, 103.5, 102.8, 102.9), (102.9, 103.3, 102.7, 103.2),
    (103.2, 103.3, 102.4, 102.5), (102.5, 102.7, 101.9, 102.0),
    (102.0, 102.3, 101.9, 102.1), (102.1, 102.2, 101.4, 101.5),
    (101.5, 101.6, 100.9, 101.0), (101.0, 101.2, 100.8, 101.1),
    (101.1, 101.2, 100.4, 100.5), (100.5, 100.7, 99.9, 100.0),
]
candle_chart(s, 8.45, 2.05, 4.15, 4.75, candles,
             levels=[(102.6, "ENTRADA", GOLD), (103.0, "STOP", RED),
                     (101.4, "ALVO 1,5×", GREEN)],
             caption="VENDA NO FECHAMENTO ABAIXO DO RANGE")

# --------------------------------------------------------------------------
# 07 - Maxima do dia (HOD)
# --------------------------------------------------------------------------
s = new_slide("SETUP 4", "Rompimento da máxima do dia",
              "Quando o preço já fez topo no dia e volta a rompê-lo com força.", page=7)

left = card(s, MX, 2.15, 6.1, 4.45)
t = text(s, MX + 0.4, 2.42, 5.3, 0.35, size=16, color=GOLD, bold=True)
t.paragraphs[0].runs[0].text = "Como operar"
tf = text(s, MX + 0.4, 2.9, 5.35, 3.4, size=13.5, color=TXT)
p = add_para(tf, size=13.5, color=TXT, first=True, bullet="▸",
             bullet_color=GREEN, space_after=10, spacing=1.25)
run(p, "A máxima do dia é dinâmica: cada novo topo atualiza o nível.", 13.5, TXT)
p = add_para(tf, size=13.5, color=TXT, bullet="▸", bullet_color=GREEN,
             space_after=10, spacing=1.25)
run(p, "Compra quando o preço fecha acima da máxima anterior, com volume.", 13.5, TXT)
p = add_para(tf, size=13.5, color=TXT, bullet="▸", bullet_color=GREEN,
             space_after=10, spacing=1.25)
run(p, "Stop abaixo do último fundo (não abaixo da máxima rompida).", 13.5, TXT)
p = add_para(tf, size=13.5, color=TXT, bullet="▸", bullet_color=GREEN,
             space_after=10, spacing=1.25)
run(p, "Alvo na extensão do range do dia ou no próximo número redondo.", 13.5, TXT)
p = add_para(tf, size=13.5, color=TXT, bullet="▸", bullet_color=GREEN,
             spacing=1.25)
run(p, "Venda é o espelho: rompeu a mínima do dia, opera a queda.", 13.5, TXT)

rect(s, MX + 0.4, 5.78, 5.3, 0.012, LINE)
t = text(s, MX + 0.4, 5.96, 5.35, 0.4, size=11, color=GOLD, bold=True, font=MONO)
t.paragraphs[0].runs[0].text = "HOD + VOLUME + FECHAMENTO ACIMA = CONTINUAÇÃO"

right = card(s, 7.15, 2.15, 5.45, 4.45, CARD2)
tag(s, 7.47, 2.45, "CUIDADO", RED)
t = text(s, 7.47, 2.92, 4.8, 0.35, size=16, color=TXT, bold=True)
t.paragraphs[0].runs[0].text = "Quando o HOD engana"
tf = text(s, 7.47, 3.42, 4.8, 2.4, size=12.5, color=MUTED)
for i, (txt, col) in enumerate([
    ("Rompimento no fim do dia (16:30+) costuma ser armadilha de liquidez.", RED),
    ("Máxima rompida sem volume = topo duplo esperando o retorno.", RED),
    ("Em tendência já esticada, o rompimento é a saída de quem entrou antes.", RED),
]):
    p = add_para(tf, size=12.5, color=MUTED, bullet="•", bullet_color=col,
                 space_after=9, spacing=1.25, first=(i == 0))
    run(p, txt, 12.5, MUTED)

rect(s, 7.47, 5.78, 4.8, 0.012, LINE)
t = text(s, 7.47, 5.96, 4.85, 0.4, size=10.5, color=GOLD, bold=True, font=MONO)
t.paragraphs[0].runs[0].text = "SEM VOLUME, NÃO É ROMPIMENTO — É ARMADILHA."

# --------------------------------------------------------------------------
# 08 - Filtros
# --------------------------------------------------------------------------
s = new_slide("FILTROS", "Quando o rompimento vale a pena",
              "O mesmo setup funciona ou falha dependendo do contexto. Cheque antes de clicar.", page=8)

filtros = [
    ("VOLUME", GREEN, "Candle de rompimento acima da média dos últimos 20. "
                      "Sem volume, é armadilha."),
    ("HORÁRIO", BLUE, "Melhor janela: 9:15–10:30 e 15:00–17:00. Evite o almoço "
                      "(11:30–13:30), quando o mercado morre."),
    ("VOLATILIDADE", GOLD, "Range de abertura muito largo ou ATR baixo demais "
                           "inviabiliza o risco-retorno."),
    ("NOTÍCIA", RED, "Payroll e CPI às 8:30 de NY (10:30 em Brasília) furam "
                     "qualquer nível. Espere o dado sair."),
    ("CORRELAÇÃO", BLUE, "WIN anda com S&P 500; WDO anda com o dólar lá fora. "
                         "Rompimento contra o exterior tem menos fôlego."),
    ("TENDÊNCIA", GREEN, "Rompimento a favor da tendência do dia tem taxa de "
                         "acerto maior que rompimento contra."),
]
positions = [(MX, 2.15), (4.77, 2.15), (8.79, 2.15),
             (MX, 4.3), (4.77, 4.3), (8.79, 4.3)]
for (x, y), (ttl, col, desc) in zip(positions, filtros):
    card(s, x, y, 3.79, 1.9, CARD)
    rect(s, x, y, 3.79, 0.04, col)
    t = text(s, x + 0.28, y + 0.24, 3.2, 0.28, size=11.5, color=col, bold=True, font=MONO)
    t.paragraphs[0].runs[0].text = ttl
    t2 = text(s, x + 0.28, y + 0.64, 3.25, 1.15, size=11.5, color=MUTED, spacing=1.28)
    t2.paragraphs[0].runs[0].text = desc

# --------------------------------------------------------------------------
# 09 - Fakeout
# --------------------------------------------------------------------------
s = new_slide("ARMADILHA", "Falso rompimento (fakeout)",
              "O mercado pega o stop de quem entrou cedo. Você não precisa ser essa pessoa.", page=9)

candles = [
    (100.0, 100.4, 99.6, 100.0), (100.0, 100.5, 99.7, 100.2),
    (100.2, 100.4, 99.8, 100.0), (100.0, 100.3, 99.6, 100.1),
    (100.1, 101.2, 100.0, 100.4), (100.4, 100.6, 99.9, 99.8),
    (99.8, 100.0, 99.2, 99.3), (99.3, 99.6, 98.8, 98.9),
    (98.9, 99.2, 98.4, 98.5), (98.5, 98.8, 98.0, 98.2),
]
candle_chart(s, MX, 2.15, 6.4, 4.45, candles,
             levels=[(100.5, "MÁX. DO RANGE", GOLD), (99.6, "MÍN. DO RANGE", MUTED)],
             caption="PAVIO ACIMA, FECHAMENTO DENTRO = FALSO")

right = card(s, 7.45, 2.15, 5.15, 4.45)
t = text(s, 7.75, 2.42, 4.55, 0.35, size=16, color=TXT, bold=True)
t.paragraphs[0].runs[0].text = "Sinais de que vai falhar"
tf = text(s, 7.75, 2.9, 4.55, 3.3, size=12.5, color=MUTED)
sinais = [
    ("Pavio longo no candle do rompimento.", RED),
    ("Volta para dentro do range em 1–2 candles.", RED),
    ("Volume caindo justamente na quebra.", RED),
    ("Preço bate no nível e trava (topo/fundo duplo).", RED),
]
for i, (txt, col) in enumerate(sinais):
    p = add_para(tf, size=12.5, color=MUTED, bullet="•", bullet_color=col,
                 space_after=10, spacing=1.25, first=(i == 0))
    run(p, txt, 12.5, MUTED)

box = card(s, 7.75, 5.5, 4.55, 0.85, CARD2)
t = text(s, 7.95, 5.62, 4.2, 0.62, size=11.5, color=GOLD, bold=True, spacing=1.2)
t.paragraphs[0].runs[0].text = "Regra: voltou para dentro do range, saia. " \
                               "Duas tentativas falhas = encerre o dia."

# --------------------------------------------------------------------------
# 10 - Risco
# --------------------------------------------------------------------------
s = new_slide("RISCO", "Onde o rompimento mata a conta",
              "A estratégia não perde por falta de sinal. Perde por falta de tamanho.", page=10)

stats = [("1%", "Risco máximo por trade", GREEN),
         ("5%", "Perda máxima no dia", RED),
         ("1:1,5", "Relação risco-retorno mínima", GOLD),
         ("2", "Tentativas por ativo no dia", BLUE)]
xx = MX
for big, small, col in stats:
    card(s, xx, 2.15, 2.83, 1.6, CARD)
    t = text(s, xx + 0.28, 2.36, 2.3, 0.62, size=30, color=col, bold=True, font=MONO)
    t.paragraphs[0].runs[0].text = big
    t2 = text(s, xx + 0.28, 3.1, 2.35, 0.5, size=11.5, color=MUTED, spacing=1.15)
    t2.paragraphs[0].runs[0].text = small
    xx += 2.99

regras = [
    "Stop no nível, não no valor que você aceita perder.",
    "Depois de 2 stops, o dia acabou. Não existe revanche.",
    "Nunca aumente a posição para recuperar o prejuízo do rompimento anterior.",
    "Custos de corretagem e emolumentos entram na conta do day trade.",
]
yy = 4.2
for r in regras:
    rect(s, MX, yy + 0.09, 0.06, 0.2, RED)
    t = text(s, MX + 0.28, yy, 11.4, 0.36, size=13.5, color=TXT)
    t.paragraphs[0].runs[0].text = r
    yy += 0.56

# --------------------------------------------------------------------------
# 11 - Erros comuns
# --------------------------------------------------------------------------
s = new_slide("ERROS", "Os 6 erros que quebram o setup",
              "Todos evitáveis com uma regra escrita antes do pregão.", page=11)

erros = [
    ("Comprar no meio do range", "Sem nível rompido não existe trade. Você está apostando, não operando."),
    ("Entrar sem stop", "O rompimento falha com frequência. Sem stop, uma falha apaga o mês."),
    ("Operar todo rompimento", "Filtre por volume, horário e contexto. Sinal sem filtro é ruído."),
    ("Mover o stop contra você", "Stop existe para ser respeitado. Mexer nele transforma perda pequena em prejuízo grande."),
    ("Insistir no ativo errado", "Rompimento falhou duas vezes no WIN? Vá para o WDO ou pare."),
    ("Operar notícia", "Payroll e CPI furam nível e stop no mesmo candle. Espere o dado."),
]
positions = [(MX, 2.15), (4.77, 2.15), (8.79, 2.15),
             (MX, 4.25), (4.77, 4.25), (8.79, 4.25)]
for (x, y), (ttl, desc) in zip(positions, erros):
    card(s, x, y, 3.79, 1.85, CARD)
    t = text(s, x + 0.28, y + 0.24, 0.45, 0.3, size=13, color=RED, bold=True, font=MONO)
    t.paragraphs[0].runs[0].text = "✕"
    t1 = text(s, x + 0.66, y + 0.23, 2.85, 0.5, size=12.5, color=TXT, bold=True, spacing=1.15)
    t1.paragraphs[0].runs[0].text = ttl
    t2 = text(s, x + 0.28, y + 0.82, 3.25, 0.9, size=11, color=MUTED, spacing=1.25)
    t2.paragraphs[0].runs[0].text = desc

# --------------------------------------------------------------------------
# 12 - Checklist
# --------------------------------------------------------------------------
s = new_slide("CHECKLIST", "Antes de clicar, responda",
              "Se qualquer resposta for NÃO, o trade não existe hoje.", page=12)

checks = [
    "O nível está definido e visível (abertura, máxima ou mínima)?",
    "O candle fechou fora do nível, não só fez pavio?",
    "O volume do rompimento está acima da média?",
    "O horário está dentro da janela boa (9:15–10:30 ou 15:00–17:00)?",
    "Tem notícia relevante nos próximos 15 minutos?",
    "Meu stop está no nível e cabe em 1% do capital?",
    "O alvo dá pelo menos 1,5× o risco?",
    "Já tomei 2 stops hoje?",
]
col_x = [MX, 6.55]
for i, q in enumerate(checks):
    col = 0 if i < 4 else 1
    row = i if i < 4 else i - 4
    x = col_x[col]
    y = 2.1 + row * 1.1
    card(s, x, y, 5.55, 0.92, CARD)
    box = rect(s, x + 0.26, y + 0.26, 0.38, 0.38, None, LINE, radius=0.18)
    box.line.width = Pt(1.25)
    t = text(s, x + 0.85, y + 0.13, 4.45, 0.7, size=12.5, color=TXT, spacing=1.15,
             anchor=MSO_ANCHOR.MIDDLE)
    t.paragraphs[0].runs[0].text = q

note = text(s, MX, 6.5, 11.8, 0.32, size=11, color=DIM, font=MONO)
note.paragraphs[0].runs[0].text = "IMPRIMA ESTA PÁGINA. ELA VALE MAIS QUE QUALQUER INDICADOR."

# --------------------------------------------------------------------------
# 13 - Resumo
# --------------------------------------------------------------------------
s = prs.slides.add_slide(BLANK)
slide_bg(s)
rect(s, 0, 0, W, 0.055, GREEN)

badge = text(s, MX, 0.95, 8.0, 0.3, size=11, color=GREEN, bold=True, font=MONO)
badge.paragraphs[0].runs[0].text = "RESUMO"

t = text(s, MX, 1.4, 11.8, 1.5, size=38, color=TXT, bold=True, spacing=0.98)
p = t.paragraphs[0]
run(p, "Nível definido antes. Stop definido antes. ", 38, TXT, True)
run(p, "Alvo definido antes.", 38, GREEN, True)

sub = text(s, MX, 2.85, 10.6, 0.55, size=15, color=MUTED)
sub.paragraphs[0].runs[0].text = (
    "Sem os três, o que você tem não é rompimento — é aposta com nome bonito."
)

pilares = [
    ("ROMPIMENTO", "Abertura, máxima e mínima do dia. Fechamento fora, com volume.",
     GREEN),
    ("DIREÇÃO", "Acima da abertura e da máxima: compra. Abaixo da mínima: venda.",
     BLUE),
    ("DISCIPLINA", "1% por trade, 5% no dia, duas tentativas. Depois, encerra.",
     GOLD),
]
xx = MX
for ttl, desc, col in pilares:
    card(s, xx, 3.85, 3.79, 1.9, CARD)
    rect(s, xx, 3.85, 3.79, 0.05, col)
    t1 = text(s, xx + 0.3, 4.12, 3.2, 0.3, size=12, color=col, bold=True, font=MONO)
    t1.paragraphs[0].runs[0].text = ttl
    t2 = text(s, xx + 0.3, 4.52, 3.2, 1.2, size=12.5, color=TXT, spacing=1.3)
    t2.paragraphs[0].runs[0].text = desc
    xx += 4.02

foot = text(s, MX, 6.55, 11.8, 0.3, size=10, color=DIM, font=MONO)
foot.paragraphs[0].runs[0].text = "TRADEVAULT  •  MATERIAL EDUCACIONAL  •  NÃO É RECOMENDAÇÃO"

# --------------------------------------------------------------------------
# Metadados e salvamento
# --------------------------------------------------------------------------
prs.core_properties.title = "Rompimento de Abertura e Máxima do Dia"
prs.core_properties.subject = "Compra ou venda no rompimento"
prs.core_properties.author = "TradeVault"
prs.core_properties.keywords = "day trade, rompimento, abertura, maxima do dia, WIN, WDO"

out = Path(__file__).resolve().parent / "Rompimento-Abertura-e-Maxima-do-Dia.pptx"
prs.save(out)
print("OK:", out)
print("slides:", len(prs.slides))
