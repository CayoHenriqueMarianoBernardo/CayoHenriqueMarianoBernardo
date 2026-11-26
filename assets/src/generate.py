"""Gera as imagens SVG do README do perfil (tema claro e escuro).

Uso: python assets/src/generate.py   (a partir da raiz do repositório)
"""
import re
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent
OUT = ROOT.parent
ICONS = ROOT / "icons"

FONT = ("-apple-system, BlinkMacSystemFont, 'SF Pro Display', 'SF Pro Text', "
        "'Segoe UI Variable Display', 'Segoe UI', 'Helvetica Neue', Helvetica, Arial, sans-serif")
MONO = "'SF Mono', ui-monospace, Menlo, 'Cascadia Code', Consolas, monospace"

# Cores de sistema da Apple (versões de modo escuro e claro)
THEMES = {
    "dark": dict(
        canvas="#0a0a0f", text="#f5f5f7", muted="#a1a1a6", faint="#6e6e73",
        glass="rgba(255,255,255,0.055)", glass2="rgba(255,255,255,0.08)",
        rim_a="rgba(255,255,255,0.30)", rim_b="rgba(255,255,255,0.04)",
        sheen="rgba(255,255,255,0.10)", shadow="rgba(0,0,0,0.45)",
        blob_op=0.55, chip="rgba(255,255,255,0.08)", chip_rim="rgba(255,255,255,0.14)",
        blue="#0A84FF", indigo="#5E5CE6", purple="#BF5AF2", pink="#FF375F",
        orange="#FF9F0A", green="#30D158", teal="#64D2FF",
        term="rgba(10,10,14,0.55)", screen="#15151b",
        label="rgba(255,255,255,0.78)", chip_text="#e5e5ea",
    ),
    "light": dict(
        canvas="#f5f5f7", text="#1d1d1f", muted="#6e6e73", faint="#a1a1a6",
        glass="rgba(255,255,255,0.55)", glass2="rgba(255,255,255,0.70)",
        rim_a="rgba(255,255,255,0.95)", rim_b="rgba(0,0,0,0.06)",
        sheen="rgba(255,255,255,0.65)", shadow="rgba(30,30,60,0.10)",
        blob_op=0.38, chip="rgba(255,255,255,0.75)", chip_rim="rgba(0,0,0,0.07)",
        blue="#007AFF", indigo="#5856D6", purple="#AF52DE", pink="#FF2D55",
        orange="#FF9500", green="#28A745", teal="#32ADE6",
        term="rgba(255,255,255,0.62)", screen="#ffffff",
        label="#007AFF", chip_text="#6e6e73",
    ),
}

W = 900  # largura de todas as peças (viewBox)


# ---------------------------------------------------------------- utilidades

def defs_common(t, uid):
    return f"""
  <linearGradient id="rim{uid}" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{t['rim_a']}"/><stop offset="1" stop-color="{t['rim_b']}"/>
  </linearGradient>
  <linearGradient id="sheen{uid}" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{t['sheen']}"/><stop offset="0.35" stop-color="rgba(255,255,255,0)"/>
  </linearGradient>
  <linearGradient id="accent{uid}" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="{t['blue']}"/><stop offset="0.55" stop-color="{t['purple']}"/><stop offset="1" stop-color="{t['pink']}"/>
  </linearGradient>
  <filter id="blur{uid}" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="55"/></filter>
  <filter id="shadow{uid}" x="-20%" y="-20%" width="140%" height="160%">
    <feDropShadow dx="0" dy="14" stdDeviation="18" flood-color="{t['shadow']}"/>
  </filter>"""


