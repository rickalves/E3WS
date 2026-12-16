# Diário do experimento 02

Descobertas na ordem em que apareceram, com os números e de onde vieram.
Para reproduzir, veja o passo indicado em [GUIA.md](GUIA.md).

## 2026-11-20

### 1. Os dados de 2014 (GUIA B1)
- 365 dias × 3 canais (HHE/HHN/HHZ), 125 Hz, location `00`, 17 GB, estrutura SDS.
- Só os dias 189, 361 e 363 têm < 23 h. 117 dias têm sobreposições entre traces (resolvidas com `merge`).
- Sensor Güralp CMG3-ESPC, com duas épocas em 2014: troca em **2014-07-08 18:30** (StationXML).
  O ganho difere < 1 % entre elas.
- O `pb_ISPT.pz` do Drive tem 96 blocos (vários canais e épocas). O `attach_paz` da ObsPy fica com o
  último bloco lido, então ele não serve direto para o E3WS do repositório (GUIA C1).

### 2. O detector da SLRZ não serve na ISPT (GUIA C2, B3)
Teste de 1,5 h em volta do evento USGS de 2014-06-13 18:10:50 (mb 4,4, 11 km da ISPT):
- 94 % das janelas de ruído com prob. de P > 0,8; prob. de ruído ≈ 0. O gatilho nunca rearma.
- A correção de instrumento está certa: o ruído da ISPT (~5×10⁻⁷ m/s², 1–7 Hz) é **14× menor** que
  o da SLRZ (~6,5×10⁻⁶ m/s², acelerômetro urbano). O detector nunca viu um ruído tão baixo.
- Conclusão: treinar um detector próprio da ISPT, como manda o README do autor.

### 3. Picker e modelos de fonte funcionam (GUIA C3)

> **Correção da correção (2026-12-01, item 15):** o picker funciona. O valor da curva não é uma
> probabilidade; o pick é o máximo. Só com o HHE congelado ele adianta a P, e isso tem correção.
>
> **Correção (2026-11-23, item 13):** o picker **não** funciona na ISPT. Este teste usou o M4,6
> de 13/06, quando o HHE estava congelado. A prob. alta do picker vinha das features NaN do E, um
> artefato. Os modelos de fonte continuam dando valores razoáveis.

| | USGS | E3WS 3 s | E3WS 46 s |
|---|---|---|---|
| Magnitude | 4,4 (mb) | 4,57 | 5,22 |
| Distância (km) | 11 | 25,4 | 8,0 |
| Profundidade (km) | 44 | 64,6 | 17,5 |
| Back-azimuth (°) | ≈ 55 | 5,4 | −24,9 |

A distância com 46 s é boa; a magnitude fica acima do mb do USGS (comparar com o IG-EPN antes de
concluir). O STA/LTA também dispara às 18:06:48, 18:08:01, 18:09:59, 18:12:23 e 18:12:56: possíveis
pré e pós-abalos, ainda não conferidos no sismograma.

**Custo:** features ~29 ms/janela; DET 5 ms por chamada, mas 0,04 ms/janela em lote. Um ano tem
~31,5 milhões de janelas. A versão de teste levaria ~250 h; com blocos diários e DET em lote, ~15–25 h.

### 4. Material do Pablo em `D:\Downloads\E3WS_Ecuador\E3WS_Ecuador`

| Item | Caminho | Observação |
|---|---|---|
| DET da SALI treinado | `old/saved_models_GPU/DET_SALI_..._v16.joblib` | Não há DET da ISPT (o Pablo confirmou) |
| Catálogo IG-EPN 2012–set/2023 | `old/Catalogo/pb_csv/cat_origen_*`, `cat_magnitud_*`, `cat_picks_*` | Só M ≥ 3,5 (216 eventos no Equador em 2014; 53 a < 200 km da ISPT) |
| Resultados E3WS do Pablo | `new/Figs/E3WS_ISPT.csv` (2009–2021), `E3WS_SALI.csv` (2013–2020) | |
| Ruído da ISPT em features | `old/atr/ISPT/*.csv` (11 dias, um por ano, nenhum de 2014) | |
| Script de treino | `old/pb_save_trainingmodel_official_LOO_Ecuador.py` | Só `atr_eq` tp3.00, XGBoost na GPU, `thr = 0.95` |
| Funções do E3WS | `functions/` | `st_FV` usa `remove_response` com StationXML (o repositório usa PZ) |

