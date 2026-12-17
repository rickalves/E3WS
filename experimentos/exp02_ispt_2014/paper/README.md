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
| `brjg/` | versão para o **Brazilian Journal of Geophysics** (SBGf): `main_brjg.tex` (manuscrito anônimo) e `author_information.tex` (documento suplementar com os autores). Ver a seção "Versão BrJG" abaixo |
| `jseismology/` | versão para o **Journal of Seismology** (Springer), guardada como reserva: `main_jseis.tex` (arquivo único no modelo Springer Nature) e `main_jseis.pdf` (9 p.). Ver a seção "Versão Journal of Seismology" abaixo |
| `seismica/` | versão para a **Seismica**, revista escolhida em 16/12/2026: `main_seismica.tex` (modelo oficial de submissão), `main_seismica.pdf` (11 p.) e `comments_to_editor.txt`. Ver a seção "Versão Seismica" abaixo |
| `professora/` | **versão entregue à Profa. Vanessa Siqueira de Castro Teixeira (Metodologia II) em 17/12/2026** (não submetida, por decisão dos orientadores): `artigo_professora_pt.pdf` (português, 18 p., versão principal da entrega), `artigo_professora.pdf` (inglês, 15 p.) e `justificativa_nao_submissao.pdf` (1 p.). Ver a seção "Versão para a professora" abaixo |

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
2. **Jul–dez, pico de P ≥ 0,8:** o DIARIO item 18 dizia 20 de 26. O CSV e o `prob_eventos_jul_dez_3C.txt` dão **19 de 26**. O artigo usa 19, e o DIARIO e o plano foram corrigidos.
3. **Taxa de amostragem:** os dados brutos da ISPT são de 125 Hz; as funções do E3WS reamostram para 100 Hz.
4. **Cópia do N:** vale só para o picker; os modelos de fonte continuam recebendo o HHE congelado.
5. **Interpretação:** o "atalho" (shortcut learning) é tratado no texto como a explicação mais provável, não como fato provado, porque não houve teste de ablação.

## Versão BrJG (Brazilian Journal of Geophysics)

Regras tiradas das *Instructions to Authors* da SBGf (PDF `RBGf-Instructions.pdf`) e do modelo oficial no Overleaf ("BrJG – Brazilian Journal of Geophysics Template", classe `BrJG_submit`), conferidos em 16/12/2026:

- **Revisão duplo-cega:** o manuscrito não tem nomes, afiliações, e-mails, agradecimentos nem o link do repositório (está "withheld for double-blind review"). Os dados dos autores vão em `author_information.pdf`, enviado como *supplementary document*.
- **Área temática** antes do resumo: escolhida a 11 (Machine Learning). A alternativa seria a 2 (Solid Earth Geophysics, sismologia).
- **Formato:** uma coluna, espaçamento 1,5, Arial 11, margens de 2 cm (direita 1,5 cm), seções sem número em caixa alta, título curto no cabeçalho. Reproduzido com a classe `article`, porque a classe `BrJG_submit` só existe dentro do Overleaf. As instruções aceitam DOC ou PDF "baseado no modelo".
- **Resumo** com 221 palavras (as instruções pedem cerca de 200; o modelo, cerca de 300), sem citações. **Palavras-chave:** 5, sem repetir palavras do título.
- **Citações autor-data** (Lara et al., 2023) e referências em ordem alfabética no formato dos exemplos da revista, com DOI. A bibliografia está escrita à mão em `main_brjg.tex` (não usa bibtex); os dados são os mesmos de `refs.bib`, conferidos na Crossref e no HAL.
- **Seções finais exigidas:** Data and Materials Availability, Author Contributions (formato "1st Author: ...") e Conflicts of Interest. Os agradecimentos só entram na versão aceita.
- As seções em `brjg/sections/` são cópias adaptadas de `sections/`. **Qualquer mudança de conteúdo deve ser repetida nas três versões** (IEEE em inglês, português e BrJG).

Compilar (a partir de `paper/brjg/`): `pdflatex main_brjg.tex` duas vezes e `pdflatex author_information.tex`.

