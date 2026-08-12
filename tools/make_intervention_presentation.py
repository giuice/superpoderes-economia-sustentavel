from pathlib import Path
from textwrap import wrap

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps


ROOT = Path(__file__).resolve().parents[1]
PHOTO_DIR = Path("/home/giuice/Downloads/superpoderes")
OUT_DIR = ROOT / "docs" / "apresentacao-intervencao"
SLIDES_DIR = OUT_DIR / "slides"

W, H = 1920, 1080

FONT_DIR = Path("/usr/share/fonts/TTF")
FONT = FONT_DIR / "DejaVuSans.ttf"
FONT_BOLD = FONT_DIR / "DejaVuSans-Bold.ttf"

COLORS = {
    "ink": (24, 29, 38),
    "muted": (86, 96, 115),
    "paper": (248, 246, 242),
    "white": (255, 255, 255),
    "blue": (31, 93, 178),
    "cyan": (36, 155, 188),
    "magenta": (179, 63, 132),
    "yellow": (245, 180, 63),
    "green": (75, 148, 105),
}


def font(size, bold=False):
    return ImageFont.truetype(str(FONT_BOLD if bold else FONT), size)


def load_photo(name):
    image = Image.open(PHOTO_DIR / name).convert("RGB")
    return ImageOps.exif_transpose(image)


def cover_crop(image, box):
    target_w, target_h = box[2] - box[0], box[3] - box[1]
    img = image.copy()
    ratio = max(target_w / img.width, target_h / img.height)
    img = img.resize((int(img.width * ratio), int(img.height * ratio)), Image.LANCZOS)
    left = (img.width - target_w) // 2
    top = (img.height - target_h) // 2
    return img.crop((left, top, left + target_w, top + target_h))


def gradient():
    img = Image.new("RGB", (W, H), COLORS["paper"])
    px = img.load()
    for y in range(H):
        for x in range(W):
            t = (x / W) * 0.65 + (y / H) * 0.35
            r = int(248 * (1 - t) + 232 * t)
            g = int(246 * (1 - t) + 241 * t)
            b = int(242 * (1 - t) + 250 * t)
            px[x, y] = (r, g, b)
    return img


def new_slide(title=None, subtitle=None):
    slide = gradient()
    draw = ImageDraw.Draw(slide)
    draw.rectangle((0, 0, W, 18), fill=COLORS["blue"])
    draw.rectangle((0, 18, W, 28), fill=COLORS["yellow"])
    if title:
        draw.text((110, 88), title, fill=COLORS["ink"], font=font(66, True))
    if subtitle:
        draw.text((112, 170), subtitle, fill=COLORS["muted"], font=font(34))
    return slide, draw


def paragraph(draw, xy, text, size=35, fill=None, width=44, line_gap=14):
    fill = fill or COLORS["ink"]
    x, y = xy
    fnt = font(size)
    for line in text.split("\n"):
        lines = wrap(line, width=width) if line else [""]
        for piece in lines:
            draw.text((x, y), piece, fill=fill, font=fnt)
            y += size + line_gap
        y += 10
    return y


def bullet_list(draw, xy, items, size=34, width=50, gap=24):
    x, y = xy
    fnt = font(size)
    for item in items:
        lines = wrap(item, width=width)
        draw.ellipse((x, y + 15, x + 14, y + 29), fill=COLORS["cyan"])
        draw.text((x + 34, y), lines[0], fill=COLORS["ink"], font=fnt)
        y += size + 10
        for line in lines[1:]:
            draw.text((x + 34, y), line, fill=COLORS["ink"], font=fnt)
            y += size + 10
        y += gap
    return y


def card(draw, box, title, body, color):
    draw.rounded_rectangle(box, radius=22, fill=COLORS["white"], outline=(220, 224, 232), width=3)
    x1, y1, x2, _ = box
    draw.rectangle((x1, y1, x1 + 18, box[3]), fill=color)
    draw.text((x1 + 48, y1 + 36), title, fill=COLORS["ink"], font=font(38, True))
    paragraph(draw, (x1 + 48, y1 + 96), body, size=28, width=30, fill=COLORS["muted"], line_gap=10)