### 5. Canal HHE morto de 01/01 a 08/07/2014 (GUIA B2, B3, B5)
- 183 dias com o HHE congelado (1 valor distinto). HHN e HHZ estão bons o ano todo.
- Em aceleração, o HHE dá exatamente 0 até o dia 188 e valores normais a partir do dia 190.
- Na rodada do Pablo: ~1000 detecções/mês até julho e ~30/mês depois. Só 28 de 7135 do 1º semestre
  estão a < 60 s de um evento IG-EPN. O IG-EPN tem ~4 eventos/mês (M ≥ 3,5, < 200 km) o ano todo.
  Logo, as detecções do 1º semestre são, quase todas, falsas.
- **Inferência (não confirmada):** a troca de época de 08/07 foi uma intervenção que consertou o canal.
- Decisão: analisar só **2014-07-09 a 2014-12-31**.
- Lição: se a contagem de sismos muda bruscamente numa data de manutenção, desconfie do instrumento.

### 6. A "calma" da ilha tem muitos microssismos (GUIA D3, D4)
- O STA/LTA (0,5 s / 10 s, 2–15 Hz, limiar 4) dispara 1000 a 4000 vezes por dia (mediana 2748).
- No dia mais calmo (191), os maiores disparos são **microssismos reais**, com P e S claras
  (S − P de 3 s a 11 s, ou seja, ~25 a 90 km). Figura: `results/disparos_stalta_dia191.png`.
- Consequência: nos dias de ruído, apagar [−15 s, +45 s] em volta de cada disparo. Isso remove
  metade ou mais das janelas, então foram usados **30 dias** de treino em vez de ~10.
- Boa notícia para a pesquisa: a ISPT deve detectar muitos eventos pequenos.

### 7. Preparação do treino (GUIA D1–D6)
- `atr_eq` tp3.00 baixado (549 MB, 167.525 janelas).
- 30 dias de treino escolhidos (`results/dias_ruido.csv`), entre 10/07 e 27/12.
- GPU RTX 3050 funciona com o XGBoost 1.6.1 (`gpu_hist`).
- Features de ruído prontas (GUIA D5, ~1,5 h com 14 processos): 2.592.000 janelas nos 30 dias,
  **82 % mascaradas** pelo STA/LTA, 6.615 descartadas por falha, **461.954 janelas de ruído úteis**
  (2,2 GB). Por dia: de 2.292 (dia 355) a 39.635. É metade da meta do Pablo (900 mil), mas ainda
  ~2,8× o número de janelas de terremotos (167 mil). Decisão: treinar com isso e, se a validação
  mostrar falsos alarmes demais, acrescentar dias ou afrouxar a máscara.
- Ponto de atenção: a máscara deixa só os trechos mais calmos de cada dia. O detector pode ver
  pouco do ruído "agitado" (mar forte, ruído impulsivo) e disparar nele. A validação (D7) vai mostrar.

## 2026-11-21

### 8. Orientação do Pablo e versão 2 do treino
O Pablo orientou:
- usar **900 mil janelas de ruído** (baseline; pode ser mais);
- treinar com **o ano todo**: no período do HHE congelado aparecem spikes, e o detector precisa
  aprender que isso também é ruído.

O que os dados mostram (`scripts/investigar_spikes_hhe.py`, dia 60):
- o HHE fica parado em **−8.382.254 contagens** em 10.799.681 de 10.799.994 amostras. É quase o
  limite negativo do conversor de 24 bits (−8.388.608): o canal está **saturado**, não "desligado";
- 4 spikes no dia, de 0,4 a 0,8 s, com milhões de contagens. Alguns coincidem com falhas curtas de
  dados (o trecho fica em 0 nos 3 canais);
- o HHZ e o HHN também mostram pulsos curtos.

Teste das features com o HHE congelado: 10 das 140 features viram NaN (não há como calcular, por
exemplo, a entropia de um sinal constante); nenhuma vira infinito. O XGBoost aceita NaN.

Comparação das máscaras de eventos num dia (passo D5):

| Máscara | Como funciona | Apaga |
|---|---|---|
| v1 (minha) | STA/LTA curto (0,5 s/10 s), limiar 4, apaga [−15 s, +45 s] de cada disparo | **82 %** das janelas |
| v2 (Pablo, `gen_catag.py`) | STA/LTA longo (60 s/240 s), limiar 2,8, só eventos < 10 min, ±60 s | **~1 %** do dia (dia 191); ~9 % numa hora do dia 59 |

A máscara v1 apagava também os spikes e o ruído impulsivo, justamente o que o detector deve
aprender a ignorar. A v2 é o baseline do Pablo. Contrapartida: microssismos pequenos entram no
treino como "ruído", então o detector tende a ser menos sensível aos menores eventos e a dar menos
alarmes falsos.