Pendências específicas do BrJG:
- [ ] Confirmar com os coautores o texto de Author Contributions (está em vermelho) e a declaração de ausência de conflito de interesse.
- [ ] Preencher em `author_information.tex`: endereço postal completo e telefone dos três autores, nome completo do Prof. Carlos Alexandre e a afiliação do Pablo.
- [ ] Escolher, com os orientadores, **pelo menos 4 revisores sugeridos** (nome, instituição e e-mail), que a submissão online exige.
- [ ] A revista pede para priorizar referências dos últimos 5 anos; hoje só 2 das 7 são de 2023 ou depois. Vale acrescentar trabalhos recentes de detecção com AM (por exemplo, sobre transferência entre estações), conferidos no Zotero.
- [ ] Figuras: as instruções dizem para não pôr legendas dentro das figuras. Os títulos de painel (por exemplo "(a) 3C (E, N, Z): 90/10 window test") talvez precisem virar só "(a)", com a descrição passando para a legenda.
- [ ] Mandar os arquivos originais das figuras, a 300 dpi (já estão a 300 dpi em `figures/`).
- [ ] Na versão final (depois de aceito), trocar a frase do repositório pelo link real e incluir os agradecimentos.

## Versão para a professora (17/12/2026) — artigo não submetido

Mudança de plano em 17/12/2026: o Pablo e o Prof. Carlos Alexandre acharam melhor **não submeter agora**, para não gastar o trabalho numa versão parcial, e entregar à professora o artigo da versão Journal of Seismology, detalhando o algoritmo e mostrando o objetivo do artigo final. As versões Seismica e J. Seismology ficam guardadas.

`professora/artigo_professora.tex` (base: `jseismology/main_jseis.tex`, mesmos números e mesmas fontes nos comentarios `% fonte:`):
- uma coluna, no modelo Springer Nature (`sn-jnl`), para caberem o fluxograma e o pseudocódigo;
- **Seção 2, Research objective:** objetivo geral (catálogo da ISPT × slow slip por GNSS), três perguntas de pesquisa (RQ1 transferência e validação; RQ2 completude em relação ao catálogo; RQ3 sismicidade × SSE) e o escopo deste manuscrito;
- **Seção 4, The E3WS algorithm:** fluxograma em TikZ (Fig. 2), pré-processamento e atributos, detector, gatilho, picker e modelos de fonte, e o Algoritmo 1 (processamento de um dia contínuo, conferido com `scripts/e3ws_dia.py`);
- **Seção 5, Methodology:** os passos da adaptação à ISPT (Algoritmo 2: inventário, dias de ruído, máscara, atributos, treino, três níveis de teste);
- **Seção 8, Research plan towards the final article:** os próximos passos do `RESUMO_alinhamento_2026-12-09.md` (tabela evento a evento dos 53 eventos, retreino com sismos da ISPT, separação por dia e ablação, regra de gatilho, catálogo completo do IG-EPN, cluster, comparação com GNSS);
- sem *Article Highlights* nem declarações de submissão; dados e código citam o Zenodo (DOI de conceito 10.5281/zenodo.25301618, em `refs_professora.bib`).

`professora/justificativa_nao_submissao.tex`: carta em português à professora, explicando o que foi feito (manuscrito pronto para três revistas, dados no Zenodo), por que não foi submetido (primeira etapa de um trabalho maior; amostra pequena e passos já planejados; preservar a submissão para a versão final) e o que é entregue.

`professora/artigo_professora_pt.tex` (pedido do Henrique em 17/12/2026, para facilitar a leitura da professora): tradução da versão em inglês, mais explicativa e com diagramas, classe `article` com `plainnat`:
- mesmos números e mesmas fontes (`% fonte:`), em convenção brasileira (vírgula decimal, ponto de milhar);
- Quadro 1 com conceitos básicos (componentes, ruído, catálogo, deslizamento lento, classificador, falso alarme, aprendizado por atalho) e um quadro "A ideia em uma frase" na Seção 4;
- diagramas em TikZ: estrutura da pesquisa P1 → P2 → P3 (Fig. 1), fluxograma (Fig. 3), janelas deslizantes (Fig. 4), janela → atributos → árvores → probabilidades (Fig. 5), regra de disparo e rearme (Fig. 6, curvas **ilustrativas**, assim indicado na legenda), aprendizado por atalho (Fig. 10) e os três níveis de avaliação (Fig. 11). Os diagramas só repetem números já citados no texto;
- Seção 4 organizada por blocos do fluxograma (1 e 2 pré-processamento, 3 janelas, 4 atributos, 5 detector, 6 gatilho, 7 e 8 marcador e fonte); pseudocódigo em português;
- as figuras PNG continuam com rótulos em inglês (as legendas avisam e traduzem os termos).
- sem as seções de uso de IA e de financiamento/conflitos (retiradas a pedido do Henrique em 17/12/2026, nas versões PT e EN da professora).

