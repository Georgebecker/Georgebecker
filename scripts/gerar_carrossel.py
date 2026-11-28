#!/usr/bin/env python3
"""
gerar_carrossel.py — transforma a pasta img/cursos em um carrossel animado.

O problema que este arquivo resolve: README do GitHub não tem JavaScript, então
carrossel de verdade (aquele que troca de imagem sozinho) não existe em Markdown.
A saída é um SVG animado: o GitHub exibe SVG como imagem, e dentro do SVG a
animação (SMIL) roda sozinha.

Duas armadilhas que este script resolve:

1. SVG carregado por <img> não pode buscar arquivo externo. Por isso cada imagem
   é redimensionada e EMBUTIDA em base64 dentro do próprio SVG — um arquivo só,
   versionado, sem depender de serviço nenhum.
2. Material de curso vem em qualquer formato: print horizontal, certificado
   quadrado, story 9:16. Esticar para caber distorce. Aqui cada imagem entra
   INTEIRA e centralizada sobre um fundo escuro fixo — a 9:16 continua
   legível e o quadro mantém o mesmo tamanho para todas.

Como usar (na raiz do repositório do perfil):

    python scripts/gerar_carrossel.py       # lê img/cursos e grava assets/cursos-carrossel.svg

O README é atualizado automaticamente entre as marcas:

    <!-- carrossel:inicio -->
    <!-- carrossel:fim -->

Sem imagem na pasta, o bloco fica vazio e o SVG antigo é removido — nada de
imagem quebrada no perfil.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import io
import re
import sys
from pathlib import Path

# Medidas do quadro: a largura da faixa do nome (1200) e o dobro da altura dela
# (2 x 130). Como o SVG usa width="100%", ele acompanha a largura da coluna do
# README e nunca "estoura" em tela pequena.
LARGURA = 1200
ALTURA = 260
MARGEM_VERTICAL = 8
INTERVALO = 5.0  # segundos que cada imagem fica visível
TRANSIÇÃO = 0.8  # segundos de esmaecimento entre uma imagem e outra
QUALIDADE_DA_FRENTE = 82

# Fundo fixo e escuro (mesma paleta do cabeçalho do perfil). Antes o fundo era a
# própria imagem desfocada: em certificado branco isso virava um cinza claro, que
# brigava com o tema escuro do GitHub. Cor fixa resolve para todos e ainda reduz
# o arquivo, porque cada slide passa a ter uma camada só.
COR_DO_FUNDO_INICIO = "#1a1b27"
COR_DO_FUNDO_FIM = "#3b4261"
COR_DA_MOLDURA = "#414868"
EXTENSOES = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp", ".pdf"}
PDF_DPI = 200  # resolução da rasterização: legível sem inflar o arquivo
TAMANHO_AVISO = 3 * 1024 * 1024  # 3 MB: acima disso o README fica pesado

RAIZ = Path(__file__).resolve().parents[1]
PASTA_PADRAO = RAIZ / "img" / "cursos"
ARQUIVO_PADRAO = RAIZ / "assets" / "cursos-carrossel.svg"
README_PADRAO = RAIZ / "README.md"
MARCA_INICIO = "<!-- carrossel:inicio -->"
MARCA_FIM = "<!-- carrossel:fim -->"
ALT = "Carrossel com imagens dos cursos em andamento"


def chave_natural(caminho: Path) -> list:
    """
    Ordena 1, 2, 10 como gente espera (e não 1, 10, 2).

    Entra: caminho do arquivo.
    Sai: lista que o sorted() compara, com pedaços numéricos viram inteiros.

    Sem isso, "curso2" vem depois de "curso10" e a ordem do carrossel fica
    esquisita sem ninguém entender por quê.
    """
    return [int(pedaço) if pedaço.isdigit() else pedaço.casefold() for pedaço in re.split(r"(\d+)", caminho.name)]


def listar_imagens(pasta: Path) -> list[Path]:
    """
    Lista as imagens da pasta, em ordem natural.

    Entra: pasta (normalmente img/cursos).
    Sai: lista de arquivos com extensão de imagem; vazia quando a pasta não existe.
    """
    if not pasta.is_dir():
        return []
    return sorted(
        (item for item in pasta.iterdir() if item.is_file() and item.suffix.casefold() in EXTENSOES),
        key=chave_natural,
    )


def _pdf_para_imagem(caminho: Path, pagina: int):
    """
    Rasteriza uma página do PDF e devolve como imagem do Pillow.

    Entra: caminho do PDF e o número da página (1 = primeira).
    Sai: imagem RGB pronta para o mesmo tratamento das fotos.

    Diário de bordo e certificado chegam muitas vezes em PDF. Converter aqui (em
    vez de pedir "exporte como PNG") mantém o caminho simples para quem usa: solta
    o arquivo e roda o script. O texto vira pixel na resolução de PDF_DPI — o
    suficiente para ler, sem inflar o SVG.
    """
    try:
        import fitz  # PyMuPDF
    except ImportError:
        raise SystemExit(
            "para ler PDF falta o PyMuPDF: rode  pip install -r requirements.txt"
        ) from None

    from PIL import Image

    with fitz.open(caminho) as documento:
        if pagina < 1 or pagina > documento.page_count:
            raise SystemExit(
                f"{caminho.name} tem {documento.page_count} página(s); "
                f"não existe a página {pagina}."
            )
        desenho = documento[pagina - 1].get_pixmap(dpi=PDF_DPI)
        return Image.frombytes("RGB", (desenho.width, desenho.height), desenho.samples)


def _para_rgb(imagem):
    """
    Garante uma imagem RGB, achatando transparência sobre o fundo escuro do tema.

    Entra: imagem do Pillow em qualquer modo (RGBA, P, L...).
    Sai: imagem RGB.
    """
    from PIL import Image

    if imagem.mode == "RGB":
        return imagem
    if imagem.mode in ("RGBA", "LA") or (imagem.mode == "P" and "transparency" in imagem.info):
        convertida = imagem.convert("RGBA")
        fundo = Image.new("RGB", convertida.size, (13, 17, 23))
        fundo.paste(convertida, mask=convertida.split()[-1])
        return fundo
    return imagem.convert("RGB")


def _jpeg(imagem, qualidade: int) -> bytes:
    """Serializa a imagem como JPEG (menor que PNG para foto) e devolve os bytes."""
    buffer = io.BytesIO()
    imagem.save(buffer, format="JPEG", quality=qualidade, optimize=True, progressive=True)
    return buffer.getvalue()


def preparar_slide(caminho: Path, pdf_pagina: int = 1) -> tuple[bytes, bytes, int, int]:
    """
    Prepara as duas camadas de uma imagem: fundo desfocado e foto inteira.

    Entra: caminho da imagem (ou PDF) e, para PDF, qual página usar.
    Sai: (frente_jpeg, largura_da_frente, altura_da_frente).

    A frente usa thumbnail(), que só encolhe e mantém a proporção — é o que
    impede distorção. Uma imagem 9:16 fica alta e estreita no meio do quadro; uma
    horizontal ocupa a largura toda. Nenhuma é cortada.

    Não há camada de fundo por imagem: o quadro tem fundo escuro fixo (ver
    montar_svg). Antes, o fundo desfocado de um certificado branco deixava a
    faixa cinza-clara, que brigava com o tema escuro do GitHub.

    Ao reabrir e salvar como JPEG, todo metadado (EXIF, GPS, nome do aparelho) é
    descartado: o SVG leva só os pixels, nada da ficha do arquivo original.
    """
    from PIL import Image, ImageOps

    if caminho.suffix.casefold() == ".pdf":
        imagem = _para_rgb(_pdf_para_imagem(caminho, pdf_pagina))
    else:
        with Image.open(caminho) as aberta:
            if getattr(aberta, "is_animated", False):
                aberta.seek(0)  # GIF/WEBP animado: usa o primeiro quadro
            imagem = _para_rgb(ImageOps.exif_transpose(aberta))

    # Frente: cabe inteira no quadro, sem ampliar (imagem pequena não vira borrão).
    frente = imagem.copy()
    frente.thumbnail((LARGURA, ALTURA - 2 * MARGEM_VERTICAL), Image.Resampling.LANCZOS)
    largura_frente, altura_frente = frente.size

    return (_jpeg(frente, QUALIDADE_DA_FRENTE), largura_frente, altura_frente)


def _tempos_da_animacao(indice: int, total: int) -> tuple[list[float], list[float]]:
    """
    Calcula quando cada slide aparece, fica e some.

    Entra: posição do slide (a partir de 0) e total de slides.
    Sai: (keyTimes, values) prontos para o <animate> do SVG.

    keyTimes são frações de 0 a 1 do ciclo inteiro; o primeiro slide já começa
    visível, senão o carrossel "pisca" vazio no primeiro instante.
    """
    duracao = total * INTERVALO
    meio = TRANSIÇÃO / 2
    aparece = (indice * INTERVALO - meio) / duracao
    visivel = (indice * INTERVALO + meio) / duracao
    comeca_a_sair = ((indice + 1) * INTERVALO - meio) / duracao
    sumiu = ((indice + 1) * INTERVALO + meio) / duracao

    if indice == 0:
        tempos = [0.0, comeca_a_sair, sumiu, 1.0]
        valores = [1.0, 1.0, 0.0, 0.0]
    else:
        tempos = [0.0, aparece, visivel, comeca_a_sair, sumiu, 1.0]
        valores = [0.0, 0.0, 1.0, 1.0, 0.0, 0.0]

    # Frações fora de [0,1] (primeiro e último slide) e repetidas viram lixo no
    # SVG: o navegador ignora a animação inteira se keyTimes não for crescente.
    tempos = [min(1.0, max(0.0, tempo)) for tempo in tempos]
    limpos_tempos: list[float] = []
    limpos_valores: list[float] = []
    for tempo, valor in zip(tempos, valores):
        if limpos_tempos and abs(tempo - limpos_tempos[-1]) < 1e-6:
            limpos_valores[-1] = valor
            continue
        limpos_tempos.append(tempo)
        limpos_valores.append(valor)

    return limpos_tempos, limpos_valores


def montar_svg(slides: list[tuple[bytes, int, int]]) -> str:
    """
    Monta o SVG animado com as imagens embutidas sobre fundo escuro fixo.

    Entra: lista de (frente, largura, altura) pronta por preparar_slide().
    Sai: texto do SVG.

    O fundo é um degradê escuro (a mesma paleta do cabeçalho) desenhado uma vez,
    atrás de todos os slides: garantia de que certificado branco não transforme a
    faixa em cinza-claro, e o arquivo fica menor porque não há camada de fundo
    repetida em cada slide.

    Cada slide é um grupo com opacidade animada; os grupos ficam empilhados e só
    um está visível por vez. É o jeito mais simples de "carrossel" que funciona
    dentro de <img> e não depende de JavaScript.
    """
    total = len(slides)
    duracao = f"{total * INTERVALO:g}s"
    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{LARGURA}" height="{ALTURA}" '
        f'viewBox="0 0 {LARGURA} {ALTURA}" role="img" aria-label="{ALT}">',
        f"<title>{ALT}</title>",
        "<defs>",
        '<linearGradient id="fundo" x1="0" y1="0" x2="1" y2="0">',
        f'<stop offset="0%" stop-color="{COR_DO_FUNDO_INICIO}"/>',
        f'<stop offset="100%" stop-color="{COR_DO_FUNDO_FIM}"/>',
        "</linearGradient>",
        f'<clipPath id="janela"><rect width="{LARGURA}" height="{ALTURA}" rx="14"/></clipPath>',
        "</defs>",
        f'<rect width="{LARGURA}" height="{ALTURA}" rx="14" fill="url(#fundo)"/>',
        f'<rect x="0.5" y="0.5" width="{LARGURA - 1}" height="{ALTURA - 1}" rx="14" '
        f'fill="none" stroke="{COR_DA_MOLDURA}"/>',
        '<g clip-path="url(#janela)">',
    ]

    for indice, (frente, largura_frente, altura_frente) in enumerate(slides):
        tempos, valores = _tempos_da_animacao(indice, total)
        key_times = ";".join(f"{tempo:.5f}".rstrip("0").rstrip(".") for tempo in tempos)
        values = ";".join(f"{valor:g}" for valor in valores)
        x = (LARGURA - largura_frente) // 2
        y = (ALTURA - altura_frente) // 2
        partes.extend(
            [
                f'<g opacity="{1 if indice == 0 else 0}">',
                f'<animate attributeName="opacity" dur="{duracao}" repeatCount="indefinite" '
                f'keyTimes="{key_times}" values="{values}"/>',
                f'<image href="data:image/jpeg;base64,{base64.b64encode(frente).decode()}" '
                f'x="{x}" y="{y}" width="{largura_frente}" height="{altura_frente}"/>',
                "</g>",
            ]
        )

    partes.extend(["</g>", "</svg>", ""])
    return "\n".join(partes)


def atualizar_readme(caminho: Path, referencia: str) -> bool:
    """
    Coloca (ou remove) a tag <img> do carrossel entre as marcas do README.

    Entra: caminho do README e a referência do SVG ("" remove o bloco).
    Sai: True quando o arquivo mudou; False quando já estava assim.

    As marcas existem para o script ser idempotente: rodar duas vezes não
    duplica imagem, e apagar todas as imagens da pasta limpa o README.
    """
    if not caminho.is_file():
        return False

    texto = caminho.read_text(encoding="utf-8")
    if MARCA_INICIO not in texto or MARCA_FIM not in texto:
        return False

    bloco = f'<img width="100%" src="{referencia}" alt="{ALT}">' if referencia else ""
    inicio = texto.index(MARCA_INICIO) + len(MARCA_INICIO)
    fim = texto.index(MARCA_FIM)
    novo = texto[:inicio] + ("\n" + bloco + "\n" if bloco else "\n") + texto[fim:]
    if novo == texto:
        return False
    caminho.write_text(novo, encoding="utf-8")
    return True


def main(argv: list[str] | None = None) -> int:
    """
    Interface de linha de comando.

    Entra: argumentos (padrão: os do terminal).
    Sai: 0 quando gerou (ou quando não havia imagem), 1 quando faltou o Pillow.
    """
    parser = argparse.ArgumentParser(
        prog="gerar_carrossel.py",
        description="Gera assets/cursos-carrossel.svg a partir das imagens de img/cursos.",
    )
    parser.add_argument("--entrada", default=str(PASTA_PADRAO), help="pasta com as imagens")
    parser.add_argument("--saida", default=str(ARQUIVO_PADRAO), help="arquivo SVG gerado")
    parser.add_argument("--readme", default=str(README_PADRAO), help="README a atualizar")
    parser.add_argument(
        "--pdf-pagina",
        type=int,
        default=1,
        help="página do PDF a usar (padrão: 1)",
    )
    args = parser.parse_args(argv)

    pasta = Path(args.entrada)
    destino = Path(args.saida)
    readme = Path(args.readme)

    try:
        from PIL import Image  # noqa: F401
    except ImportError:
        print("falta o Pillow: rode  pip install -r requirements.txt", file=sys.stderr)
        return 1

    imagens = listar_imagens(pasta)
    if not imagens:
        for antigo in destino.parent.glob(f"{destino.stem}-*.svg"):
            antigo.unlink()
        if destino.exists():
            destino.unlink()
        atualizar_readme(readme, "")
        print(f"nenhuma imagem em {pasta}: carrossel removido do README")
        return 0

    print(
        "aviso: estas imagens vao para o repositorio PUBLICO (o SVG embute os pixels). "
        "Use so material seu; EXIF e metadados sao descartados na conversao.",
        file=sys.stderr,
    )
    slides = [preparar_slide(caminho, args.pdf_pagina) for caminho in imagens]
    conteudo = montar_svg(slides)

    # O GitHub serve a imagem por um proxy que cacheia pelo CAMINHO do arquivo: com
    # o mesmo nome, a página continua mostrando a versão antiga por horas (query
    # string não vence esse cache). Por isso a versão entra no nome do arquivo — o
    # caminho muda exatamente quando o conteúdo muda.
    versao = hashlib.sha256(conteudo.encode("utf-8")).hexdigest()[:8]
    base = destino.with_suffix("")
    destino = base.with_name(f"{base.name}-{versao}{destino.suffix or '.svg'}")

    destino.parent.mkdir(parents=True, exist_ok=True)
    for antigo in base.parent.glob(f"{base.name}-*{destino.suffix or '.svg'}"):
        if antigo.name != destino.name:
            antigo.unlink()
    if base.with_suffix(".svg").exists():
        base.with_suffix(".svg").unlink()

    destino.write_text(conteudo, encoding="utf-8")

    referencia = destino.relative_to(readme.parent).as_posix()
    mudou = atualizar_readme(readme, referencia)
    tamanho = destino.stat().st_size
    print(f"carrossel: {len(slides)} imagem(ns) -> {destino} ({tamanho / 1024:.0f} KB)")
    print(f"README: {'atualizado' if mudou else 'já estava atualizado'} ({referencia})")
    if tamanho > TAMANHO_AVISO:
        print(
            f"aviso: o SVG passou de {TAMANHO_AVISO // (1024 * 1024)} MB; "
            "considere menos imagens ou arquivos menores.",
            file=sys.stderr,
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