Mudanças (versão 2):
- `escolher_dias_ruido.py`: ano inteiro, 2 dias sorteados por mês → 24 dias (13 com HHE congelado);
- `features_ruido.py`: máscara do Pablo, passo de 2 s, **mantém** janelas com HHE congelado;
- `treinar_DET.py`: sorteia 900 mil janelas de ruído e mostra os falsos alarmes separados
  (HHE congelado × normal);
- os três scripts reescritos com todas as linhas comentadas;
- versão 1 guardada em `treino_DET/atr_noise/ISPT_v1_mascara_estrita/` e `results/dias_ruido_v1.csv`.

**Resultado das features de ruído v2** (`results/features_ruido_log.txt`, ~35 min com 14 processos):
- 1.036.800 janelas nos 24 dias; **5.547 mascaradas (0,5 %)**; 1.812 com falha; **1.029.441 úteis**
  (4,3 GB), acima da meta de 900 mil;
- de 0 a 4 eventos fortes apagados por dia; cada dia ficou com ~42–43 mil janelas;
- todas as janelas dos dias com HHE congelado têm NaN (ex.: dia 59, 42.867 de 42.867); nenhuma nos
  dias normais (ex.: dia 300). Proporção no treino: 13 dias congelados × 11 normais.

### 9. Treino do detector v2 (`results/treino_DET_log.txt`, 22,8 min na RTX 3050)
- Terremotos: 167.525 janelas de 21.778 terremotos (70.193 P, 97.332 S).
- Ruído: 1.029.441 janelas (557.944 com NaN = HHE congelado); 900 mil sorteadas.
- Teste 90/10 (10,4 min): 106.155 janelas.

| verdade \ previsto | ruído | P | S |
|---|---|---|---|
| ruído (90.000) | 90.000 | 0 | 0 |
| P (6.705) | 0 | 6.639 | 66 |
| S (9.450) | 2 | 35 | 9.413 |

  Com limiar 0,80 / 0,90 / 0,95: acerta 98,4 / 98,0 / 97,6 % das janelas P; **nenhuma** janela de
  ruído vira P (nem com HHE congelado, nem normal).
- Modelo final (12,0 min): `treino_DET/saved_models/DET_ISPT_Whole_XGB_10tp3.0to3.0each0.5f7_unbalanced_official_v16.joblib` (4,3 MB).

**Cuidado ao interpretar, o resultado está otimista demais:**
1. o ruído de teste vem dos **mesmos 24 dias** do treino. Com passo de 2 s, janelas vizinhas
   compartilham 8 s de sinal, então o modelo "já viu" quase o mesmo ruído;
2. os terremotos do `atr_eq` são de outras estações, com outro ruído de fundo. Separar "ruído da
   ISPT" de "terremoto de outra estação" é mais fácil do que separar ruído da ISPT de um
   **microssismo registrado na ISPT**, que é o caso real.
O teste que importa é o **D7**: rodar o E3WS em dados contínuos de dias de validação, contar os
alarmes falsos por dia e ver quantos eventos do IG-EPN são encontrados.

### 10. O detector de 3 componentes não enxerga terremotos com o HHE congelado
Dias de validação (`scripts/escolher_dias_validacao.py` → `results/dias_validacao.csv`): 13 dias,
nenhum usado no treino. Grupo A, 6 dias "calmos" (67, 152, 155, 195, 241, 262); grupo B, 7 dias com
eventos do IG-EPN a < 200 km (2, 5, 164, 183, 199, 213, 248), **9 eventos** ao todo.
Catálogo de referência: IG-EPN `cat_origen_2012_sep2023.txt`, **só M ≥ ~3,5** (detalhes no GUIA D7).

Teste com `scripts/prob_em_eventos.py` (maior prob. de P e de S de 60 s antes a 120 s depois de
cada evento IG-EPN a < 200 km):

| Dia | Evento IG-EPN | HHE | max P | max S |
|---|---|---|---|---|
| 2 | M3,9, 148 km | congelado | 0,005 | 0,000 |
| 5 | M3,7, 184 km | congelado | 0,001 | 0,000 |
| 164 | **M4,6, 14 km** | congelado | 0,778 | 0,000 |
| 164 | M3,8, 11 km | congelado | 0,370 | 0,000 |
| 183 | M3,6, 151 km | congelado | 0,001 | 0,000 |
| 199 | M4,1, 108 km | normal | 0,906 | 0,994 |
| 213 | M3,9, 112 km | normal | 0,982 | 1,000 |
| 248 | M3,6, 104 km | normal | 0,426 | 0,989 |
| 248 | M3,9, 64 km | normal | 0,999 | 1,000 |