STYLE = f"""
  <style>
    text {{ font-family: {FONT}; }}
    .mono {{ font-family: {MONO}; }}
    .drift1 {{ animation: d1 22s ease-in-out infinite alternate; }}
    .drift2 {{ animation: d2 26s ease-in-out infinite alternate; }}
    .drift3 {{ animation: d3 30s ease-in-out infinite alternate; }}
    @keyframes d1 {{ to {{ transform: translate(60px, 30px); }} }}
    @keyframes d2 {{ to {{ transform: translate(-70px, -25px); }} }}
    @keyframes d3 {{ to {{ transform: translate(40px, -40px); }} }}
    .pulse {{ animation: pulse 2.4s ease-out infinite; transform-box: fill-box; transform-origin: center; }}
    @keyframes pulse {{ 0% {{ transform: scale(1); opacity: .55; }} 100% {{ transform: scale(2.6); opacity: 0; }} }}
    .blink {{ animation: blink 1.1s steps(1) infinite; }}
    @keyframes blink {{ 50% {{ opacity: 0; }} }}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
  </style>"""


def svg(t, h, body, uid, title):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" role="img" aria-label="{escape(title)}">
<title>{escape(title)}</title>
<defs>{defs_common(t, uid)}
  <clipPath id="frame{uid}"><rect width="{W}" height="{h}" rx="28"/></clipPath>
</defs>{STYLE}
<g clip-path="url(#frame{uid})">
{body}
</g>
</svg>
"""


def backdrop(t, h, uid, blobs):
    """Fundo com manchas de cor desfocadas (estilo papel de parede do macOS)."""
    out = [f'<rect width="{W}" height="{h}" fill="{t["canvas"]}"/>',
           f'<g filter="url(#blur{uid})" opacity="{t["blob_op"]}">']
    for i, (cx, cy, r, color) in enumerate(blobs):
        out.append(f'<circle class="drift{i % 3 + 1}" cx="{cx}" cy="{cy}" r="{r}" fill="{t[color]}"/>')
    out.append("</g>")
    return "\n".join(out)


def glass(t, uid, x, y, w, h, r=22, fill=None, shadow=True):
    fill = fill or t["glass"]
    sh = f' filter="url(#shadow{uid})"' if shadow else ""
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}"{sh}/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="url(#sheen{uid})"/>'
            f'<rect x="{x + .5}" y="{y + .5}" width="{w - 1}" height="{h - 1}" rx="{r - .5}" fill="none" stroke="url(#rim{uid})" stroke-width="1"/>')


def text(x, y, s, size, fill, weight=400, anchor="start", ls=0, cls="", opacity=None):
    c = f' class="{cls}"' if cls else ""
    o = f' opacity="{opacity}"' if opacity is not None else ""
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
            f'text-anchor="{anchor}" letter-spacing="{ls}"{c}{o}>{escape(s)}</text>')


def eyebrow(t, x, y, s, anchor="start"):
    return text(x, y, s.upper(), 12.5, t["label"], 650, anchor, ls=1.6)


def traffic_lights(x, y):
    return "".join(f'<circle cx="{x + i * 20}" cy="{y}" r="6" fill="{c}"/>'
                   for i, c in enumerate(["#FF5F57", "#FEBC2E", "#28C840"]))


def squircle(x, y, s, c1, c2, uid, key, inner=""):
    gid = f"sq{uid}{key}"
    r = s * 0.27
    return f"""<defs><linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient></defs>
