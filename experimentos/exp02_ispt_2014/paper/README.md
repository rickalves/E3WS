# Artigo: E3WS na estação ISPT (2014)

Artigo curto (6 páginas, IEEE conference, inglês) para a disciplina de Metodologia da Pesquisa II e resumo para a EGU 2027. O plano completo está em [PLANO_ARTIGO.md](PLANO_ARTIGO.md).

## Arquivos

| Arquivo | O que é |
|---|---|
| `main.tex` | documento principal (título, autores, `\input` das seções) |
| `sections/*.tex` | resumo, introdução, dados, método, resultados, discussão (com limitações) e conclusão |
| `refs.bib` | referências; cada uma marcada como VERIFICADO (conferida no PDF) ou CONFERIR |
| `figures/` | figuras do artigo (PNG, 300 dpi) |
| `scripts/` | scripts das figuras e dos números extras (só leem arquivos prontos, não rodam o detector) |
| `fontes/` | números que não estavam em `results/`: `numeros_extra.txt` e a saída do teste do detector original |
| `abstract_egu2027.md` | resumo para a EGU 2027 (rascunho para os coautores) |
| `comprovante/` | onde salvar o PDF do comprovante de submissão |
| `main.pdf` | PDF compilado |
| `main_pt.tex`, `sections_pt/*.tex` | versão em **português**, para validação pelo Prof. Carlos Alexandre. Mesmo conteúdo e números da versão em inglês; as figuras continuam com rótulos em inglês (dito nas legendas) |
| `main_pt.pdf` | PDF da versão em português (7 p.) |

**Atenção:** a versão oficial é a em inglês. Qualquer mudança de texto ou número feita numa versão deve ser repetida na outra.

## Como compilar

A partir desta pasta (MiKTeX já instalado). O `latexmk` precisa de Perl; se o Perl não estiver no PATH, use a sequência manual:
```
latexmk -pdf main.tex
latexmk -pdf main_pt.tex
# ou, sem Perl:
pdflatex main_pt.tex; bibtex main_pt; pdflatex main_pt.tex; pdflatex main_pt.tex
```
Feche o PDF no visualizador antes de compilar (se ele estiver aberto, o LaTeX não consegue gravar o arquivo).

## Como refazer as figuras e os números extras

A partir de `experimentos/exp02_ispt_2014`:
```
python paper/scripts/fig_glitch_en.py        # Fig. 1 (lê 2 trechos de 120 s do dia 164)
python paper/scripts/fig_confusao_en.py      # Fig. 2 (logs do treino + eventos_catalogo.csv)
python paper/scripts/fig_prob_dia164_en.py   # Fig. 3 (prob_2014164.csv.gz do 3C e do NZ)
python paper/scripts/numeros_extra.py        # paper/fontes/numeros_extra.txt
```
A Fig. 4 é `results/apresentacao_picks_en.png`, copiada para `figures/fig_picks.png`.

## Correções encontradas ao conferir as fontes

1. **Pico de P do 3C no M4,6 de 13/06:** o relatório e o `RELATORIO_validacao.md` dizem "P ≤ 0,001 até no M4,6". Na verdade o 3C chegou a **0,78** numa janela (média de 3 janelas: 0,67), abaixo do limiar. A conclusão se mantém (o evento não disparou), mas o número estava errado. O artigo usa 0,78 (`fontes/numeros_extra.txt`).
2. **Jul–dez, pico de P ≥ 0,8:** o DIARIO item 18 diz 20 de 26. O CSV dá **19 de 26**. O artigo usa 19.
3. **Taxa de amostragem:** os dados brutos da ISPT são de 125 Hz; as funções do E3WS reamostram para 100 Hz.
4. **Cópia do N:** vale só para o picker; os modelos de fonte continuam recebendo o HHE congelado.
5. **Interpretação:** o "atalho" (shortcut learning) é tratado no texto como a explicação mais provável, não como fato provado, porque não houve teste de ablação.

## TODO (antes de entregar / submeter)

- [x] Afiliações preenchidas a partir do ORCID (dez/2026): Pablo Lara, Los Alamos National Laboratory (EES-17), ORCID 0000-0003-3357-6471; Prof. Carlos Alexandre, UFC campus Fortaleza (informado pelo Henrique; o ORCID ainda mostra Sobral), ORCID 0000-0002-9933-9930.
- [ ] Confirmar com os coautores a ordem dos autores e se o Pablo quer usar LANL (atual) ou Géoazur (onde fez a tese).
- [x] ORCID do Henrique incluído (0009-0001-7366-4583).
- [ ] Confirmar se o repositório `rickalves/E3WS` é público e de onde vieram os dados da ISPT (IRIS ou IG-EPN), na seção "Data and Code Availability".
- [ ] Conferir no Zotero as referências marcadas CONFERIR em `refs.bib` (XGBoost, Geirhos, Maeda, Vallée, catálogo IG-EPN) e, se quiser, acrescentar DOIs verificados.
- [ ] Decidir se cita Rolandone et al. (2018) na introdução (está no plano; ficou de fora para não citar de memória).
- [ ] A Fig. 4 tem um travessão ("1–15 Hz") e "M~3" dentro da imagem; refazer com hífen se a regra valer também para figuras.
- [ ] Revisar o resumo da EGU e mandar aos coautores; conferir limite de palavras, sessão e taxa na página da EGU27.
- [ ] Confirmar com a professora se o comprovante de submissão de resumo vale.
- [ ] Remover todos os `\todo` antes da versão final.