**Por quê:** no treino, *todas* as janelas com HHE congelado (features NaN) eram ruído, e nenhum
terremoto do `atr_eq` tinha HHE congelado. O modelo aprendeu o atalho "HHE congelado ⇒ ruído".
O teste 90/10 não percebeu isso porque também não tinha terremotos com HHE congelado.
**Lição:** um modelo aprende qualquer diferença sistemática entre as classes, inclusive defeitos.

**Solução:** um segundo detector, **`DET_ISPT_NZ`**, só com as 90 features dos componentes N e Z
(45 + 45). As features só do E (45) e as que combinam os 3 componentes (`lambda_1`, `lambda_ratio`,
`EV_E`, `EV_N`, `EV_Z`) ficam de fora. Não precisa recalcular nada: as features N_ e Z_ do ruído
já estão nos CSVs. Vantagem para a pergunta da pesquisa: **mesma sensibilidade o ano todo**, sem
uma "mudança" artificial em 08/07. `treinar_DET.py --componentes NZ`; log em `results/treino_DET_NZ_log.txt`.

## 2026-11-22

### 11. Validação em dias inteiros (parcial, parada para continuar depois)
- **Sem HHE (NZ): concluída** nos 13 dias (`results/validacao_NZ/`, log em `results/validacao_NZ_log.txt`).
  Limiar 0,80: só **11 detecções** no total: 0 em 5 dos 6 dias calmos (1 no dia 195); dia 164 com 5
  (incluindo os dois eventos do catálogo, 18:10:48 e 19:16:17); dias 2, 213 e 248 com 1–2; dias 5, 183
  e 199 com 0.
- **Com HHE (3C): não rodou.** Foi interrompida logo no início; nenhum dia concluído.
- **Tempo:** o log mostra ~2.141 min (~36 h) por dia, mas **o computador hibernou** durante a
  rodada, e o tempo medido inclui o período hibernado (os 13 dias terminaram juntos, com o mesmo
  tempo). Não é problema do script. O processamento retomou ao acordar e os 13 dias foram gravados.
  Estimativa sem hibernação: 45–60 min por rodada. **Antes de rodadas longas, desligar a suspensão:**
  `powercfg /change standby-timeout-ac 0` e `powercfg /change hibernate-timeout-ac 0` (para voltar
  depois, use os valores anteriores, ex. `30`).
- **Pontos para analisar:**
  1. a sensibilidade parece baixa (nenhuma detecção nos dias calmos, apesar dos muitos microssismos
     vistos no item 6). Conferir as probabilidades salvas (`prob_2014DDD.csv.gz`) e a regra de
     rearme do gatilho (média de 5 prob. de ruído ≥ 0,99);
  2. dia 164 às 15:03:26: detecção com `pick_prob_max` = 0,001 e `hhe_congelado` = False em pleno
     1º semestre. Possível spike do HHE (o HHE "se mexeu" na janela). Ver o sismograma.
     **Resolvido no item 13:** é um glitch, o instante em que o HHE volta a congelar.
- Próximos passos: rodar `avaliar_validacao.py` com o NZ, rodar o 3C (com a suspensão desligada)
  e escrever o relatório comparativo.

## 2026-11-23

### 12. Por que o detector NZ detecta tão pouco
**Hipótese 1, descartada:** gatilho "travado" (sem rearmar). `scripts/analisar_probabilidades.py`
mostra que o gatilho fica disparado no máximo 0,08 h por dia. A condição de rearme (média de ruído
≥ 0,99) vale em 99–100 % das janelas. Saída: `results/validacao_NZ/analise_probabilidades.csv`.

**O que as probabilidades mostram:** nos dias calmos, de 0 a 3 janelas por dia (de 86.400) têm
prob. de P ≥ 0,5. O detector diz "ruído" quase o tempo todo.

**Teste nos maiores disparos do STA/LTA** (`scripts/prob_em_disparos_stalta.py`, dia 195, 1.592 disparos):

| Disparo | Amplitude Z | max P | max S |
|---|---|---|---|
| 23:46:56 | 13,8 µm/s | **0,999** | 0,416 |
| 15:24:17 | 1,3 µm/s | 0,098 | 0,000 |
| 20:46:29 | 2,3 µm/s | 0,039 | 0,000 |
| outros 12 | 0,2–0,7 µm/s | ≤ 0,005 | 0,000 |

