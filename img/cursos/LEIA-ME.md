# Imagens dos cursos → carrossel do README

Esta pasta é a **entrada**. Solte aqui as imagens dos cursos (certificado, print da
aula, badge da plataforma) e rode, na raiz do repositório:

```powershell
python scripts/gerar_carrossel.py
```

O script faz o resto:

1. lê todas as imagens desta pasta, em **ordem natural** (1, 2, 10 — não 1, 10, 2);
2. deixa cada uma **inteira e sem distorção** dentro de um quadro de 1200×260;
3. grava `assets/cursos-carrossel-<hash>.svg` (com as imagens embutidas; o hash
   muda quando o conteúdo muda, e as versões antigas são apagadas);
4. atualiza o bloco `carrossel:inicio` / `carrossel:fim` do `README.md`.

## O que aceita

`.png`, `.jpg`, `.jpeg`, `.webp`, `.gif` (primeiro quadro), `.bmp` e **`.pdf`**
(a página 1 é rasterizada em 200 dpi; use `--pdf-pagina N` para escolher outra).

Não há tamanho obrigatório: horizontal, quadrada ou **9:16** funcionam. A imagem
9:16 aparece alta e centralizada, sobre um **fundo escuro fixo** (a mesma paleta do
cabeçalho) — é o que evita esticar ou cortar o conteúdo e mantém o quadro coerente
com o tema escuro do GitHub.

## Só as suas imagens

O carrossel é gerado **na sua máquina** e as imagens são embutidas no SVG em
base64. Isso significa duas coisas:

- **nada é enviado a serviço nenhum** durante a geração;
- ao dar `git push`, essas imagens passam a ser **públicas** com o repositório.

Use somente material seu (certificado, diploma, print da sua aula). Metadados do
arquivo — EXIF, GPS, modelo do celular, autor do PDF — **não** vão para o SVG:
a conversão recria a imagem só com os pixels. Ainda assim, confira o conteúdo da
imagem antes de publicar: pixel de tela não se mascara sozinho.

## Ordem e legenda

- A ordem é pelo **nome do arquivo**. Renomeie com número na frente
  (`01-python.png`, `02-sql.png`) para controlar a sequência.
- O carrossel não escreve texto: se a imagem não tem o nome do curso visível,
  o nome do arquivo não aparece no README. Prefira prints que já tragam o nome.

## Para publicar

```powershell
python scripts/gerar_carrossel.py
git add assets/cursos-carrossel.svg README.md
git commit -m "Perfil: cursos no carrossel"
git push
```

**Os originais não vão para o git** (estão no `.gitignore`): só o SVG publicado.
São 18 MB de PDFs contra 340 KB do carrossel pronto — e o PDF carrega metadados
que o SVG não carrega. Se você quiser versionar as imagens também, remova o bloco
`img/cursos/*` do `.gitignore`.

Sem imagem nesta pasta, o script **remove** o carrossel do README — nada de
imagem quebrada no perfil.
