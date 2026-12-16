# Plano do artigo: E3WS na estação ISPT (2014)

> Arquivo de instruções para o Claude Code (VS Code), no repositório `rickalves/E3WS`, branch `experimentos`.
> Autor principal: Henrique Alves Raulino (PPGEEC/UFC). Gerado em 14/12/2026.

---

## 0. Contexto e objetivo

- **Por quê:** a tarefa final de Metodologia da Pesquisa II exige **um artigo + comprovante de submissão**. Não precisa ser aceito.
- **O que vamos produzir:**
  1. **Artigo curto completo** (4 a 6 páginas), entregue à professora.
  2. **Resumo para congresso** derivado do artigo, submetido para gerar o comprovante. Alvo padrão: **EGU General Assembly 2027** (Viena e online, 4 a 9/04/2027). **Prazo dos resumos: 12/01/2027, 13:00 CET.**
- **Base:** tudo vem do experimento `experimentos/exp02_ispt_2014`. Não há experimento novo obrigatório.

## 1. Decisões pendentes (preencher depois da reunião com os orientadores)

| Decisão | Padrão adotado até alguém mudar | Resposta |
|---|---|---|
| Evento de submissão | EGU 2027 (resumo) | |
| Idioma do artigo | Inglês (reaproveita no resumo e no futuro paper) | |
| Template do artigo | LaTeX simples, 2 colunas, estilo IEEE/SBC; trocar se a professora exigir ABNT | |
| Autores e ordem | Henrique A. Raulino, Pablo Lara, Carlos Alexandre R. Fernandes (+ Bletery e Nocquet só se entrar GNSS) | |
| Preprint (EarthArXiv) | **Não**, salvo autorização explícita | |
| Prazo da professora | **17/12/2026** (ver seção 11, modo urgente) | 17/12/2026 |
| Resumo de congresso vale como comprovante? | confirmar com a professora | |

> **Nada é submetido sem o "ok" dos coautores.** O agente só prepara arquivos; quem submete é o Henrique.

## 2. Regras para o agente (ler antes de escrever qualquer coisa)

1. **Nenhum número inventado.** Todo número do texto sai de um arquivo em `experimentos/exp02_ispt_2014/results/` ou dos relatórios `.md`. Na primeira vez que usar um número, deixar um comentário LaTeX `% fonte: results/arquivo.txt`.
2. **Nenhuma referência inventada.** Usar só as da seção 9. Se precisar de outra, marcar `\todo{ref: ...}` para o Henrique buscar. Não criar DOI de memória.
3. **Sem travessões (—, –)** no texto e nas referências. Use vírgula, dois-pontos ou parênteses. (Hífen comum em palavras compostas pode.)
4. **Não rodar treino nem processamento contínuo** sem perguntar (cada dia contínuo leva ~45 min). Gerar ou ajustar figuras a partir de CSV/TXT já existentes pode.
5. **Honestidade sobre limitações:** a seção 7 é obrigatória no texto final.
6. Escrever em `paper/` na raiz do exp02 (criar a pasta). Não alterar `results/` nem `scripts/` existentes; script novo de figura vai em `paper/scripts/`.
7. Commits pequenos, com mensagem `paper: ...`.

## 3. Mensagem central (a "tese" do artigo)

Um detector de ML de estação única (E3WS) **não pode ser levado para outra estação sem retreinar com o ruído local**, e o retreino precisa olhar para a **qualidade dos canais**. Na ISPT, em 2014:

1. O detector original (treinado para a SLRZ) chama de P **45 % das janelas de ruído** num dia calmo. Ele "acha tudo" porque dispara em tudo.
2. Retreinado com ruído da ISPT e os 3 componentes (3C), o detector aprendeu um **atalho** (*shortcut learning*): como o canal HHE ficou congelado por metade do ano e só o ruído tinha E congelado, o modelo passou a ler "E congelado ⇒ ruído". Resultado: P ≤ 0,001 até num M4,6 a 14 km.
3. O teste 90/10 por janelas (~99,99 %) **não mostra o problema**. Só a validação em dias inteiros fora do treino mostra.
4. Um detector **só com N e Z (NZ)** remove o atalho: 5/9 eventos do catálogo contra 2/9 do 3C, 3/3 a menos de 100 km, 1 alarme falso em 13 dias (um glitch do instrumento).
5. O picker também sofre com o canal morto; trocar E por uma cópia de N reduz o erro da P de 0,56 s para 0,07 s (MAE, contra pick AIC).
6. Limite: o detector serve para ~M3 para cima, **não** para microssismicidade, porque o conjunto de treino (`atr_eq`) só tem M ≥ 3.