def add_footer(draw, n):
    draw.text((110, 1018), f"Superpoderes | Intervenção de extensão | Slide {n}", fill=(115, 124, 140), font=font(24))


def slide_cover():
    photo = load_photo("27aafb41-ad94-4007-901a-cfbf8d778617.jpeg")
    slide = cover_crop(photo, (0, 0, W, H)).filter(ImageFilter.GaussianBlur(1.2))
    overlay = Image.new("RGBA", (W, H), (14, 18, 30, 110))
    slide = Image.alpha_composite(slide.convert("RGBA"), overlay)
    draw = ImageDraw.Draw(slide)
    draw.rectangle((0, 0, W, 28), fill=COLORS["yellow"])
    draw.text((110, 150), "Superpoderes", fill=COLORS["white"], font=font(92, True))
    draw.text((114, 260), "Aprendendo o básico pra lidar com IA", fill=(240, 246, 255), font=font(46))
    paragraph(
        draw,
        (116, 390),
        "Apresentação dos aprendizados da intervenção realizada em 16/04/2026, no CEDEC / Externato Nossa Senhora de Lourdes.",
        size=36,
        fill=(245, 246, 250),
        width=56,
    )
    draw.rounded_rectangle((112, 820, 940, 910), radius=20, fill=(255, 255, 255, 225))
    draw.text((145, 842), "ODS 4 - Educação de qualidade", fill=COLORS["ink"], font=font(34, True))
    return slide.convert("RGB")


def slide_problem():
    slide, draw = new_slide("Problema inicial", "Baixo letramento digital no uso de inteligência artificial")
    bullet_list(
        draw,
        (120, 285),
        [
            "Muitas pessoas já ouviram falar de IA, mas não sabem como pedir bem.",
            "Pedidos vagos geram respostas fracas e aumentam a frustração.",
            "Professores, estudantes, trabalhadores e pequenos empreendedores precisam de exemplos simples, ligados ao cotidiano.",
            "A intervenção foi pensada como uma oficina prática, não como palestra técnica.",
        ],
        width=58,
    )
    photo = cover_crop(load_photo("7148ad99-a891-4f24-8305-345a9d01bf74.jpeg"), (1180, 250, 1780, 930))
    slide.paste(photo, (1180, 250))
    draw.rounded_rectangle((1180, 250, 1780, 930), radius=26, outline=COLORS["blue"], width=6)
    add_footer(draw, 2)
    return slide


def slide_action():
    slide, draw = new_slide("A intervenção", "Oficina presencial com exemplos, demonstração ao vivo e conversa com o público")
    card(draw, (110, 285, 610, 790), "Onde", "CEDEC / Externato Nossa Senhora de Lourdes, com participação da comunidade local.", COLORS["blue"])
    card(draw, (710, 285, 1210, 790), "Quando", "16 de abril de 2026, às 19h30, em formato presencial.", COLORS["magenta"])
    card(draw, (1310, 285, 1810, 790), "Como", "Apresentação em HTML, exemplos projetados e material de apoio para continuar praticando.", COLORS["green"])
    add_footer(draw, 3)
    return slide


def slide_method():
    slide, draw = new_slide("Método apresentado", "Três técnicas simples para melhorar a conversa com a IA")
    card(draw, (110, 285, 610, 825), "1. Dê contexto", "Antes de pedir o resultado, explique o objetivo, o público, a situação e o tom desejado.", COLORS["blue"])
    card(draw, (710, 285, 1210, 825), "2. Seja específico", "Defina formato, tamanho, linguagem, limites e critério de qualidade.", COLORS["yellow"])
    card(draw, (1310, 285, 1810, 825), "3. Itere", "Explore, planeje e execute em etapas. A IA rende mais quando o processo é guiado.", COLORS["magenta"])
    add_footer(draw, 4)
    return slide