A carta (17/12/2026, segunda versão) é endereçada à Profa. Vanessa Siqueira de Castro Teixeira, aponta a versão em português como principal (com a em inglês em anexo) e não oferece nova apresentação nem outra forma de entrega, porque o prazo final é o próprio dia 17/12/2026.

Compilar (a partir de `paper/professora/`): `pdflatex X; bibtex X; pdflatex X; pdflatex X` com X = `artigo_professora_pt` e X = `artigo_professora`, e `pdflatex justificativa_nao_submissao`.

## Versão Seismica — revista escolhida em 16/12/2026

Revista diamante (sem taxa para publicar nem para ler), mantida pela comunidade de sismologia. Escolhida no lugar do Journal of Seismology, para não gastar a submissão nele. Regras tiradas das *Author guidelines*, do *Submission checklist* e das *Policies* (seismica.library.mcgill.ca), lidas em 16/12/2026, e do modelo oficial de submissão (github.com/WeAreSeismica/templates, pasta `submission_latex`):

- **Modelo:** `seismica.cls` sem alterações e sem pacotes extras (as tabelas usam `\hline` em vez de booktabs). A classe já põe numeração de linhas e espaço duplo, como a revista pede na submissão.
- **Revisão:** identificada para os revisores (*single-anonymous*), sem anonimizar. Os pareceres são publicados junto com o artigo aceito.
- **Resumo:** no máximo 200 palavras, sem referências (o nosso tem 194). **Resumo não técnico:** opcional, até 200 palavras (o nosso tem 191).
- **Autores:** ORCID dos três; contribuições só com os papéis CRediT (`\credit` no preâmbulo).
- **Seções finais:** Acknowledgements, Data and code availability, Competing interests.
- **Uso de IA:** descrito na Metodologia ("Use of AI tools"), como a política da revista pede quando a ferramenta contribuiu para o conteúdo.
- **Sem carta de apresentação:** o campo "Comments to the Editor" traz a contagem de palavras e os avisos; o texto está em `seismica/comments_to_editor.txt`.
- **Tamanho:** cerca de 3.000 palavras no texto principal, 4 figuras e 3 tabelas. Artigos de pesquisa têm "tipicamente de 3.000 a 10.000 palavras"; estamos no limite de baixo.
- **Bibliografia:** `seismica/refs_seismica.bib` é uma cópia de `refs.bib` com o `_` do DOI de Maeda escapado (o pacote `doi` da classe não aceita `_` puro). A revista pede um `.bib` só com as obras citadas, e é o caso.
- Sem link para títulos de seção: a referência à seção do picker virou "see the results on P picking".

Compilar (a partir de `paper/seismica/`): `pdflatex main_seismica; bibtex main_seismica; pdflatex main_seismica; pdflatex main_seismica`. Para a submissão inicial basta o PDF, enviado pelo site da revista depois de criar uma conta.

Pendências específicas da Seismica:
- [ ] **Dados:** a revista não aceita "peça os dados aos autores". O texto diz que os registros da ISPT podem ser pedidos ao IG-EPN, que opera a rede; deve ser aceitável por ser o operador, mas confirme como os dados chegaram até nós.
- [x] **Zenodo:** versão 2 publicada em 16/12/2026 (10.5281/zenodo.25302543), com o Henrique como primeiro autor e os 5 arquivos de `zenodo_pacote/` (código do commit a35eacd e atributos de ruído). MD5 dos 5 arquivos conferidos pela API do Zenodo contra os arquivos locais: todos iguais.

### Pacote Zenodo (registro publicado em 16/12/2026)

**DOIs:** versão 1 = 10.5281/zenodo.25301619 (sem os atributos de ruído); versão 2 = 10.5281/zenodo.25302543; DOI de conceito (todas as versões, aponta sempre para a mais nova) = **10.5281/zenodo.25301618**. O artigo cita o DOI de conceito (`raulino2026zenodo` em `seismica/refs_seismica.bib`), assim uma versão nova não exige mudar o texto. Conferido pela API do Zenodo em 16/12/2026: a versão 1 tem o zip do código do commit 23c25ac, `README.md`, `SHA256SUMS.txt` e `COMMIT.txt`, licença CC BY 4.0.

