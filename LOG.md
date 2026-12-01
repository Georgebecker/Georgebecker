# LOG de ações

Registro do que foi executado neste repositório: comando, resultado e o que mudou.
Serve para responder "o que aconteceu aqui?" sem depender de memória — e para
desfazer com precisão quando o resultado não agradar.

Cada entrada tem data, o comando executado, a saída resumida e o efeito real nos
arquivos. Nada é registrado como concluído antes de ser conferido.

---

## 2026-12-01 19:05 — seção de transparência enxuta

- **Por quê:** pedido do dono — a seção estava longa e repetia ideia em frases
  compridas.
- **Antes/depois:** 8 itens → **5**, sem perder fato: cards de terceiros e cabeçalho
  próprio; só públicos e licença do `projetoavaliativo`; estágio de cada projeto e
  números datados (fundidos); um clique só no cabeçalho; sites com template e sem SLA
  (fundidos).
- **Também conferido nesta passada:** visitantes em **281** (komarev HTTP 200),
  troféus HTTP 200, linguagens com os mesmos bytes de 18:45, CI de `brasil_saude`
  (28/11) e `selic-ipca-tracker` (26/10) em `success`.
- **Arquivos:** `README.md`, `LOG.md`.

## 2026-12-01 18:45 — perfil com o 18º repositório e números refeitos

- **Fonte:** API do GitHub (`/users/Georgebecker`, `/repos`, `/languages`), lida
  nesta data.
- **Mudou desde 27/11:** 17 → **18 repositórios públicos**, 4 → **5 seguidores**;
  estrelas seguem **11**. Entrou o `projetoavaliativo`, criado em 01/12: pipeline
  Medallion (Raw → Silver → Gold) das Viagens a Serviço do Governo Federal, em
  PostgreSQL, com notebook de análise e sete topics aplicados.
- **Linguagens refeitas** (soma de bytes dos 18 repositórios): Python 75,6% ·
  HTML 11,8% · TypeScript 2,7% · JavaScript 2,6% · Shell 1,8% · Jupyter 1,7% ·
  demais 3,8%. A queda do Jupyter (31,2% → 1,7%) confirma que o GitHub reindexou o
  material do professor: `sql_sctec` hoje só devolve Python, Shell e PowerShell.
- **Afirmações corrigidas por conferência no código-fonte:** `PerfilAdaptativo`
  passou de três para **seis templates** (+130 tecnologias); `bot-indicadores` tem
  **6 arquivos de teste**, não 9.
- **Novo item de transparência:** o `projetoavaliativo` é público, mas com licença
  de direitos reservados — não é material livre para cópia.
- **Imagens:** `scripts/conferir_imagens.ps1` conferiu as **44 URLs**, todas HTTP 200.
- **Arquivos:** `README.md`, `LOG.md`. Backup em
  `backups/README_georgebecker_2026-12-01_184057.md`.

## 2026-11-28 01:12 — cache do proxy: versão no nome do arquivo

- **Problema:** o `README` apontava para `assets/cursos-carrossel.svg`; mesmo depois
  de regenerar com fundo escuro, a página continuou mostrando o fundo claro. O
  `?v=` na URL **não** resolve: o proxy do GitHub (`/raw/`) cacheia pelo caminho.
- **Correção:** o SVG passa a sair como `assets/cursos-carrossel-<hash>.svg`; o hash
  vem do conteúdo, então muda exatamente quando o carrossel muda. Versões antigas
  são apagadas na mesma execução.
- **Conferido no ar:** `<img src="/Georgebecker/Georgebecker/raw/main/assets/cursos-carrossel-669cba3c.svg">`
  e captura da página com o degradê escuro.

## 2026-11-28 01:10 — fundo do carrossel: escuro fixo, e-mail só como link

- **Fundo:** saiu o fundo desfocado de cada imagem (certificado branco virava faixa
  cinza-clara). Entrou um degradê fixo `#1a1b27 → #3b4261` com moldura `#414868`,
  desenhado uma vez atrás de todos os slides. Efeito colateral bom: 346 KB → 328 KB
  e uma camada de imagem por slide em vez de duas.