**Conclusão:** o detector só reage a eventos com amplitude de alguns µm/s ou mais na ISPT.
Os microssismos (≤ 2 µm/s) recebem P ≈ 0. Causas prováveis:
1. o `atr_eq` só tem terremotos de **M ≥ 3** (`mag3.0` no nome do arquivo), então o detector
   aprendeu como é um terremoto desse porte;
2. a máscara do Pablo (v2) deixou os microssismos no ruído, e o detector aprendeu que eles são "ruído".

Isso combina com o propósito original do E3WS (alerta para eventos de M ~3 ou mais) e com o
**catálogo**, mas **não serve para contar microssismos**. Para a pergunta da pesquisa, isso precisa
ser discutido com o Pablo. Opções: aceitar a completude ~M3; testar o detector com a máscara
estrita (v1), que tira os microssismos do ruído; ou complementar com outro método para os eventos menores.

**Consequência para a análise:** com o detector treinado no ano todo, dá para **detectar** no
1º semestre. Mas a magnitude, a distância e principalmente o back-azimuth usam o HHE, então as
estimativas de fonte do 1º semestre devem ser tratadas com cautela (ou usar só a contagem de eventos).
- `pandas==1.5.3` e `gdown` adicionados ao ambiente.

### 13. Validação completa: com HHE (3C) × sem HHE (NZ) → `RELATORIO_validacao.md`
- **3C** rodou nos 13 dias em ~60 min por dia, com os 13 dias em paralelo. Log:
  `results/validacao_3C_log.txt`. **5 detecções**, todas também achadas pelo NZ.
- **Eventos IG-EPN a < 200 km (9), limiar 0,80:** 3C **2/9**, NZ **5/9**.
  - **1º semestre:** 3C 0/5, NZ 3/5. O atalho do item 10 se confirma.
  - **2º semestre:** os dois detectores acham 2/4.
  - Perdidos pelos dois: 05/01 (184 km, 63 km de profundidade), 02/07 (151 km), 18/07 (M4,1, 108 km)
    e 05/09 05:38 (104 km, 49 km de profundidade).
- **Dias calmos:** só 1 detecção em 6 dias (14/07 23:46:56). É um microssismo real (P e S nítidas,
  S−P ≈ 2,3 s).
- **15:03 do dia 164 (item 11):** glitch. O HHE estava vivo e volta a congelar
  (salto para −8,38 milhões de contagens), com um pulso simultâneo em N e Z.
  - Os dois detectores dispararam nele.
  - Lição: o "1º semestre congelado" tem trechos curtos com o HHE funcionando, e as transições
    geram pulsos.
  - Script: `scripts/plot_glitch_hhe.py`. Figura: `results/evento_dia164_1503.png`.
- **Picker quebrado** (`scripts/testar_picker.py`, saída em `results/testar_picker.txt`):
  - em terremotos claros com os 3 componentes normais, a prob. máxima de P fica em 0,001–0,003;
  - trocar o E por uma cópia do N não muda nada;
  - com o E congelado, a prob. sobe para 0,98–0,99 (artefato do NaN);
  - a mesma configuração do `E3WS_Ecuador.py` do Pablo (StationXML, `pb_inst=True`);
  - a P vira o argmax de uma curva quase plana;
  - mesmo assim, M (±0,25) e distância saíram razoáveis nos 5 eventos achados.
  - Perguntar ao Pablo.
- Diagnóstico do 3C (`analisar_probabilidades.py`):
  - gatilho nunca travado;
  - no dia 195, mesmo padrão do NZ: só o evento de 13,8 µm/s tem P ≈ 1 (0,998).
- **Decisão sugerida:** usar o **NZ** em 2014.

### 14. Por que o teste deu ~99 % e a validação, 5/9 (conceitos em CONCEITOS.md)
1. **Vazamento no ruído do teste.** O `treinar_DET.py` (linha 120) sorteia 10 % do ruído **janela a
   janela**.
   - As janelas têm 10 s com passo de 2 s, então vizinhas compartilham 8 s.
   - Além disso, o ruído do teste vem dos mesmos 24 dias do treino.
   - O "0 de 90.000" mede reconhecimento, não generalização.
2. **Os terremotos do `atr_eq` não são da ISPT.** A composição foi lida das colunas de metadados:
   - 167.525 janelas: STEAD 88.685, Japão 52.080, Chile 18.417, SASPe 8.343;
   - 3.297 estações; **0 da ISPT** e só 303 janelas de estações no Equador;
   - M de 3,0 a 9,0 (mediana 3,9) e distância de 1 a 200 km (mediana 103 km);
   - há 25.162 janelas de 100–200 km com M3,5–4,2, ou seja, eventos como os que foram perdidos
     existem no treino, mas registrados em outras estações.
   - O teste usa terremotos dessas mesmas bases, por isso parece fácil.