<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="{r}" fill="url(#{gid})"/>
<rect x="{x}" y="{y}" width="{s}" height="{s * .5}" rx="{r}" fill="rgba(255,255,255,0.16)"/>
<g transform="translate({x},{y})">{inner}</g>"""


def write(name, theme, content):
    (OUT / f"{name}-{theme}.svg").write_text(content, encoding="utf-8")


# ---------------------------------------------------------------- peças

def hero(theme):
    t, uid, h = THEMES[theme], "h", 380
    title = ("Olá, eu sou Cayo. Crio sites sob medida. Desenvolvedor web, "
             "estudante de cibersegurança, São Paulo. Disponível para novos projetos.")
    icon = (f'<text x="60" y="73" font-size="40" font-weight="700" fill="#fff" text-anchor="middle" '
            f'class="mono" letter-spacing="-2">&lt;/&gt;</text>')
    body = f"""
{backdrop(t, h, uid, [(140, 60, 190, "blue"), (520, 330, 200, "purple"), (820, 90, 170, "pink"), (300, 300, 120, "teal")])}
{glass(t, uid, 24, 24, W - 48, h - 48, 26)}
<rect x="60" y="56" width="262" height="34" rx="17" fill="{t['chip']}" stroke="{t['chip_rim']}"/>
<circle class="pulse" cx="80" cy="73" r="5" fill="{t['green']}"/>
<circle cx="80" cy="73" r="5" fill="{t['green']}"/>
{text(94, 78, "Disponível para novos projetos", 14, t['text'], 550)}
{text(58, 172, "Olá, eu sou Cayo.", 54, t['text'], 700, ls=-1.6)}
<text x="58" y="236" font-size="54" font-weight="700" fill="url(#accent{uid})" letter-spacing="-1.6">Crio sites sob medida.</text>
{text(60, 290, "Desenvolvedor web", 17, t['muted'], 500)}
<circle cx="225" cy="284" r="2.2" fill="{t['faint']}"/>
{text(238, 290, "Estudante de cibersegurança", 17, t['muted'], 500)}
<circle cx="478" cy="284" r="2.2" fill="{t['faint']}"/>
{text(491, 290, "São Paulo", 17, t['muted'], 500)}
<g filter="url(#shadow{uid})">{squircle(716, 58, 120, t['blue'], t['indigo'], uid, "hero", icon)}</g>
"""
    write("hero", theme, svg(t, h, body, uid, title))


def button(theme, name, label, primary):
    t, uid = THEMES[theme], "b" + name
    w, h = (232, 58) if primary else (232, 58)
    if primary:
        fill = f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{(h - 2) / 2}" fill="url(#accent{uid})"/>'
        fill = f"""<defs><linearGradient id="btn{uid}" x1="0" y1="0" x2="1" y2="1">
