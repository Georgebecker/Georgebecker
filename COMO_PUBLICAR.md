# Como publicar e manter este README no perfil do GitHub

**Estado atual: já publicado.** O repositório <https://github.com/Georgebecker/Georgebecker>
é público, a branch é `main` e o perfil em <https://github.com/Georgebecker> mostra este
`README.md` automaticamente.

O GitHub só faz isso quando existe um repositório com **nome igual ao usuário**
(`Georgebecker`) e o `README.md` na raiz dele. Nada mais é preciso: sem Actions, sem
deploy.

## Rotina de atualização

```powershell
cd D:\Projetos\perfil-github
# edite o README.md
git add README.md
git commit -m "Perfil: <o que mudou>"
git push
```

O perfil reflete a mudança em segundos. O commit passa antes pelos ganchos de
`.githooks/`: `pre-commit` (segredo), `commit-msg` (coautoria de IA) e `pre-push`
(a segunda barreira dos dois).

## Antes de publicar: conferir as imagens

Boa parte do README são cards e badges de serviços externos gratuitos. Se um deles cair,
a imagem some sem erro visível — então todo `git push` deveria ser precedido do
verificador, que lê o `README.md`, separa as URLs dos serviços de imagem e mostra o
código HTTP de cada uma:

```powershell
cd D:\Projetos\perfil-github
powershell -ExecutionPolicy Bypass -File scripts\conferir_imagens.ps1
```

Tudo em `200` é o esperado (o script sai com código 0). Qualquer `402`, `404`, `503` ou
erro de DNS significa trocar o card por outro serviço — e registrar a troca no
comentário do topo do `README.md`, que é o histórico das quedas.

Serviços aprovados hoje (06/11/2026):

| Serviço | Uso |
|---|---|
| `img.shields.io` | badges de tecnologia, contato e apoio — o mais estável |
| `capsule-render.vercel.app` | faixas de separação (topo e rodapé) |
| `github-profile-summary-cards.vercel.app` | todos os cards de estatística |
| `trophy.ryglcloud.net` | troféus (espelho; o original `github-profile-trophy.vercel.app` dá 402) |
| `komarev.com/ghpvc` | contador de visitantes |
| `assets/nome-animado.svg` | **não é serviço**: é o cabeçalho animado, arquivo do próprio repositório |

O cabeçalho com o nome é um SVG desenhado aqui (animação SMIL: gradiente que corre,
faixa de luz e linha que pulsa). Ele não entra no verificador porque não é uma URL
externa — para conferir, abra o arquivo no navegador e veja se o gradiente se move.
Trocar a cor do tema significa editar os `stop-color` do arquivo, nada mais.

Fora de propósito: `github-readme-stats.vercel.app` (HTTP 503 por limite de uso — os
cards de estatística, linguagens e os *pin cards* de repositório saíram por isso) e
`streak-stats.demolab.com` (HTTP 503 em 26/10/2026).

Um ícone que não existe no Simple Icons (por exemplo `powershell`) não quebra nada: o
badge do shields.io aparece só com o texto, sem o desenho.

## Se algum dia o repositório deixar de existir

```powershell
gh repo create Georgebecker --public --source . --push --description "Perfil e projetos de George Herman Becker"
```

Pela interface do site: <https://github.com/new>, nome **Georgebecker**, visibilidade
**Public**, depois **Add file > Upload files** com o `README.md` desta pasta.

## Topics do repositório do perfil

Os *topics* aparecem na barra lateral do repositório e ajudam quem procura por assunto no
GitHub. Sugestão em kebab-case:

```text
python, sql, dados-abertos, loop-engineering, automacao, ia, wordpress, laravel, fastapi, docker, portfolio
```

Para aplicar sem sair do terminal:

```powershell
gh repo edit Georgebecker/Georgebecker --add-topic python --add-topic sql --add-topic dados-abertos `
  --add-topic loop-engineering --add-topic automacao --add-topic ia --add-topic wordpress `
  --add-topic laravel --add-topic fastapi --add-topic docker --add-topic portfolio
```

## Carrossel de cursos (opcional)

O bloco entre `<!-- carrossel:inicio -->` e `<!-- carrossel:fim -->`, logo abaixo
dos contatos, mostra um carrossel com as imagens de cursos. Ele é gerado a partir
da pasta `img/cursos/` — você não edita Markdown:

```powershell
pip install -r requirements.txt          # Pillow + PyMuPDF (uma vez)
# solte as imagens (ou PDFs) em img/cursos/
python scripts/gerar_carrossel.py        # grava assets/cursos-carrossel.svg e atualiza o README
```

- **Formatos:** PNG, JPG, WEBP, GIF e **PDF** (página 1; `--pdf-pagina N` escolhe outra).
- **Sem distorção:** cada imagem entra inteira sobre um fundo escuro fixo (mesma
  paleta do cabeçalho); uma 9:16 fica alta e centralizada em vez de esticada.
- **Uma pasta vazia** remove o carrossel do README — nada de imagem quebrada.
- **Nome com versão:** o SVG sai como `assets/cursos-carrossel-<hash>.svg`. O hash
  muda quando o conteúdo muda, e é o que vence o cache do proxy do GitHub (com nome
  fixo, a página continua mostrando o carrossel antigo por horas). As versões
  anteriores são apagadas na mesma execução.
- **Privacidade:** as imagens são embutidas no SVG e vão para o repositório público.
  Use só material seu; EXIF e metadados são descartados na conversão.

Para publicar depois de gerar: `git add assets README.md` e o commit de sempre.

## Dicas de manutenção

- Projetos em destaque: confira se os links abrem e se a descrição ainda bate com o
  repositório (estrelas e stack mudam; o README deve acompanhar).
- Repositório novo? Acrescente na tabela de **destaques** ou de **outros repositórios**,
  sempre com o estágio honesto (`publicado`, `MVP` ou `rascunho`).
- Tecnologia nova? Só entra em **Tecnologias e ferramentas** depois de aparecer em algum
  repositório — o README documenta o que existe, não o que se pretende aprender.
- Autor do commit é sempre você: nada de trailer de coautoria de IA (o `commit-msg`
  bloqueia, e é assim de propósito).