def slide_photos():
    slide, draw = new_slide("Registro da ação", "Fotos da oficina mostram apresentação, público e demonstrações ao vivo")
    names = [
        "39eaa504-4097-4f83-9873-fd5390cf68b0.jpeg",
        "3de6f352-1ce2-49fe-98c8-2c0639e3bae1.jpeg",
        "41255c6d-8785-45ab-8aa7-0fdcd3bd44ec.jpeg",
        "ae589212-cd47-4aca-968e-49e44bd27487.jpeg",
    ]
    boxes = [(110, 260, 540, 905), (580, 260, 1010, 905), (1050, 260, 1480, 905), (1520, 260, 1810, 905)]
    for name, box in zip(names, boxes):
        im = cover_crop(load_photo(name), box)
        slide.paste(im, (box[0], box[1]))
        draw.rounded_rectangle(box, radius=22, outline=COLORS["white"], width=8)
    add_footer(draw, 5)
    return slide


def slide_feedback():
    slide, draw = new_slide("O que apareceu na prática", "Reações observadas durante a oficina")
    bullet_list(
        draw,
        (120, 275),
        [
            "Gostos: exemplos concretos, comparação entre pedido vago e pedido bem formulado, e demonstração ao vivo.",
            "Dúvidas: uso da IA para aulas, estudos, mensagens, pequenos negócios e organização de ideias.",
            "Crítica principal: o tempo foi curto para prática individual.",
            "Percepção: a qualidade da resposta muda muito quando a pessoa aprende a formular melhor o pedido.",
        ],
        width=60,
    )
    photo = cover_crop(load_photo("acc6bd06-e0d1-4776-8965-116e7c789461.jpeg"), (1240, 290, 1770, 910))
    slide.paste(photo, (1240, 290))
    draw.rounded_rectangle((1240, 290, 1770, 910), radius=26, outline=COLORS["cyan"], width=6)
    add_footer(draw, 6)
    return slide


def slide_results():
    slide, draw = new_slide("Conclusões", "A intervenção respondeu ao problema inicial de forma direta")
    paragraph(
        draw,
        (125, 280),
        "A principal conclusão é que muitas pessoas não rejeitam a IA. Elas precisam de orientação simples, exemplos próximos e tempo para experimentar.",
        size=40,
        width=62,
    )
    bullet_list(
        draw,
        (130, 520),
        [
            "A oficina reduziu a distância entre a tecnologia e o cotidiano dos participantes.",
            "O método ensinado transformou uma ferramenta abstrata em um procedimento que qualquer iniciante consegue repetir.",
            "O tema se conecta ao ODS 4 porque trabalha letramento digital e aprendizagem ao longo da vida.",
        ],
        size=34,
        width=72,
    )
    add_footer(draw, 7)
    return slide


def slide_next():
    slide, draw = new_slide("Próximos passos", "Como aperfeiçoar futuras ações")
    bullet_list(
        draw,
        (120, 285),
        [
            "Reservar mais tempo para cada participante testar prompts no próprio celular.",
            "Criar exercícios guiados por área: educação, pequenos negócios e organização pessoal.",
            "Entregar uma lista curta de prompts prontos para prática depois da oficina.",
            "Repetir a ação em outros grupos da comunidade, mantendo linguagem simples e exemplos locais.",
        ],
        width=62,
    )
    photo = cover_crop(load_photo("ed1b7276-fa1f-4dcb-ad4a-60710b42be27.jpeg"), (1240, 270, 1770, 920))
    slide.paste(photo, (1240, 270))
    draw.rounded_rectangle((1240, 270, 1770, 920), radius=26, outline=COLORS["magenta"], width=6)
    add_footer(draw, 8)
    return slide


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    SLIDES_DIR.mkdir(parents=True, exist_ok=True)
    slides = [
        slide_cover(),
        slide_problem(),
        slide_action(),
        slide_method(),
        slide_photos(),
        slide_feedback(),
        slide_results(),
        slide_next(),
    ]
    paths = []
    for idx, slide in enumerate(slides, 1):
        path = SLIDES_DIR / f"slide-{idx:02d}.png"
        slide.save(path)
        paths.append(path)
    pdf_path = OUT_DIR / "apresentacao-superpoderes-intervencao.pdf"
    slides[0].save(pdf_path, save_all=True, append_images=slides[1:], resolution=150.0)
    print(pdf_path)


if __name__ == "__main__":
    main()