<stop offset="0" stop-color="{t['blue']}"/><stop offset="1" stop-color="{t['indigo']}"/></linearGradient></defs>
<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{(h - 2) / 2}" fill="url(#btn{uid})"/>
<rect x="1" y="1" width="{w - 2}" height="{(h - 2) / 2}" rx="{(h - 2) / 4}" fill="rgba(255,255,255,0.14)"/>"""
        color = "#ffffff"
    else:
        fill = (f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{(h - 2) / 2}" fill="{t["glass2"]}"/>'
                f'<rect x="1.5" y="1.5" width="{w - 3}" height="{h - 3}" rx="{(h - 3) / 2}" fill="none" stroke="url(#rim{uid})"/>')
        color = t["text"]
    content = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label)}">
<title>{escape(label)}</title><defs>{defs_common(t, uid)}</defs>{STYLE}
{fill}
{text(w / 2 - 10, h / 2 + 6, label, 17, color, 600, "middle")}
<path d="M{w / 2 + 62} {h / 2 - 5} l5 5 l-5 5" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
</svg>
"""
    (OUT / f"btn-{name}-{theme}.svg").write_text(content, encoding="utf-8")


ICON_PATHS = {
    # desenhos em linha, área 0..28
    "globe": '<circle cx="14" cy="14" r="10"/><ellipse cx="14" cy="14" rx="4.5" ry="10"/><path d="M4 14h20M5.5 9h17M5.5 19h17"/>',
    "bolt": '<path d="M16 3 6 16h7l-1 9 10-13h-7z"/>',
    "heart": '<path d="M14 23s-9-5.4-9-12a5 5 0 0 1 9-3 5 5 0 0 1 9 3c0 6.6-9 12-9 12z"/>',
    "sliders": '<path d="M5 8h18M5 14h18M5 20h18"/><circle cx="10" cy="8" r="2.4" fill="#fff"/><circle cx="18" cy="14" r="2.4" fill="#fff"/><circle cx="12" cy="20" r="2.4" fill="#fff"/>',
    "lock": '<rect x="6" y="12" width="16" height="12" rx="3"/><path d="M9.5 12V9a4.5 4.5 0 0 1 9 0v3"/><path d="M14 16.5v3"/>',
    "phone": '<rect x="8.5" y="3.5" width="11" height="21" rx="3"/><path d="M12.5 20.5h3"/>',
}


def services(theme):
    t, uid, h = THEMES[theme], "s", 560
    items = [
        ("globe", "blue", "teal", "Sites institucionais", "Presença profissional", "para o seu negócio."),
        ("bolt", "orange", "pink", "Landing pages", "Páginas que apresentam", "e convertem visitantes."),
        ("heart", "pink", "purple", "Sites para eventos", "Convites, presença e", "lista de presentes."),
        ("sliders", "purple", "indigo", "Painel administrativo", "Você edita o conteúdo", "sem mexer em código."),
        ("lock", "green", "teal", "Segurança de verdade", "Login protegido e dados", "validados, nada exposto."),
        ("phone", "teal", "blue", "Feito para o celular", "Rápido e bonito em", "qualquer tela."),
    ]
    title = "O que eu faço: " + "; ".join(f"{i[3]}, {i[4]} {i[5]}" for i in items)
    cards = []
    cw, ch, gap, x0, y0 = 260, 178, 16, 54, 150
    for n, (ic, c1, c2, name, l1, l2) in enumerate(items):
        x = x0 + (n % 3) * (cw + gap)
        y = y0 + (n // 3) * (ch + gap)
        inner = (f'<g transform="translate(8,8)" fill="none" stroke="#fff" stroke-width="2" '
                 f'stroke-linecap="round" stroke-linejoin="round">{ICON_PATHS[ic]}</g>')
        cards.append(glass(t, uid, x, y, cw, ch, 20, fill=t["glass2"], shadow=False))
        cards.append(squircle(x + 24, y + 24, 44, t[c1], t[c2], uid, str(n), inner))
        cards.append(text(x + 24, y + 104, name, 18.5, t["text"], 650, ls=-0.3))
        cards.append(text(x + 24, y + 131, l1, 14.5, t["muted"]))
        cards.append(text(x + 24, y + 152, l2, 14.5, t["muted"]))
    body = f"""
{backdrop(t, h, uid, [(120, 120, 170, "teal"), (820, 140, 180, "purple"), (450, 520, 210, "blue")])}
{glass(t, uid, 24, 24, W - 48, h - 48, 26)}
{eyebrow(t, 54, 78, "Serviços")}
{text(52, 120, "O que eu faço", 36, t['text'], 700, ls=-1)}
{text(846, 120, "Do layout ao deploy.", 17, t['muted'], 500, "end")}
{''.join(cards)}
"""
    write("services", theme, svg(t, h, body, uid, title))


def project(theme):
    t, uid, h = THEMES[theme], "p", 500
    feats = ["Convites individuais com envelope digital",
             "Confirmação de presença por convite",
             "Lista de presentes com reserva em tempo real",
             "Painel para os noivos editarem tudo",
             "Mensagens prontas para o WhatsApp",
             "Senhas com hash, sessões seguras e limite de tentativas"]
    title = "Projeto em destaque: Nosso Dia, site de casamento real em produção. " + "; ".join(feats)
    rows = []
    for i, f in enumerate(feats):
        y = 222 + i * 31
        rows.append(f'<circle cx="74" cy="{y - 5}" r="9" fill="{t["green"]}" opacity="0.16"/>'
                    f'<path d="M70 {y - 5} l3 3 l5 -6" fill="none" stroke="{t["green"]}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>')
        rows.append(text(92, y, f, 15, t["text"], 450))
    chips, cx = [], 64
    for c in ["Next.js", "TypeScript", "PostgreSQL", "Prisma", "Playwright"]:
        w = 18 + len(c) * 7.6
        chips.append(f'<rect x="{cx}" y="418" width="{w}" height="28" rx="14" fill="{t["chip"]}" stroke="{t["chip_rim"]}"/>')
        chips.append(text(cx + w / 2, 437, c, 13, t["chip_text"], 550, "middle"))
        cx += w + 8
    # celular com o convite
    px, py, pw, ph = 640, 98, 196, 360
    phone = f"""
<g filter="url(#shadow{uid})">
  <rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="34" fill="{t['screen']}" stroke="url(#rim{uid})" stroke-width="1.5"/>
</g>
<rect x="{px + 70}" y="{py + 12}" width="56" height="16" rx="8" fill="{'#000' if theme == 'dark' else '#1d1d1f'}"/>
<defs><linearGradient id="env{uid}" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0" stop-color="#f3ebe0"/><stop offset="1" stop-color="#e6d9c7"/></linearGradient></defs>
<rect x="{px + 18}" y="{py + 58}" width="{pw - 36}" height="118" rx="10" fill="url(#env{uid})"/>
<path d="M{px + 18} {py + 66} L{px + pw / 2} {py + 128} L{px + pw - 18} {py + 66}" fill="none" stroke="#cdbba3" stroke-width="1.5"/>
<circle cx="{px + pw / 2}" cy="{py + 126}" r="15" fill="#7a2e3a"/>
<text x="{px + pw / 2}" y="{py + 131}" font-size="13" font-weight="700" fill="#f3ebe0" text-anchor="middle" font-family="Georgia, serif">C</text>
{text(px + pw / 2, py + 210, "Você está convidado", 15, t['text'], 650, "middle")}
{text(px + pw / 2, py + 232, "para celebrar o nosso dia", 12.5, t['muted'], 400, "middle")}
<rect x="{px + 30}" y="{py + 256}" width="{pw - 60}" height="38" rx="19" fill="{t['blue']}"/>
{text(px + pw / 2, py + 280, "Confirmar presença", 13.5, "#fff", 600, "middle")}
{text(px + pw / 2, py + 322, "Ver lista de presentes", 12.5, t['blue'], 550, "middle")}
"""
    body = f"""
{backdrop(t, h, uid, [(760, 120, 200, "pink"), (160, 420, 190, "blue"), (520, 60, 140, "orange")])}
{glass(t, uid, 24, 24, W - 48, h - 48, 26)}
{traffic_lights(52, 52)}
<rect x="300" y="40" width="300" height="24" rx="12" fill="{t['chip']}" stroke="{t['chip_rim']}"/>
{text(450, 57, "github.com/…/site-casamento", 12.5, t['muted'], 500, "middle")}
<line x1="24" y1="78" x2="{W - 24}" y2="78" stroke="{t['chip_rim']}"/>
{eyebrow(t, 64, 122, "Projeto em destaque")}
{text(62, 164, "Nosso Dia", 38, t['text'], 700, ls=-1)}
{text(64, 190, "Site de casamento real, em produção.", 16, t['muted'], 450)}
{''.join(rows)}
{''.join(chips)}
{phone}
"""
    write("project", theme, svg(t, h, body, uid, title))


def project_delas(theme):
    """Segundo projeto: protótipo de venda de ingressos (layout espelhado: celular à esquerda)."""
    t, uid, h = THEMES[theme], "q", 500
    feats = ["Lotes de ingressos com virada automática",
             "Cupom de desconto e pagamento via PIX",
             "Área da cliente com login e ingressos",
             "Ingresso com QR Code para a entrada",
             "Painel com vendas, pedidos e check-in",
             "Identidade visual da marca do cliente"]
    title = ("Projeto: Social Delas, protótipo de site de venda de ingressos feito para um cliente real. "
             + "; ".join(feats))
    tx = 330  # coluna do texto
    rows = []
    for i, f in enumerate(feats):
        y = 222 + i * 31
        rows.append(f'<circle cx="{tx + 10}" cy="{y - 5}" r="9" fill="{t["pink"]}" opacity="0.16"/>'
                    f'<path d="M{tx + 6} {y - 5} l3 3 l5 -6" fill="none" stroke="{t["pink"]}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>')
        rows.append(text(tx + 28, y, f, 15, t["text"], 450))
    chips, cx = [], tx
    for c in ["HTML", "CSS", "JavaScript", "GitHub Pages"]:
        w = 18 + len(c) * 7.6
        chips.append(f'<rect x="{cx}" y="418" width="{w}" height="28" rx="14" fill="{t["chip"]}" stroke="{t["chip_rim"]}"/>')
        chips.append(text(cx + w / 2, 437, c, 13, t["chip_text"], 550, "middle"))
        cx += w + 8
    # celular com o ingresso
    px, py, pw, ph = 70, 98, 196, 360
    qr = []
    cells = ["1110111", "1010101", "1110111", "0001000", "1101011", "0110110", "1011101"]
    for r, row in enumerate(cells):
        for c, v in enumerate(row):
            if v == "1":
                qr.append(f'<rect x="{px + 70 + c * 8}" y="{py + 214 + r * 8}" width="7" height="7" rx="1.5" fill="#2A0F1E"/>')
    phone = f"""
<g filter="url(#shadow{uid})">
  <rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="34" fill="{t['screen']}" stroke="url(#rim{uid})" stroke-width="1.5"/>
</g>
<rect x="{px + 70}" y="{py + 12}" width="56" height="16" rx="8" fill="{'#000' if theme == 'dark' else '#1d1d1f'}"/>
<defs><linearGradient id="tk{uid}" x1="0" y1="0" x2="1" y2="1">
  <stop offset="0" stop-color="#E8177D"/><stop offset="1" stop-color="#FF8757"/></linearGradient></defs>
<rect x="{px + 18}" y="{py + 48}" width="{pw - 36}" height="296" rx="16" fill="url(#tk{uid})"/>
<text x="{px + pw / 2}" y="{py + 84}" font-size="19" font-weight="800" fill="#fff" text-anchor="middle" letter-spacing="-0.4">Social Delas</text>
<text x="{px + pw / 2}" y="{py + 104}" font-size="11.5" font-weight="600" fill="#FFF2F7" text-anchor="middle" letter-spacing="1.4">2ª EDIÇÃO</text>
<rect x="{px + 44}" y="{py + 118}" width="{pw - 88}" height="24" rx="12" fill="rgba(255,255,255,0.22)"/>
<text x="{px + pw / 2}" y="{py + 134}" font-size="11.5" font-weight="650" fill="#fff" text-anchor="middle">1º Lote · Pista</text>
<circle cx="{px + 18}" cy="{py + 166}" r="9" fill="{t['screen']}"/>
<circle cx="{px + pw - 18}" cy="{py + 166}" r="9" fill="{t['screen']}"/>
<line x1="{px + 32}" y1="{py + 166}" x2="{px + pw - 32}" y2="{py + 166}" stroke="rgba(255,255,255,0.55)" stroke-width="1.5" stroke-dasharray="4 5"/>
<rect x="{px + 60}" y="{py + 190}" width="{pw - 120}" height="96" rx="12" fill="#fff"/>
{''.join(f'<g transform="translate(0,-4)">{q}</g>' for q in qr)}
<text x="{px + pw / 2}" y="{py + 316}" font-size="11.5" font-weight="600" fill="#fff" text-anchor="middle">Apresente na entrada</text>
"""
    body = f"""
{backdrop(t, h, uid, [(160, 120, 200, "pink"), (780, 420, 190, "orange"), (420, 60, 140, "purple")])}
{glass(t, uid, 24, 24, W - 48, h - 48, 26)}
{traffic_lights(52, 52)}
<rect x="300" y="40" width="300" height="24" rx="12" fill="{t['chip']}" stroke="{t['chip_rim']}"/>
{text(450, 57, "github.com/…/social-delas-prototipo", 12.5, t['muted'], 500, "middle")}
<line x1="24" y1="78" x2="{W - 24}" y2="78" stroke="{t['chip_rim']}"/>
{eyebrow(t, tx, 122, "Protótipo para cliente")}
{text(tx - 2, 164, "Social Delas", 38, t['text'], 700, ls=-1)}
{text(tx, 190, "Venda de ingressos para uma festa real.", 16, t['muted'], 450)}
{''.join(rows)}
{''.join(chips)}
{phone}
"""
    write("project-delas", theme, svg(t, h, body, uid, title))


def security(theme):
    t, uid, h = THEMES[theme], "c", 420
    topics = ["fundamentos de redes", "segurança web · OWASP Top 10", "autenticação e sessões",
              "análise de vulnerabilidades", "Linux e terminal", "desenvolvimento seguro"]
    title = "Cibersegurança: estudando como as coisas quebram para construir sites que não quebrem. Foco: " + ", ".join(topics)
    tx, ty, tw, th = 404, 60, 456, 300
    lines = [
        ("prompt", "whoami"),
        ("out", "cayo · dev web e estudante de cibersegurança"),
        ("prompt", "cat estudos.txt"),
    ] + [("item", s) for s in topics]
    out, y = [], ty + 76
    for kind, s in lines:
        if kind == "prompt":
            out.append(f'<text x="{tx + 24}" y="{y}" font-size="14" class="mono"><tspan fill="{t["green"]}">➜</tspan>'
                       f'<tspan fill="{t["teal"]}" dx="8">~</tspan><tspan fill="{t["text"]}" dx="8">{escape(s)}</tspan></text>')
        elif kind == "out":
            out.append(text(tx + 24, y, s, 14, t["muted"], cls="mono"))
        else:
            out.append(f'<text x="{tx + 24}" y="{y}" font-size="14" class="mono"><tspan fill="{t["purple"]}">›</tspan>'
                       f'<tspan fill="{t["text"]}" dx="8">{escape(s)}</tspan></text>')
        y += 22 if kind != "out" else 30
    out.append(f'<text x="{tx + 24}" y="{y + 4}" font-size="14" class="mono"><tspan fill="{t["green"]}">➜</tspan>'
               f'<tspan fill="{t["teal"]}" dx="8">~</tspan></text>')
    out.append(f'<rect class="blink" x="{tx + 62}" y="{y - 10}" width="8" height="17" rx="1" fill="{t["text"]}"/>')
    body = f"""
{backdrop(t, h, uid, [(140, 330, 190, "green"), (760, 90, 200, "indigo"), (480, 400, 150, "teal")])}
{glass(t, uid, 24, 24, W - 48, h - 48, 26)}
{eyebrow(t, 60, 104, "Cibersegurança")}
{text(58, 148, "Aprendo como as", 30, t['text'], 700, ls=-0.8)}
{text(58, 186, "coisas quebram", 30, t['text'], 700, ls=-0.8)}
<text x="58" y="224" font-size="30" font-weight="700" fill="url(#accent{uid})" letter-spacing="-0.8">para construir melhor.</text>
{text(60, 270, "Cada site que entrego leva o que", 15.5, t['muted'])}
{text(60, 293, "aprendo sobre segurança: senhas", 15.5, t['muted'])}
{text(60, 316, "protegidas, dados validados e", 15.5, t['muted'])}
{text(60, 339, "nenhum segredo exposto.", 15.5, t['muted'])}
<g filter="url(#shadow{uid})"><rect x="{tx}" y="{ty}" width="{tw}" height="{th}" rx="16" fill="{t['term']}"/></g>
<rect x="{tx + .5}" y="{ty + .5}" width="{tw - 1}" height="{th - 1}" rx="15.5" fill="none" stroke="url(#rim{uid})"/>
{traffic_lights(tx + 22, ty + 22)}
{text(tx + tw / 2, ty + 27, "zsh — estudos", 12.5, t['muted'], 550, "middle")}
<line x1="{tx}" y1="{ty + 44}" x2="{tx + tw}" y2="{ty + 44}" stroke="{t['chip_rim']}"/>
{''.join(out)}
"""
    write("security", theme, svg(t, h, body, uid, title))


def approach(theme):
    t, uid, h = THEMES[theme], "a", 300
    title = ("Como eu trabalho: uso IA todos os dias e não escondo isso. Mas não fico no copiar e colar. "
             "Quando algo quebra, quero entender o motivo. Quando a IA erra, quero descobrir onde ela errou.")
    body = f"""
{backdrop(t, h, uid, [(110, 80, 160, "orange"), (800, 250, 190, "blue"), (460, 20, 120, "pink")])}
{glass(t, uid, 24, 24, W - 48, h - 48, 26)}
{eyebrow(t, 60, 84, "Como eu trabalho")}
<text x="58" y="134" font-size="32" font-weight="700" fill="url(#accent{uid})" letter-spacing="-0.8">Uso IA todos os dias, e não escondo isso.</text>
{text(60, 180, "Mas não fico no copiar e colar até funcionar.", 17, t['text'], 500)}
{text(60, 210, "Quando algo quebra, quero entender o motivo. Quando a IA erra,", 17, t['muted'])}
{text(60, 236, "quero descobrir onde ela errou. Ela encurta o caminho; o aprendizado é meu.", 17, t['muted'])}
"""
    write("approach", theme, svg(t, h, body, uid, title))


STACK = [  # (slug, nome, cor do fundo, cor do logo)
    ("html5", "HTML", "#E34F26", "#fff"), ("css3", "CSS", "#1572B6", "#fff"),
    ("javascript", "JavaScript", "#F7DF1E", "#1d1d1f"), ("typescript", "TypeScript", "#3178C6", "#fff"),
    ("react", "React", "#20232A", "#61DAFB"), ("nextdotjs", "Next.js", "#111111", "#fff"),
    ("tailwindcss", "Tailwind", "#0B1120", "#38BDF8"), ("nodedotjs", "Node.js", "#3C873A", "#fff"),
    ("postgresql", "Postgres", "#336791", "#fff"), ("prisma", "Prisma", "#2D3748", "#fff"),
    ("git", "Git", "#F05032", "#fff"), ("vercel", "Vercel", "#000000", "#fff"),
    ("linux", "Linux", "#FCC624", "#1d1d1f"),
]


def icon_path(slug):
    raw = (ICONS / f"{slug}.svg").read_text(encoding="utf-8")
    return re.search(r'<path d="([^"]+)"', raw).group(1)


def stack(theme):
    t, uid, h = THEMES[theme], "k", 250
    title = "Ferramentas: " + ", ".join(s[1] for s in STACK)
    size, gap = 50, 14
    total = len(STACK) * size + (len(STACK) - 1) * gap
    dx = (W - total) / 2
    dock_y = 110
    icons = []
    for i, (slug, name, bg, fg) in enumerate(STACK):
        x = dx + i * (size + gap)
        y = dock_y + 16
        r = size * 0.27
        rim = 'stroke="rgba(255,255,255,0.18)"' if bg.lower() in ("#000000", "#111111", "#0b1120", "#20232a") else ""
        icons.append(f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="{r}" fill="{bg}" {rim}/>'
                     f'<rect x="{x}" y="{y}" width="{size}" height="{size / 2}" rx="{r}" fill="rgba(255,255,255,0.12)"/>'
                     f'<g transform="translate({x + 12},{y + 12}) scale({26 / 24})"><path d="{icon_path(slug)}" fill="{fg}"/></g>')
        icons.append(text(x + size / 2, y + size + 26, name, 11.5, t["muted"], 550, "middle"))
    body = f"""
{backdrop(t, h, uid, [(200, 200, 160, "blue"), (700, 220, 170, "pink"), (450, 40, 120, "purple")])}
{eyebrow(t, W / 2, 56, "Ferramentas", "middle")}
{text(W / 2, 90, "O que eu uso no dia a dia", 26, t['text'], 700, "middle", ls=-0.6)}
{glass(t, uid, dx - 18, dock_y, total + 36, 108, 26)}
{''.join(icons)}
"""
    write("stack", theme, svg(t, h, body, uid, title))


if __name__ == "__main__":
    for th in THEMES:
        hero(th)
        button(th, "contato", "Peça seu site", True)
        button(th, "projeto", "Ver o projeto", False)
        services(th)
        project(th)
        project_delas(th)
        security(th)
        approach(th)
        stack(th)
    print("ok:", sorted(p.name for p in OUT.glob("*.svg")))