3. **Atalho provável: "fundo da ISPT ⇒ ruído".** Todo o ruído é da ISPT e nenhum terremoto é.
   - Um evento fraco na ISPT (distante ou pequeno) carrega o fundo da ISPT e vira "ruído".
   - Só os eventos que dominam o fundo passam. Isso explica as perdas a > 100 km e os microssismos
     com P ≈ 0 (item 12).
   - É o mesmo tipo de erro do HHE (item 10).
4. **Amostra pequena:** com 9 eventos, 5/9 tem incerteza grande (intervalo de 95 % ≈ 21–86 %).
   - Algumas perdas podem nem ser visíveis na ISPT; falta conferir a SNR dos 4 eventos perdidos.
- **Próximos passos possíveis (discutir com o Pablo):**
  - teste honesto, separando o ruído por dia;
  - conferir a SNR dos eventos perdidos;
  - pôr terremotos **registrados na ISPT** no treino (eventos IG-EPN de outros anos);
  - ou somar ruído da ISPT às formas de onda dos terremotos do treino (data augmentation; exige as
    formas de onda, não só as features).

## 2026-12-01

### 15. Respostas do Pablo: catálogo, falsos positivos, taxa de disparo e picker
**Catálogo:** o Pablo não tem um mais completo e sugeriu baixar do IG-EPN.
- O site tem um formulário em https://www.igepn.edu.ec/catalogos-sismicos/formulario-catalogos-sismicos.
  A página é montada por JavaScript e talvez exija cadastro. **Preencher no navegador.**
- Não há serviço FDSN de eventos do IG-EPN.
- O boletim do ISC (`isc.ac.uk/fdsnws/event`) tem só **13 eventos** em 2014 a < 200 km da ISPT,
  contra 53 da nossa cópia do IG-EPN. Não serve.

**Falsos positivos e taxa de disparo** (`scripts/taxas_deteccao.py`, saída em
`results/taxas_deteccao.txt`; limiar 0,80; 13 dias; fora dos 9 eventos do catálogo = 1.121.641 janelas):

| | 3C | NZ |
|---|---|---|
| Janelas de ruído classificadas como ruído | 99,998 % | 99,989 % |
| Janelas com P ≥ 0,80 fora de eventos | 10 (0,0009 %) | 19 (0,0017 %) |
| Disparos fora do catálogo | 3 (0,23/dia) | 5 (0,38/dia) |
| Desses, falsos de verdade (conferidos) | 1 (glitch) | 1 (glitch) |
| Eventos do catálogo com disparo | 2/9 (22 %) | 5/9 (56 %) |
| a < 100 km | 1/3 | **3/3** |
| a ≥ 100 km | 1/6 | 2/6 |

- Os outros disparos fora do catálogo são terremotos reais com M < 3,5: 14/07 23:46, 01/08 16:05,
  13/06 18:40 e 18:45. A figura do picker abaixo mostra P clara em todos.

**Picker: o Pablo tinha razão, e isto corrige o item 13 e o item 3.**
- A saída do picker não é uma probabilidade calibrada. O que importa é o **máximo** da curva nos 8 s.
- Teste: `scripts/conferir_picks.py` compara a P do E3WS com um pick AIC no Z (1–15 Hz).
  Figura: `results/validacao_NZ/conferir_picks.png`.
  - **HHE normal (5 casos):** a P do E3WS fica a no máximo 0,14 s do AIC. O pick funciona.
  - **HHE congelado (5 casos):** a P sai **0,64–1,74 s adiantada**, antes da chegada.
- **Correção** (`scripts/testar_pick_copia_N.py`): trocar o E por uma cópia do N, só no picker,
  deixa os 10 picks a no máximo 0,14 s do AIC. Com o HHE normal, a troca não muda nada.
- **Aplicado no `e3ws_dia.py`:** se o HHE está congelado nos 8 s do picker, usa uma cópia do N.
  - Vale para as próximas rodadas.
  - As pastas `validacao_*` foram geradas antes da correção, então os picks e a fonte do 1º semestre
    nelas ainda têm o adiantamento.

## 2026-12-04