Contribuição em uma frase (para o resumo): *a validated recipe and a cautionary case for transferring a single-station ML early-warning detector to a station with a failed horizontal channel.*

## 4. Título (escolher um)

- *Transferring a single-station machine-learning earthquake detector to a station with a failed horizontal channel: shortcut learning at Isla de la Plata, Ecuador*
- *When a dead channel becomes a feature: retraining E3WS for station ISPT (Ecuador, 2014)*

## 5. Estrutura do artigo (seção por seção)

Tamanho alvo: 4 a 6 páginas, 4 figuras, 3 tabelas.

### 5.1 Abstract (150 a 200 palavras)
Problema → o que foi feito → 3 números (45 % de falsos P do original; 2/9 vs 5/9; MAE 0,56 → 0,07 s) → lição (validação em dias inteiros, checar canais).

### 5.2 Introdução (~0,75 página)
- EEW de estação única e o E3WS (Lara et al., 2023): XGBoost sobre features de 3 s+ de registro.
- Por que a ISPT: fica na Isla de la Plata, em cima da zona de slow slip events (SSE) do Equador central; mais perto dos enxames do que a SALI usada na tese do Pablo (seção 4.3).
- Problema prático: modelos de ML dependem de canais íntegros; estações reais têm canais mortos.
- Objetivo e contribuições (lista de 3 itens da seção 3).
- **Fontes:** `README.md` do exp02 (objetivo), tese do Pablo (seção 4.3), artigo E3WS.

### 5.3 Dados e estação (~0,75 página)
- Estação ISPT, canais HH (100 Hz), ano de 2014.
- **Canal HHE congelado de 01/01 a 08/07/2014** em −8.382.254 contagens (perto do limite de 24 bits), com spikes ocasionais. Nas janelas congeladas, as 45 features do E saem NaN.
- Catálogo de referência: IG-EPN (cópia com M ≥ ~3,5). USGS para telessismos M ≥ 6,5.
- **Figura 1:** sinal do HHE congelado / glitch. Candidatas: `results/spikes_hhe_dia060.png` ou `results/evento_dia164_1503.png`.
- **Fontes:** `RELATORIO_treino_validacao_ISPT2014.md` §2, `results/canais_mortos_2014.csv`, `results/cobertura_dados_2014.csv`, `DIARIO.md`.

### 5.4 Método (~1 página)
- **Pré-processamento:** remoção de resposta (StationXML, aceleração), filtro 1 a 7 Hz, janelas de 10 s a 100 Hz.
- **Conjuntos:** terremotos do `atr_eq` oficial (M ≥ 3; 21.778 terremotos; 167.525 janelas, P 70.193, S 97.332). Ruído: 24 dias de 2014 (2 por mês, sorteados; 13 com HHE congelado), 1.029.441 janelas úteis, máscara do `gen_catag` (STA/LTA 60/240 s, ±60 s; tirou 0,5 %), 900.000 usadas no modelo final. Dias excluídos: eventos IG-EPN < 300 km, telessismos M ≥ 6,5, dados incompletos.
- **Modelos:** StandardScaler + XGBoost (`gpu_hist`, 6.000 árvores, profundidade 4, taxa 0,05). 3C = 140 features (22,8 min); NZ = 90 features (11,1 min). RTX 3050.
- **Gatilho:** igual ao `E3WS_rt.py` (média das 3 últimas prob. de P ≥ limiar 0,80; rearma quando a média das 5 últimas prob. de ruído chega a 0,99).
- **Picker:** máximo da curva do `PICK_CLF_..._v16` nos 8 s analisados; correção: com HHE congelado, passar cópia de N no lugar de E.
- **Protocolo de avaliação (destacar, é parte da contribuição):**
  1. teste 90/10 por janelas (otimista: ruído do teste vem dos mesmos dias do treino);
  2. validação em **13 dias inteiros fora do treino** (6 calmos, 3 deles com HHE congelado; 7 com eventos IG-EPN < 200 km), passo de 1 s;
  3. critério de acerto: P do E3WS entre origem − 5 s e origem + dist/5,5 + 15 s;
  4. picks comparados com AIC no Z (1 a 15 Hz).
- **Fontes:** `RELATORIO_treino_validacao_ISPT2014.md` §3 e §4.2, `GUIA.md` (D2 a D7), `scripts/treinar_DET.py`, `scripts/e3ws_dia.py`, `scripts/avaliar_validacao.py`.