O que já é público e o que não pode ser:
- **Já público no GitHub** (`rickalves/E3WS`, ramo `experimentos`): scripts, logs, resultados por dia, métricas, os dois detectores retreinados (`treino_DET/saved_models/`), o recorte do catálogo IG-EPN a 200 km e as fontes do artigo.
- **Não versionado, entra no Zenodo se os coautores aprovarem:** os atributos de ruído da ISPT (`treino_DET/atr_noise/ISPT/`, 4,3 GB). São derivados das formas de onda do IG-EPN. A versão `ISPT_v1_mascara_estrita` foi descartada e fica de fora.
- **Não pode ser publicado por nós:** as formas de onda da ISPT (17 GB). A estação é do IG-EPN e não está em nenhum serviço FDSN público (consultados em 16/12/2026: IRIS/EarthScope, GEOFON e o fedcatalog da IRIS não retornam a rede EC). Publicar exigiria autorização do IG-EPN.
- **Já público em outro lugar:** os atributos de terremotos e os modelos originais do E3WS (Lara et al., 2023, Google Drive do E3WS). Só são citados.

Arquivos em `zenodo/`:
- `montar_pacote.py`: monta os arquivos em `experimentos/exp02_ispt_2014/zenodo_pacote/` (ignorada pelo git). O zip do código vem do `git archive` do commit atual, sem `.pptx`/`.docx`. A opção `--atributos` acrescenta o zip dos atributos de ruído. Também grava `SHA256SUMS.txt` e `COMMIT.txt`.
- `README_zenodo.md`: README do registro, em inglês (o que tem em cada zip, o que ficou de fora e por quê).
- `zenodo_metadata.json`: campos para o formulário do Zenodo (título, autores com ORCID, licença CC BY 4.0, palavras-chave, ligações com o GitHub e com o artigo do E3WS).

Passos para o Henrique, depois do ok dos coautores:
1. `python paper/zenodo/montar_pacote.py --atributos` (a partir de `experimentos/exp02_ispt_2014/`).
2. Em zenodo.org, *New upload*: enviar os arquivos de `zenodo_pacote/` (os dois zips, `README.md`, `SHA256SUMS.txt` e `COMMIT.txt`) e preencher com `zenodo_metadata.json`.
3. Usar "Reserve DOI" antes de publicar, pôr o DOI na seção "Data and code availability" e em `comments_to_editor.txt`, recompilar e só então publicar o registro. Um registro publicado no Zenodo não pode ser apagado.
- [ ] Revisores sugeridos: opcionais (podem ir no campo "Comments to the Editor").
- [ ] Ok dos coautores antes de submeter.

## Versão Journal of Seismology (Springer) — reserva (substituída pela Seismica em 16/12/2026)

Escolhida por ser sem custo para a UFC (acordo transformativo CAPES com a Springer Nature, conforme a planilha do toolhub.hylix.app/capesfree; confirmar no portal da CAPES), revisão não cega e revisores sugeridos opcionais. Regras tiradas das *Submission guidelines* da revista (link.springer.com/journal/10950/submission-guidelines), lidas em 16/12/2026:

- **Modelo:** Springer Nature LaTeX template (`sn-jnl.cls` versão 3.1, dez/2024), com a opção `[iicol]` que a revista recomenda e o estilo de referências `sn-basic` (autor-ano). O modelo pede **um único `.tex`** (sem `\input`), então o corpo foi copiado de `brjg/sections/` para dentro de `jseismology/main_jseis.tex`.
- **Resumo:** 150 a 250 palavras (o nosso tem 221). **Palavras-chave:** 4 a 6 (usamos 6). **Article Highlights:** 3 frases de até 120 caracteres, em linguagem não técnica, logo após o resumo.
- **Seções numeradas** (até 3 níveis), títulos em minúsculas depois da primeira palavra.
- **Statements and Declarations** antes das referências: Funding, Competing interests, Data availability, Code availability e Author contributions (formato "Conceptualization: nome; ..."). Contribuições e conflitos também são informados no formulário da submissão.
- **Uso de IA:** a revista exige que o uso de modelos de linguagem (além de correção de texto) seja descrito na Metodologia. Há uma subseção "Use of AI tools" com um rascunho em vermelho para os autores confirmarem.
- **Revisores sugeridos:** opcionais ("Authors are welcome to suggest...").