### 16. Apresentação para a reunião com a equipe francesa e rodada de junho/2014
- **Apresentação:** `APRESENTACAO_ISPT2014_EN.pptx`, em inglês, gerada por `scripts/gerar_apresentacao.py`.
  - Estrutura: pergunta e objetivo, estação e dados, pedidos do Pablo, experimentos (tempo e dados),
    configuração do PC, método, tabela comparativa, matriz de confusão, gráfico de eventos, limitações
    e apoio necessário (Quentin).
  - Arial, mínimo 16 pt, fundo branco. Notas do apresentador em português.
- **Métricas no formato do artigo** (Lara et al., 2023), em `scripts/metricas_artigo.py` → `results/metricas_artigo.txt`:
  - Tabela 2 (teste): acurácia de 100 % no ruído e de 99,97 % (N+Z) e 99,99 % (3C) nos terremotos.
  - Seção 4.4 (operação contínua): prob. média de P no ruído de 0,00004 (N+Z), contra 0,00017 no artigo;
    erro de magnitude de +0,09 ± 0,13 (n=5), contra −0,2 ± 0,2 no artigo.
  - Pick contra o AIC: MAE de 0,56 s antes da correção e de **0,07 s depois** (artigo: 0,10 s).
  - Fonte, 46 s: MAE de 0,14 em magnitude e de 14 km em distância (n=5).
- **Rodada de junho/2014:** com 10 processos, o PC travou porque a RAM de 16 GB acabou. Terminaram só os
  dias 155, 157 e 161, todos sem detecções.
  - Os dias em volta de 13/06 (160, 162–166) foram refeitos com **6 processos em prioridade baixa**
    (`results/dias_junho2014_seq.csv`).
  - **Regra prática:** no máximo 6 processos do `e3ws_dia.py` neste PC.
  - **Resultado** (`results/junho2014_NZ_seq_log.txt`): ~47 min por dia com 6 processos.
    - **Total:** 6 detecções em 9 dias (155, 157, 160–166).
    - **13/06:** M4,6 (18:10), réplicas às 18:40 e 18:45, M3,8 (19:16) e o glitch das 15:03.
    - **14/06 04:59:** um terremoto **real fora do catálogo** (P e S nítidas, S−P ≈ 3 s, ~20 km).
    - **Perdidos:** os eventos do catálogo de 11/06 e de 14/06 22:38, a mais de 120 km.
    - **Picks:** já com a correção do HHE congelado (o M4,6 tem P em 18:10:49,0, igual ao AIC).
- **Catálogo:** o IG-EPN não oferece serviço FDSN, e o ISC só tem 13 eventos. Fica pendente o
  formulário do IG-EPN. Antes de rodar o ano inteiro, discutir com o Pablo o
  picker e a sensibilidade (item 12).

## 17. Versão da Figura 4.8 da tese para a ISPT (04/12/2026)

- **Pedido:** refazer, para a ISPT, o gráfico principal da seção 4.3 da tese (Figura 4.8, p. 122 do PDF:
  SALI, 2013–2021), ainda sem a taxa de momento do GNSS.
- **Script:** `scripts/figura_tipo_48.py <cat_origen>` → `results/fig48_ispt_2014.png` e `results/fig48_ispt_junho.png`.
  - Mesmos eixos da tese: tempo × magnitude do E3WS, cor = distância estimada pelo E3WS (modelos de 46 s).
  - Junta as deteccões N+Z da validação e de junho (20 dias). Nos dias rodados duas vezes, fica a rodada de junho.
  - Círculos cinza: catálogo IG-EPN a até 200 km (53 eventos em 2014). Faixas azuis: dias processados.
  - Faixa vermelha vazia em cima: lugar da taxa de momento (dados a pedir ao Nocquet).
  - O glitch de 13/06 15:03 aparece como "x" (falso alarme).
- **Apresentação:** dois slides novos antes das limitações (ano inteiro e zoom em 13–14/06). Total: 15 slides.
  `gerar_apresentacao.py` agora aceita um nome de saída opcional (útil quando o .pptx está aberto no PowerPoint).
- **Revisão da apresentação (pedido do usuário):** saíram os dois gráficos de barras (eventos da validação e
  junho). Entrou um slide com o **catálogo de referência da validação** (os 9 eventos do IG-EPN e o que cada
  detector achou). Nos gráficos da Fig. 4.8, a faixa da taxa de momento saiu: agora ela aparece só na
  legenda, como pendente, e a legenda fica embaixo do gráfico. Total: 14 slides.

## 18. Jul–dez de 2014 com os 3 canais bons, detector 3C (04/12/2026, antes da reunião)