### 5.5 Resultados (~1,5 página)
1. **Detector original na ISPT:** P em 45 % das janelas de ruído no dia 195 (`DIARIO.md` §18, `scripts/ruido_detector_original.py`). Uma frase + número; justifica o retreino.
2. **Teste 90/10 (Tabela 1):** 3C e NZ com 0 de 90.000 janelas de ruído virando P; terremoto 99,988 % (3C) e 99,969 % (NZ). Fonte: `results/metricas_artigo.txt` §1.
3. **Validação em dias inteiros (Tabela 2 + Figura 2):** os 9 eventos com M, distância, profundidade, estado do HHE e prob. de P por detector. 3C 2/9, NZ 5/9; < 100 km: 1/3 vs 3/3; ≥ 100 km: 1/6 vs 2/6. Fonte: relatório §4.2 Tabela 1, `results/taxas_deteccao.txt`, figura `results/fig_matrizes_confusao.png`.
4. **Falsos positivos (Tabela 3):** 1.121.641 janelas fora de eventos; ruído como ruído 99,998 % (3C) e 99,989 % (NZ); disparos fora do catálogo 0,23/dia e 0,38/dia; só 1 alarme falso conferido (o glitch do HHE em 13/06 15:03:26); os demais são terremotos reais com M < 3,5. Fonte: `results/taxas_deteccao.txt`, relatório §4.3 e §4.5.
5. **Atalho do HHE:** P ≤ 0,001 no 1º semestre, inclusive no M4,6 a 14 km. Explicação: no treino, todo E-NaN era ruído. **Figura 3:** probabilidade de P ao longo do dia 13/06 (3C × NZ) ou `results/evento_dia164_1503.png`.
6. **Picker (Figura 4):** antes MAE 0,56 s (média −0,56, DP 0,57); depois MAE 0,07 s (média −0,07, DP 0,05), n = 10. Fonte: `results/metricas_artigo.txt` §3, figura `results/validacao_NZ/conferir_picks.png`.
7. **Fonte (opcional, 2 linhas):** magnitude com 46 s de P: erro médio +0,09, DP 0,13, MAE 0,14 (n = 5); distância MAE 14 km. Fonte: `metricas_artigo.txt` §4.
8. **2º semestre, HHE bom (parágrafo curto):** 3C em 6 dias contínuos (271, 272, 286, 311, 327, 362): 6 detecções, 4 do catálogo e 2 terremotos reais fora dele, **0 falsos alarmes em 515.335 janelas**. Em volta dos 26 eventos de jul a dez: 14/26 pela regra do gatilho, 19/26 pelo pico de P ≥ 0,8 (o plano original dizia 20; corrigido após recontagem). Fonte: `DIARIO.md` §18, `results/prob_eventos_jul_dez_3C.txt`, `results/jul_dez_3C_log.txt`. Mensagem: com o canal bom, o 3C funciona; o problema era o atalho, não o modelo.

### 5.6 Discussão (~0,75 página)
- Shortcut learning (Geirhos et al., 2020) aplicado a sismologia: um defeito do instrumento correlacionado com o rótulo vira feature.
- Por que o teste por janelas engana (vazamento de domínio: mesmos dias no treino e no teste) e por que validar em dias inteiros e fora do treino.
- Recomendação prática: checar integridade dos canais antes de montar o ruído; ou treinar sem o canal ruim, ou garantir canais ruins também nos exemplos de terremoto.
- Trade-off 3C × NZ: perde-se back-azimuth (depende do E) no NZ.
- Sensibilidade: microssismos ficam com P ≈ 0 (dia 195: 12 disparos STA/LTA de 0,2 a 0,7 µm/s, prob. ≤ 0,005 no NZ). Para a pergunta da dissertação (enxames × taxa de momento GNSS), isso é o próximo passo.

### 5.7 Conclusão e trabalhos futuros (~0,25 página)
- Usar NZ no período com HHE congelado e 3C no resto.
- Futuro: rodar 2014 inteiro e os 12 anos da ISPT; retreinar com máscara estrita e eventos menores; comparar com outros detectores; correlacionar com a taxa de momento do GNSS.

## 6. Inventário de números (conferir contra a fonte antes de usar)