Compilar (a partir de `paper/jseismology/`): `pdflatex main_jseis; bibtex main_jseis; pdflatex main_jseis; pdflatex main_jseis` (9 p.).

Arquivos para enviar no sistema da revista: `main_jseis.tex`, `main_jseis.bbl` (a bibliografia já processada, porque o `.tex` aponta para `../refs.bib`), `sn-jnl.cls`, `sn-basic.bst`, as 4 figuras de `../figures/` e o `main_jseis.pdf`.

Pendências específicas do Journal of Seismology:
- [x] **Funding:** "No funding was received for conducting this study." (Henrique sem bolsa, confirmado em 16/12/2026).
- [x] Marcas [TODO] retiradas (16/12/2026); Author contributions e Use of AI tools em validação com os coautores por contato direto.
- [ ] Declaração de uso de IA: `jseismology/ai_declaration.tex` e `.pdf` (1 p.), coerente com a subseção "Use of AI tools" do manuscrito. Período de uso tirado do git (nov. a dez. de 2026). Marca em vermelho retirada; em validação com os coautores.
- [x] Carta de apresentação: `jseismology/cover_letter.tex` e `.pdf` (1 p.). Ela afirma que todos os autores aprovaram a submissão: só enviar depois do ok do Pablo e do Prof. Carlos.
- [ ] Ok dos coautores antes de submeter.

## TODO (antes de entregar / submeter)

- [x] Afiliações preenchidas a partir do ORCID (dez/2026): Pablo Lara, Los Alamos National Laboratory (EES-17), ORCID 0000-0003-3357-6471; Prof. Carlos Alexandre, UFC campus Fortaleza (informado pelo Henrique; o ORCID ainda mostra Sobral), ORCID 0000-0002-9933-9930.
- [ ] Confirmar com os coautores a ordem dos autores e se o Pablo quer usar LANL (atual) ou Géoazur (onde fez a tese).
- [x] ORCID do Henrique incluído (0009-0001-7366-4583).
- [x] Repositório `rickalves/E3WS` é público (fork do E3WS, conferido com `gh`). A rede EC (Ecuador Seismic Network, IG-EPN) não tem DOI na FDSN e a ISPT não está nos centros FDSN públicos; o artigo diz que os dados estão disponíveis no IG-EPN mediante solicitação.
- [ ] Henrique: confirmar como os dados de 2014 chegaram (pelo Pablo? direto do IG-EPN?) e se a frase "available from IG-EPN upon request" está certa.
- [x] Taxa nativa de 125 Hz confirmada no StationXML (`pz/pb_ISPT.xml`, épocas HH? de 2012-02-23 e 2014-07-08).
- [x] Afiliação do Prof. Carlos completada com o PPGEEC; e-mails do Pablo e do Prof. Carlos incluídos.
- [x] E-mail institucional do Henrique no cabeçalho (henrique.raulino@alu.ufc.br).
- [x] Notas de produção ("Script: ...", "Rótulos da figura em inglês") retiradas das legendas; os scripts ficam citados só na seção de disponibilidade.
- [x] Referências conferidas na Crossref e no HAL (dez/2026): DOI, número e páginas em todas; Vallée com a lista completa de 14 autores; título do Maeda corrigido ("Phase Time", "Auto-Processing").
- [ ] Depois (o que um revisor cobraria): ablação do 3C com cópia do N só em volta dos 5 eventos do 1º semestre; teste 90/10 com ruído dividido por dia. Não rodados: precisam do ok do Henrique.
- [ ] Decidir se cita Rolandone et al. (2018) na introdução (está no plano; ficou de fora para não citar de memória).
- [ ] A Fig. 4 tem um travessão ("1–15 Hz") e "M~3" dentro da imagem; refazer com hífen se a regra valer também para figuras.
- [ ] Revisar o resumo da EGU e mandar aos coautores; conferir limite de palavras, sessão e taxa na página da EGU27.
- [ ] Confirmar com a professora se o comprovante de submissão de resumo vale.
- [ ] Remover todos os `\todo` antes da versão final.