- **Pedido:** pegar os eventos do catálogo num período com os 3 canais bons e fazer um gráfico só,
  no modelo da Fig. 4.8. Não havia tempo para rodar os 176 dias (~1 h/dia/processo).
- **Detector original do repositório** (`models/DET/DET_SLRZ...`, tipo `ART` no `e3ws_dia.py`):
  - passa de P 0,99 nos 26 eventos de jul–dez (`results/prob_eventos_jul_dez_ART.txt`);
  - mas, num dia calmo (195), chama de P **45 % das janelas de ruído** (`scripts/ruido_detector_original.py`).
  - **Conclusão:** ele "acha tudo" porque dispara em tudo. O treino com ruído da ISPT é necessário.
- **Teste em volta dos 26 eventos** (`scripts/fonte_eventos_catalogo.py` → `results/fonte_eventos_jul_dez_3C.csv`):
  - **3C:** 14 de 26 com a regra do gatilho (média de 3 ≥ 0,8); 19 de 26 contando o pico de P ≥ 0,8 (corrigido em 16/12/2026: antes dizia 20; recontado em `results/prob_eventos_jul_dez_3C.txt` e no CSV);
  - **N+Z:** fica abaixo do 3C quando o HHE está bom.
  - **Perdidos que chamam atenção:**
    - M4,9 de 29/11 (124 km): sinal claro, P fraca, P = 0,002;
    - M4,3 de 28/12 (58 km): **sem sinal na ISPT**, provável erro de hora ou local no catálogo;
    - M3,5 de 23/11 (42 km): o pico de P chega a 0,99, mas não dispara o gatilho.
- **Rodada contínua** em 6 dias (271, 272, 286, 311, 327, 362), `results/jul_dez_3C`: ~45 min por dia.
  - **6 detecções:** 4 eventos do catálogo e **2 terremotos reais fora do catálogo** (23/11 01:50 e
    20:17; S−P de ~12 s e ~7 s).
  - **0 falsos alarmes** em 515.335 janelas.
- **Figuras:**
  - `scripts/figura_48_jul_dez.py` → `results/fig48_ispt_jul_dez_3C.png` (Fig. 4.8);
  - `scripts/matriz_confusao_jul_dez.py 2` → `results/fig_matriz_jul_dez_3C.png` (matriz única);
  - `scripts/figura_410_ispt.py 311 <cat> results/jul_dez_3C 13.3833 13.4833` → zoom de 6 min no M4,0
    de 07/11, no padrão da Fig. 4.10 (3 canais × sem filtro / 1–7 Hz / 10–45 Hz).
- **Apresentação:** 15 slides. Entraram o slide de contexto (catálogo 2012–2023), a matriz única, a Fig. 4.8
  de jul–dez e a Fig. 4.10.
- **Catálogo:** a pasta `sismos_2012-202309_txt` que o usuário extraiu é idêntica à `pb_csv`.

## 19. Artigo para Metodologia da Pesquisa II (14/12/2026) → `paper/`

- **Pedido:** artigo curto em LaTeX com os resultados do exp02, seguindo `paper/PLANO_ARTIGO.md`.
- **Produzido:** `paper/main.tex` + `paper/sections/` (IEEE conference, inglês, 6 páginas, 4 figuras, 3 tabelas),
  `paper/refs.bib`, `paper/abstract_egu2027.md` e `paper/main.pdf`. Sem treino nem processamento contínuo.
- **Figuras novas em inglês** (`paper/scripts/`), só a partir de arquivos prontos: glitch × M4,6, matrizes de
  confusão e prob. de P em 13/06 (3C × NZ). A dos picks reaproveita `results/apresentacao_picks_en.png`.
- **Correções encontradas ao conferir as fontes** (o artigo usa os valores corrigidos):
  - no M4,6 de 13/06, o 3C chegou a **P = 0,78** numa janela (média de 3: 0,67), e não "≤ 0,001" como
    dizem o relatório e o `RELATORIO_validacao.md`. O evento continua não detectado (abaixo de 0,80);
  - jul–dez: o pico de P ≥ 0,8 vale para **19 de 26** eventos, e não 20 (item 18);
  - os dados brutos são de 125 Hz (reamostrados para 100 Hz pelas funções do E3WS);
  - a cópia do N no lugar do E congelado vale só para o picker, não para os modelos de fonte.
- **Fontes dos números:** `paper/fontes/numeros_extra.txt` (`paper/scripts/numeros_extra.py`) e
  `paper/fontes/ruido_detector_original_dia195.txt` (saída do teste do item 18, que não tinha sido salva).
- **Pendências:** ver a lista de TODO em `paper/README.md`.