| Número | Valor | Fonte |
|---|---|---|
| HHE congelado | 01/01 a 08/07/2014, −8.382.254 contagens | relatório §2 |
| Terremotos no `atr_eq` | 21.778 (167.525 janelas: P 70.193, S 97.332) | relatório §3.1 |
| Ruído útil | 1.029.441 janelas, 24 dias (557.944 com HHE congelado) | relatório §3.1 |
| Ruído no modelo | 900.000 janelas | relatório §3.1 |
| Features | 3C 140, NZ 90 | relatório §3.2 |
| Teste 90/10 ruído→P | 0/90.000 (ambos) | `metricas_artigo.txt` §1 |
| Validação eventos | 3C 2/9, NZ 5/9 | `taxas_deteccao.txt` |
| < 100 km | 3C 1/3, NZ 3/3 | `taxas_deteccao.txt` |
| Janelas fora de eventos | 1.121.641 | `taxas_deteccao.txt` |
| Disparos fora do catálogo/dia | 3C 0,23, NZ 0,38 | `taxas_deteccao.txt` |
| Alarmes falsos conferidos | 1 (glitch 13/06 15:03:26) | relatório §4.3 |
| Detector original | 45 % das janelas de ruído como P (dia 195) | `DIARIO.md` §18 |
| Picker MAE | 0,56 s → 0,07 s (n=10) | `metricas_artigo.txt` §3 |
| Magnitude | +0,09 ± 0,13, MAE 0,14 (n=5) | `metricas_artigo.txt` §4 |
| Jul a dez, 6 dias | 6 detecções, 0 falsos em 515.335 janelas | `DIARIO.md` §18 |

## 7. Limitações (obrigatório no texto)

- **Amostra pequena:** 9 eventos na validação principal, 1 ano, 1 estação. Sem intervalos de confiança; dizer isso.
- **Catálogo incompleto:** a cópia IG-EPN tem só M ≥ ~3,5; a completude real da ISPT não é conhecida.
- **Picker:** as rodadas da validação (Tabelas 1 e 2 do relatório) foram feitas **antes** da correção; os picks e a fonte do 1º semestre ainda têm o adiantamento. O MAE corrigido vem de um teste à parte nas 10 detecções.
- **Teste 90/10 otimista** (mesmos dias de ruído no treino e no teste).
- **Critério de acerto** por janela de tempo, não por associação de fase completa.
- Detector não vê microssismos (M < 3).

## 8. Figuras e tabelas

| Item | Conteúdo | Origem | Ação |
|---|---|---|---|
| Fig. 1 | HHE congelado / glitch | `results/spikes_hhe_dia060.png` ou `results/evento_dia164_1503.png` | refazer em inglês, 300 dpi |
| Fig. 2 | Matrizes de confusão (teste e validação) | `results/fig_matrizes_confusao.png` | refazer em inglês, rótulos legíveis em 1 coluna |
| Fig. 3 | Prob. de P no dia 13/06, 3C × NZ | `results/validacao_3C/prob_2014164.csv.gz` e NZ equivalente | **figura nova** em `paper/scripts/` |
| Fig. 4 | Picks E3WS × AIC antes/depois | `results/validacao_NZ/conferir_picks.png` | refazer em inglês |
| Tab. 1 | Teste 90/10 | `metricas_artigo.txt` | |
| Tab. 2 | 9 eventos da validação | relatório §4.2 | |
| Tab. 3 | Falsos positivos e taxa de disparo | `taxas_deteccao.txt` | |

**Modo urgente (prazo 17/12):** usar as PNG existentes, sem gerar figura nova; a Fig. 3 vira `results/evento_dia164_1503.png`. Só refazer em inglês se sobrar tempo no dia 16.

Padrão das figuras (versão definitiva, depois do prazo): inglês, fonte ≥ 8 pt no tamanho final, sem título dentro da imagem (vai na legenda), PDF vetorial quando possível.

## 9. Referências (só estas; marcar DOI para conferir)

- Lara, P.; Bletery, Q.; Ampuero, J.-P.; Inza, A.; Tavera, H. (2023). Earthquake early warning starting from 3 s of records on a single station with machine learning. *JGR Solid Earth*. (PDF no projeto; conferir lista de autores e DOI.)
- Lara, P. Tese de doutorado (seção 4.3, sismicidade multianual no Equador). (PDF no projeto; conferir título e ano.)
- Mousavi, S. M. et al. (2019). STanford EArthquake Dataset (STEAD). *IEEE Access*.
- Chen, T.; Guestrin, C. (2016). XGBoost: a scalable tree boosting system. *KDD*.
- Geirhos, R. et al. (2020). Shortcut learning in deep neural networks. *Nature Machine Intelligence*.
- Allen, R. V. (1978). Automatic earthquake recognition and timing from single traces. *BSSA*.
- Maeda, N. (1985). Picker AIC (*Zisin*). Conferir referência completa.
- Vallée, M. et al. (2013). Sismicidade de interface disparada por slow slip no Equador central. *JGR*. Conferir.
- Rolandone, F. et al. (2018). Slow slip e propagação de ruptura no Equador. *Science Advances*. Conferir.
- IG-EPN (catálogo sísmico do Equador) e IRIS/FDSN (dados da estação ISPT): citar como fonte de dados.

