# LOG de ações

Registro do que foi executado neste repositório: comando, resultado e o que mudou.
Serve para responder "o que aconteceu aqui?" sem depender de memória — e para
desfazer com precisão quando o resultado não agradar.

Cada entrada tem data, o comando executado, a saída resumida e o efeito real nos
arquivos. Nada é registrado como concluído antes de ser conferido.

---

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
