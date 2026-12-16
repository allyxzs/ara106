#!/usr/bin/env python3
"""Gera assets/print.png e assets/demo.gif do ARA 106 (só PIL).

Cena: preto com verde-lima neon — janela de terminal de vidro como
herói (prompt, comandos e explicações reais da demo), chips de
comandos e conquistas ao lado. No GIF, as linhas da sessão aparecem
uma a uma, como se alguém estivesse digitando. Determinístico.
"""
import os

from PIL import Image, ImageDraw, ImageFont

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ASSETS = os.path.join(RAIZ, "assets")
W, H = 960, 540

SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
MONO_B = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"

LIMA = (163, 230, 53)
LIMA_CLARO = (217, 249, 157)
TEXTO = (236, 252, 203)
SUAVE = (163, 177, 138)
VIDRO = (18, 26, 14)

# (prompt+comando, saída, explicação) — sessão real da demo, resumida
LINHAS = [
    ("voce@ara106:~$ pwd", "/home/voce", "onde você está agora"),
    ("voce@ara106:~$ ls", "documentos/  fotos/  projetos/  boas-vindas.txt",
     "pastas terminam com /"),
    ("voce@ara106:~$ cd documentos", "", "entrou na pasta documentos"),
    ("voce@ara106:~/documentos$ grep cenoura receita-de-bolo.txt",
     "Bolo de cenoura · 3 cenouras médias", "linhas com a palavra procurada"),
    ("voce@ara106:~$ mkdir treino", "", "pasta nova criada"),
    ("voce@ara106:~$ echo meu primeiro arquivo > treino/ola.txt", "",
     "texto gravado no arquivo"),
]
CHIPS = ["pwd", "ls", "cd", "cat", "echo", "mkdir", "grep", "tree", "help"]
CONQUISTAS = ["Primeiros passos", "Olhar ao redor", "Entrar e sair",
              "Leitor", "Construtor", "Escritor", "Detetive", "Encanador"]


def fonte(caminho, tamanho):
    return ImageFont.truetype(caminho, tamanho)


def cena(visiveis=len(LINHAS), cursor=True):
    img = Image.new("RGB", (W, H), (5, 8, 5))
    d = ImageDraw.Draw(img, "RGBA")
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=(int(3 + 4 * t), int(6 + 8 * t), int(4 + 3 * t)))
    d.ellipse([640, -280, 1180, 190], fill=(26, 46, 5))
    d.ellipse([-240, 340, 300, 780], fill=(20, 36, 10))

    d.rounded_rectangle([28, 24, 80, 76], radius=15, fill=(10, 18, 10),
                        outline=LIMA, width=2)
    d.text((54, 50), ">_", font=fonte(MONO_B, 22), fill=LIMA, anchor="mm")
    d.text((96, 38), "ARA 106 · Terminal Amigável", font=fonte(SANS_B, 25), fill=TEXTO)
    d.text((96, 68), "Primeiros comandos e confiança na linha de comando",
           font=fonte(SANS, 15), fill=SUAVE)
    d.rounded_rectangle([712, 34, 932, 66], radius=16, fill=LIMA + (22,), outline=LIMA)
    d.text((822, 50), "quintal seguro · 127.0.0.1:1060", font=fonte(SANS, 12.5),
           fill=LIMA_CLARO, anchor="mm")

    # Janela de terminal de vidro (herói)
    d.rounded_rectangle([28, 96, 640, 512], radius=22, fill=VIDRO + (190,),
                        outline=LIMA + (70,), width=1)
    d.rounded_rectangle([28, 96, 640, 140], radius=22, fill=(255, 255, 255, 10))
    d.rectangle([28, 122, 640, 140], fill=(255, 255, 255, 10))
    for i, cor in enumerate([LIMA, (54, 83, 20), (54, 83, 20)]):
        d.ellipse([48 + i * 24, 110, 60 + i * 24, 122], fill=cor)
    d.text((140, 118), "voce@ara106 — quintal seguro", font=fonte(MONO, 13),
           fill=SUAVE, anchor="lm")
    y = 158
    for comando, saida, explica in LINHAS[:visiveis]:
        prompt, _, resto = comando.partition("$ ")
        d.text((48, y), prompt + "$", font=fonte(MONO_B, 13.5), fill=LIMA)
        largura = d.textlength(prompt + "$ ", font=fonte(MONO_B, 13.5))
        d.text((48 + largura, y), resto, font=fonte(MONO, 13.5), fill=(247, 254, 231))
        y += 21
        if saida:
            d.text((48, y), saida, font=fonte(MONO, 13), fill=LIMA_CLARO)
            y += 21
        d.text((48, y), "↳ " + explica, font=fonte(SANS, 12), fill=(132, 204, 22))
        y += 30
    if cursor:
        d.text((48, y), "voce@ara106:~$", font=fonte(MONO_B, 13.5), fill=LIMA)
        d.rectangle([196, y + 2, 206, y + 18], fill=LIMA)

    # Lateral: números, chips, conquistas
    for i, (valor, rotulo) in enumerate([("11", "comandos na demo"), ("8/8", "conquistas")]):
        x0 = 660 + i * 142
        d.rounded_rectangle([x0, 96, x0 + 132, 166], radius=18, fill=VIDRO + (170,),
                            outline=LIMA + (60,))
        d.text((x0 + 16, 112), valor, font=fonte(SANS_B, 30), fill=LIMA)
        d.text((x0 + 16, 146), rotulo, font=fonte(SANS, 11), fill=SUAVE)
    d.rounded_rectangle([660, 180, 932, 320], radius=20, fill=VIDRO + (170,),
                        outline=LIMA + (60,))
    d.text((680, 198), "Chips de comandos", font=fonte(SANS_B, 15), fill=LIMA_CLARO)
    x, y = 680, 228
    for chip in CHIPS:
        largura = 30 + len(chip) * 9
        if x + largura > 916:
            x, y = 680, y + 40
        d.rounded_rectangle([x, y, x + largura, y + 30], radius=15,
                            fill=LIMA + (24,), outline=LIMA + (110,))
        d.text((x + largura / 2, y + 15), chip, font=fonte(MONO, 13),
               fill=LIMA_CLARO, anchor="mm")
        x += largura + 9
    d.rounded_rectangle([660, 334, 932, 512], radius=20, fill=VIDRO + (170,),
                        outline=LIMA + (60,))
    d.text((680, 350), "Conquistas", font=fonte(SANS_B, 15), fill=LIMA_CLARO)
    for i, nome in enumerate(CONQUISTAS):
        cy = 382 + i * 16
        d.ellipse([680, cy - 6, 692, cy + 6], fill=LIMA)
        d.text((686, cy), "★", font=fonte(SANS, 8), fill=(10, 20, 3), anchor="mm")
        d.text((700, cy), nome, font=fonte(SANS, 12), fill=TEXTO, anchor="lm")
    return img


def main():
    os.makedirs(ASSETS, exist_ok=True)
    cena().save(os.path.join(ASSETS, "print.png"))
    quadros = [cena(visiveis=n) for n in range(1, len(LINHAS) + 1)]
    quadros += [cena(cursor=False), cena()]
    quadros[0].save(os.path.join(ASSETS, "demo.gif"), save_all=True,
                    append_images=quadros[1:], duration=650, loop=0)
    print(f"print.png e demo.gif ({len(quadros)} quadros) em {ASSETS}")


if __name__ == "__main__":
    main()