> Tudo marcado "conferir" o Henrique valida no Zotero antes da versão final. O agente não completa DOI de memória.

## 10. Resumo para a EGU 2027

- Inglês, sem figuras, ~250 a 400 palavras (conferir limite e regras na página de submissão da EGU).
- Estrutura: contexto (1 frase) → problema do canal morto → o que foi feito → 3 números → lição.
- Escolher uma sessão de ML em sismologia ou de monitoramento sísmico/EEW no programa da EGU27.
- Custos e requisitos: taxa de processamento do resumo e filiação EGU 2027 do primeiro autor. Confirmar valores na página.
- Salvar em `paper/abstract_egu2027.md`.

## 11. Cronograma (PRAZO DA PROFESSORA: 17/12/2026)

**Modo urgente.** São 3 dias. A submissão do resumo na EGU já está aberta e pode ser feita agora, então ela acontece **antes** de o artigo ficar pronto.

| Data | Entrega |
|---|---|
| **Seg 14/12 (hoje)** | E-mail aos orientadores pedindo o ok (autoria + EGU). Criar a conta e a filiação EGU 2027 e conferir a taxa. Agente: esqueleto LaTeX, Tabelas 1 a 3, Métodos e Resultados |
| **Ter 15/12** | Agente: resumo EGU (seção 10) + Introdução, Discussão, Limitações e Conclusão. Henrique: revisa o resumo e manda aos coautores |
| **Qua 16/12** | **Submeter o resumo na EGU** com o ok dos coautores; salvar o PDF do comprovante. Figuras: usar as PNG existentes de `results/` (ver seção 8, modo urgente). Revisão final do artigo |
| **Qui 17/12** | Entregar artigo (PDF) + comprovante à professora |

**Cortes por causa do prazo:**
- Artigo com **4 páginas**; o item 7 de 5.5 (fonte) e o parágrafo do 2º semestre (item 8) só entram se couberem.
- **Sem figura nova:** a Fig. 3 da seção 8 sai; usar `results/evento_dia164_1503.png` no lugar. Refazer figuras em inglês só se sobrar tempo; senão, usar as existentes e traduzir só a legenda.
- Referências: só as essenciais (Lara 2023, tese do Pablo, XGBoost, Geirhos 2020, Maeda/AIC).

**Plano B (se o ok dos coautores ou a filiação EGU travar até 16/12):** entregar o artigo no prazo com um e-mail dos orientadores confirmando a submissão prevista, e combinar com a professora a entrega do comprovante logo depois. Não submeter sem o ok deles.

## 12. Checklist final

- [ ] Todo número com `% fonte:` e conferido
- [ ] Nenhum travessão no texto e nas referências
- [ ] Seção de limitações presente
- [ ] Autores e afiliações confirmados pelos coautores
- [ ] Figuras em inglês, legíveis, citadas no texto
- [ ] Referências conferidas no Zotero
- [ ] Ok do Pablo e do orientador por escrito (e-mail)
- [ ] Resumo submetido; PDF/print do comprovante salvo em `paper/comprovante/`

---

## Prompt para colar no Claude Code

```
Leia experimentos/exp02_ispt_2014/paper/PLANO_ARTIGO.md (este arquivo) inteiro antes de começar.
Siga as regras da seção 2 sem exceção.
Tarefa 1: crie paper/ com main.tex (2 colunas, inglês), as seções da seção 5 como arquivos
separados em paper/sections/, e as Tabelas 1 a 3 preenchidas a partir dos arquivos de results/
indicados (com comentário % fonte em cada número).
Tarefa 2: escreva Métodos (5.4) e Resultados (5.5), usando as figuras PNG que já existem em results/.
Tarefa 3: escreva o resumo da EGU em paper/abstract_egu2027.md (seção 10).
O prazo é 17/12 (seção 11, modo urgente): artigo de 4 páginas, sem figura nova.
Pare depois disso e me mostre um resumo do que foi feito e uma lista de TODOs.
Não rode treino nem processamento contínuo.
```