- **Cabeçalho:** os selos do topo viraram `<img>` (não clicáveis). O único link é o
  **e-mail**, em HTML (`<a href="mailto:…"><img …></a>`) — Markdown dentro do bloco
  `<div>` não era interpretado e aparecia como texto cru.
- **Teste:** dois frames do SVG (slides 1 e 4) conferidos em perfis de Chrome novos.

## 2026-11-28 01:05 — carrossel de cursos: 22 certificados publicados

- **Entrada:** `D:\Projetos\PerfilAdaptativo\img` (material do próprio dono do perfil).
- **Curadoria antes de gerar:** removidas as duplicatas (PDF + JPG convertido do
  mesmo documento, `Certificate_page-0001 (1).jpg`, `Conquistas (2).pdf` e a
  miniatura `CERTIFICADO.png`); **excluído o histórico escolar** (`RVHE.pdf`), por
  ser documento acadêmico com matrícula e notas, não certificado de curso.
- **Comando:** `python scripts/gerar_carrossel.py` → 22 slides, 338 KB, 8 s.
- **Teste antes de publicar:** renderização conferida em 1, 2, 4, 8, 14, 18 e 22
  slides (9:16, horizontal, quadrado e PDF), em perfis de Chrome separados.
- **Peso:** originais somam 17,9 MB e ficam **fora do git**; publica-se só o SVG.
- **Publicação:** commit com `assets/cursos-carrossel.svg` + `README.md`.

## 2026-11-28 00:52 — carrossel de cursos: geração executada sem imagens

- **Comando:** `python scripts/gerar_carrossel.py`
- **Saída:** `nenhuma imagem em img/cursos: carrossel removido do README`
- **Efeito no repositório:** nenhum. `assets/cursos-carrossel.svg` não existe e o
  bloco `carrossel:inicio` / `carrossel:fim` está vazio — o perfil não mostra
  imagem quebrada.
- **Por que rodar mesmo sem imagem:** prova que o caminho vazio funciona e deixa o
  README no estado seguro (sem `<img>` apontando para arquivo inexistente).
- **Próximo passo:** colocar as imagens (PNG, JPG, WEBP, GIF ou PDF) em
  `img/cursos/` e rodar o mesmo comando.

## 2026-11-28 00:44 — carrossel de cursos: infraestrutura publicada

- **Arquivos:** `scripts/gerar_carrossel.py`, `img/cursos/LEIA-ME.md`,
  `requirements.txt`, marcas no `README.md` e seção no `COMO_PUBLICAR.md`.
- **Commit:** `6018e3c` — *Perfil: carrossel de cursos gerado de img/cursos, com
  conversao de PDF*.
- **Teste feito antes de publicar:** quatro arquivos fictícios (horizontal
  1600×900, 9:16 1080×1920, quadrado 800×800 e um PDF A4) geraram 4 slides, 4
  animações, 18 KB; renderização conferida em três instantes. Os arquivos de teste
  foram apagados — nenhuma imagem fictícia entrou no repositório.

---

## Como publicar (rotina)

```powershell
cd <pasta do repositório>
python scripts/gerar_carrossel.py
git add img/cursos assets/cursos-carrossel.svg README.md LOG.md
git commit -m "Perfil: cursos no carrossel"
git push
```

## Como desfazer

| Situação | Como voltar |
|---|---|
| Carrossel gerado, mas não gostei | apagar as imagens de `img/cursos/`, rodar `python scripts/gerar_carrossel.py` e publicar — o bloco volta a ficar vazio |
| Publiquei e quero o README anterior | restaurar a cópia datada em `backups/` (fora do git) ou `git revert <hash>` do commit |
| Quero ver o que mudou | `git log --oneline` e `git show <hash>` |

O backup do README é feito **antes** de cada publicação que altere o arquivo, e o
nome da cópia leva a data e a hora: `README_georgebecker_AAAA-MM-DD_HHMMSS.md`.
