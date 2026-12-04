# -*- coding: utf-8 -*-
"""Gera a apresentacao (PowerPoint, em ingles) para a reuniao com a equipe francesa (versao 2).

Estrutura pedida: pergunta e objetivo; estacao e dados; o que o Pablo pediu; experimentos rodados
(tempo e quantidade de dados); configuracao do PC; metodo; tabela comparativa com as metricas do
artigo (Lara et al., 2023); matriz de confusao; grafico dos eventos detectados; limitacoes e apoio.
Layout limpo, fundo branco, Arial, nenhum texto abaixo de 16 pt. Notas do apresentador em portugues.

Uso (a partir de experimentos/exp02_ispt_2014):
  python scripts/gerar_apresentacao.py
Saida: APRESENTACAO_ISPT2014_EN.pptx
Antes, rode: metricas_artigo.py e taxas_deteccao.py. O slide de junho usa results/junho2014_NZ.
"""
import os                                        # conferir se arquivos existem
import glob                                      # listar arquivos
import json                                      # ler as metricas
import pandas as pd                              # tabelas
from obspy import UTCDateTime                    # datas/horas
from obspy.geodetics import gps2dist_azimuth     # distancia entre pontos
from pptx import Presentation                    # cria o PowerPoint
from pptx.util import Inches, Pt                 # medidas
from pptx.dml.color import RGBColor              # cores
from pptx.enum.shapes import MSO_SHAPE           # formas
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR  # alinhamento
from pptx.chart.data import CategoryChartData    # dados de grafico
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_LABEL_POSITION   # opcoes de grafico

import sys                                        # argumentos
SAIDA = sys.argv[1] if len(sys.argv) > 1 else "APRESENTACAO_ISPT2014_EN.pptx"   # arquivo gerado (opcional: outro nome)
CAT = "D:/Downloads/E3WS_Ecuador/E3WS_Ecuador/old/Catalogo/pb_csv/cat_origen_2012_sep2023.txt"   # IG-EPN
STA_LAT, STA_LON = -1.262263, -81.0748           # posicao da ISPT
FONTE = "Arial"                                  # fonte unica
MIN = 16                                         # menor tamanho de letra permitido

# ---------------- Cores (fundo branco, um azul e um laranja de destaque) ----------------
AZUL = RGBColor(0x1C, 0x5C, 0x8A)                # cor principal (titulos, destaques)
LARANJA = RGBColor(0xD9, 0x5D, 0x27)             # problemas / alertas
TINTA = RGBColor(0x1F, 0x29, 0x33)               # texto
CINZA = RGBColor(0x5F, 0x67, 0x70)               # texto secundario
CLARO = RGBColor(0xF1, 0xF5, 0xF8)               # fundo dos cartoes e linhas de tabela
LINHA = RGBColor(0xD5, 0xDD, 0xE4)               # linhas finas
BRANCO = RGBColor(0xFF, 0xFF, 0xFF)              # branco
VERDE = RGBColor(0x2E, 0x7D, 0x4F)               # "feito"

pres = Presentation()                            # apresentacao vazia
pres.slide_width, pres.slide_height = Inches(13.333), Inches(7.5)   # 16:9
VAZIO = pres.slide_layouts[6]                    # layout em branco
M = json.load(open("results/metricas_artigo.json"))   # metricas no formato do artigo


def texto(s, txt, x, y, w, h, tam=18, cor=TINTA, negrito=False, alinha=PP_ALIGN.LEFT,
          ancora=MSO_ANCHOR.TOP, italico=False):
    """Caixa de texto (txt: string ou lista de paragrafos). Nunca abaixo de MIN pt."""
    assert tam >= MIN, "texto abaixo de %d pt" % MIN
    cx = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = cx.text_frame; tf.word_wrap = True; tf.vertical_anchor = ancora
    tf.margin_left = tf.margin_right = Inches(0); tf.margin_top = tf.margin_bottom = Inches(0.02)
    for i, par in enumerate(txt if isinstance(txt, list) else [txt]):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = alinha; p.space_after = Pt(4)
        for k, parte in enumerate(par.split("**")):   # trechos entre ** em negrito
            if not parte: continue
            r = p.add_run(); r.text = parte
            f = r.font; f.size = Pt(tam); f.name = FONTE; f.color.rgb = cor
            f.bold = negrito or (k % 2 == 1); f.italic = italico
    return cx


def lista(s, itens, x, y, w, h, tam=18, cor=TINTA, espaco=10):
    """Lista com marcadores de verdade (aceita **negrito**)."""
    assert tam >= MIN
    cx = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = cx.text_frame; tf.word_wrap = True; tf.margin_left = tf.margin_right = Inches(0)
    for i, item in enumerate(itens):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(espaco)
        pPr = p._p.get_or_add_pPr()              # recuo e marcador no XML do paragrafo
        pPr.set("marL", str(Inches(0.3))); pPr.set("indent", str(-Inches(0.3)))
        pPr.append(pPr.makeelement("{http://schemas.openxmlformats.org/drawingml/2006/main}buChar", {"char": "•"}))
        for k, parte in enumerate(item.split("**")):
            if not parte: continue
            r = p.add_run(); r.text = parte
            r.font.size = Pt(tam); r.font.name = FONTE; r.font.color.rgb = cor; r.font.bold = (k % 2 == 1)
    return cx


def cartao(s, x, y, w, h, cor=CLARO, nome="card"):
    """Retangulo arredondado sem borda e sem sombra."""
    r = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    r.adjustments[0] = 0.06; r.fill.solid(); r.fill.fore_color.rgb = cor
    r.line.fill.background(); r.shadow.inherit = False; r.name = nome
    return r


def tabela(s, linhas, x, y, larguras, alt_linha=0.5, tam=17, destaque=(), cab_cor=AZUL, centro_desde=1):
    """Tabela nativa: 1a linha = cabecalho. destaque = {(i, k)} celulas em negrito azul."""
    assert tam >= MIN
    t = s.shapes.add_table(len(linhas), len(linhas[0]), Inches(x), Inches(y),
                           Inches(sum(larguras)), Inches(alt_linha * len(linhas))).table
    for k, wd in enumerate(larguras):
        t.columns[k].width = Inches(wd)
    for i, lin in enumerate(linhas):
        t.rows[i].height = Inches(alt_linha)
        for k, val in enumerate(lin):
            c = t.cell(i, k); c.text = str(val); c.vertical_anchor = MSO_ANCHOR.MIDDLE
            c.margin_left = c.margin_right = Inches(0.1)
            p = c.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if k >= centro_desde else PP_ALIGN.LEFT
            r = p.runs[0] if p.runs else p.add_run()   # celula vazia: cria um trecho vazio para formatar
            f = r.font; f.size = Pt(tam); f.name = FONTE
            f.bold = (i == 0) or ((i, k) in destaque)
            f.color.rgb = BRANCO if i == 0 else (AZUL if (i, k) in destaque else TINTA)
            c.fill.solid(); c.fill.fore_color.rgb = cab_cor if i == 0 else (CLARO if i % 2 else BRANCO)
    return t


def slide(titulo, secao=None):
    """Slide branco com titulo sempre no mesmo lugar e, opcionalmente, o nome da secao acima."""
    s = pres.slides.add_slide(VAZIO)
    s.background.fill.solid(); s.background.fill.fore_color.rgb = BRANCO
    if secao:
        texto(s, secao.upper(), 0.6, 0.35, 12, 0.35, tam=16, cor=AZUL, negrito=True)
    texto(s, titulo, 0.6, 0.72, 12.1, 1.0, tam=30, cor=TINTA, negrito=True)
    return s


def notas(s, txt):
    """Notas do apresentador (em portugues)."""
    s.notes_slide.notes_text_frame.text = txt


# ===================== 1. Capa =====================
s = pres.slides.add_slide(VAZIO)
s.background.fill.solid(); s.background.fill.fore_color.rgb = BRANCO
texto(s, "Single-station seismicity at Isla de la Plata (ISPT), 2014", 0.8, 1.6, 11.7, 1.6, tam=40,
      cor=TINTA, negrito=True)
texto(s, "Training and validating an E3WS detector for a station above the La Plata slow-slip zone",
      0.8, 3.25, 11.5, 0.9, tam=22, cor=CINZA)
texto(s, ["**Henrique Raulino** · M.Sc. student, PPGEEC-UFC",
          "Advisor: Alexandre · Co-advisor: Pablo Lara"], 0.8, 4.7, 11.5, 1.0, tam=20, cor=TINTA)
texto(s, "Progress report · 4 December 2026", 0.8, 6.2, 11.5, 0.5, tam=18, cor=CINZA)
notas(s, "Apresente-se e diga em uma frase: estou aplicando o E3WS numa única estação (ISPT) em 2014 para "
         "montar um catálogo e depois comparar com os slow slips. Hoje mostro o que foi feito até agora.")

# ===================== 2. Pergunta e objetivo =====================
s = slide("Did seismicity at La Plata change during 2014, and does it follow slow slip?", "Research question")
cartao(s, 0.6, 2.0, 5.9, 4.6, nome="question")
texto(s, "Question", 0.95, 2.25, 5.2, 0.5, tam=22, cor=AZUL, negrito=True)
lista(s, ["Did the number of earthquakes near Isla de la Plata **increase during 2014**?",
          "Do seismic swarms **coincide with slow-slip events** and the **GNSS moment rate**?"],
      0.95, 2.9, 5.3, 3.5, tam=20)
cartao(s, 6.85, 2.0, 5.9, 4.6, nome="objective")
texto(s, "Objective", 7.2, 2.25, 5.2, 0.5, tam=22, cor=AZUL, negrito=True)
lista(s, ["Build a **single-station catalog** for ISPT, 2014, with E3WS",
          "Replicate the SALI analysis of P. Lara's thesis (section 4.3, with Q. Bletery and J.-M. Nocquet)",
          "Compare the seismicity rate with the GNSS moment rate"],
      7.2, 2.9, 5.3, 3.5, tam=20)
notas(s, "A pergunta da pesquisa: a sismicidade aumentou em 2014 e os enxames coincidem com slow slip? "
         "O objetivo deste experimento é o primeiro passo: um catálogo da ISPT feito com o E3WS, como a tese "
         "do Pablo fez com a estação SALI.")

# ===================== 3. Estacao e dados =====================
s = slide("Station EC.ISPT sits on the island, above the slow-slip zone", "Station and data")
tabela(s, [["Item", "Value"],
           ["Station", "EC.ISPT, Isla de la Plata (IG-EPN)"],
           ["Position", "1.26° S, 81.07° W"],
           ["Sensor", "Güralp CMG-3ESPC, 3 components, 125 Hz"],
           ["Period", "1 Jan – 31 Dec 2014 (365 days)"],
           ["Data volume", "1,095 daily files, 16.35 GB (miniSEED)"],
           ["Reference catalog", "IG-EPN copy, M ≥ 3.5 (from P. Lara)"]],
       0.6, 1.95, [3.0, 5.6], alt_linha=0.6, tam=18, centro_desde=9)
cartao(s, 9.5, 1.95, 3.25, 4.2, cor=RGBColor(0xFB, 0xEE, 0xE8), nome="hhe problem")
texto(s, "Data problem", 9.8, 2.15, 2.8, 0.5, tam=20, cor=LARANJA, negrito=True)
texto(s, ["East channel (HHE) **frozen from 1 Jan to 8 Jul 2014**",
          "Stuck at −8,382,254 counts, with spikes",
          "45 of the 140 features become empty"], 9.8, 2.75, 2.75, 3.3, tam=17, cor=TINTA)
notas(s, "A estação fica na própria ilha, em cima da zona de slow slip, por isso pode ver eventos pequenos. "
         "O problema dos dados: o canal leste ficou travado no primeiro semestre, e isso afeta o detector.")

# ===================== 4. O que o Pablo pediu =====================
s = slide("What Pablo asked, and where each item stands", "Requests from the co-advisor")
pedidos = [["Request", "Status"],
           ["Train the ISPT detector with ≥ 900k noise samples (baseline)", "Done: 900,000"],
           ["Use noise from the whole year, so HHE spikes are learned as noise", "Done: 24 days"],
           ["Test with and without the HHE channel, and report the problem", "Done: 3C vs N+Z"],
           ["Report false positives and how often it triggers on earthquakes", "Done"],
           ["Picker: use the curve maximum (no retraining needed)", "Done + frozen-HHE fix"],
           ["Get a fuller catalog from the IG-EPN website", "Requested (form)"]]
tabela(s, pedidos, 0.6, 1.95, [8.9, 3.2], alt_linha=0.62, tam=18,
       destaque={(i, 1) for i in range(1, 6)})
notas(s, "Lista do que o Pablo pediu e o status. Tudo feito, exceto o catálogo completo, que depende do "
         "formulário do IG-EPN.")

# ===================== 5. Experimentos rodados =====================
s = slide("Experiments run, with time and amount of data", "Experiments")
exps = [["#", "Experiment", "Data analysed", "Run time"],
        ["1", "Data inventory and channel check", "365 days × 3 channels (16.35 GB)", "minutes"],
        ["2", "Generic detector (SLRZ station) on ISPT", "1.5 h around one event", "minutes"],
        ["3", "Noise features for training", "24 days → 1,029,441 windows", "35 min"],
        ["4", "Train detector with HHE (3C, 140 features)", "167,525 quake + 900,000 noise", "22.8 min"],
        ["5", "Train detector without HHE (N+Z, 90 features)", "same set", "11.1 min"],
        ["6", "Full-day validation, both detectors", "13 days × 86,400 windows × 2", "~60 min/day"],
        ["7", "Diagnostics: probabilities, picker, glitch", "13 days + 10 detections", "~1 h"],
        ["8", "June 2014 with N+Z (in progress)", "up to 30 days", "~1 h/day"]]
tabela(s, exps, 0.6, 1.9, [0.5, 5.3, 4.4, 1.9], alt_linha=0.55, tam=17, centro_desde=3)
notas(s, "Os experimentos na ordem. Destaque: o treino é rápido na GPU (11 a 23 minutos); o que demora é "
         "rodar dias inteiros (cerca de 1 hora por dia por processo), porque o detector analisa 86.400 "
         "janelas por dia.")

# ===================== 6. Configuracao do PC =====================
s = slide("Computing setup: one desktop PC", "Hardware and software")
tabela(s, [["Component", "Specification"],
           ["CPU", "AMD Ryzen 7 5700X, 8 cores / 16 threads"],
           ["RAM", "16 GB"],
           ["GPU", "NVIDIA GeForce RTX 3050 (XGBoost gpu_hist)"],
           ["System", "Windows 11 Pro"],
           ["Software", "Python 3.9 · XGBoost 1.6.1 · ObsPy 1.3 · scikit-learn 1.1"]],
       0.6, 1.95, [2.4, 6.0], alt_linha=0.62, tam=18, centro_desde=9)
cartao(s, 9.4, 1.95, 3.35, 4.4, nome="throughput")
texto(s, "Throughput", 9.7, 2.15, 2.9, 0.5, tam=20, cor=AZUL, negrito=True)
texto(s, ["**~1 h** per day of data per process",
          "**6–10** days in parallel (RAM limit: 10 froze the PC)",
          "Full year: **~1.5–2.5 days** of compute"], 9.7, 2.75, 2.85, 3.5, tam=17)
notas(s, "Tudo rodou num PC comum. O gargalo é a memória: com 10 processos ao mesmo tempo o PC travou, "
         "com 6 funciona. Por isso o ano inteiro leva de 1,5 a 2,5 dias de processamento.")

# ===================== 7. Metodo =====================
s = slide("Method: E3WS with a detector trained for ISPT", "Method")
etapas = ["3-component\ndata", "10 s windows\n140 features", "XGBoost detector\nnoise / P / S",
          "Trigger\nmean 3 P ≥ 0.8", "Picker + source\nM, distance"]
bw, gap = 2.1, 0.4                               # largura das caixas e espaco entre elas
for k, et in enumerate(etapas):                  # fluxo do E3WS
    x = 0.6 + k * (bw + gap)
    cartao(s, x, 1.95, bw, 1.35, cor=AZUL if k == 2 else CLARO, nome="step %d" % (k + 1))
    texto(s, et, x + 0.1, 2.0, bw - 0.2, 1.25, tam=18, cor=BRANCO if k == 2 else TINTA, negrito=True,
          alinha=PP_ALIGN.CENTER, ancora=MSO_ANCHOR.MIDDLE)
    if k < 4:                                    # seta entre as caixas
        a = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x + bw + 0.07), Inches(2.5), Inches(0.26), Inches(0.3))
        a.fill.solid(); a.fill.fore_color.rgb = AZUL; a.line.fill.background(); a.shadow.inherit = False
tabela(s, [["Training set", "Source", "Windows"],
           ["Earthquakes (P, S)", "Official E3WS set: STEAD, Japan, Chile, Peru; M ≥ 3", "167,525"],
           ["Noise", "ISPT, 24 days over 2014 (13 with frozen HHE)", "900,000"],
           ["Validation", "13 full days not used in training", "~1.12 million"]],
       0.6, 3.8, [3.0, 6.8, 2.3], alt_linha=0.6, tam=18, centro_desde=2)
notas(s, "O E3WS corta o sinal em janelas de 10 s, calcula 140 características e o XGBoost classifica em "
         "ruído, onda P ou onda S. Treinei com os terremotos oficiais do E3WS e com ruído da própria ISPT.")

# ===================== 8. Tabela comparativa (metricas do artigo) =====================
d3, dn = M["cont_3C"], M["cont_NZ"]              # operacao continua
pk0, pk1 = M["pick_dif_original_s"], M["pick_dif_copia_N_s"]   # pick antes/depois
mg, ds = M["fonte_MAG"], M["fonte_DIS"]          # fonte (NZ)
s = slide("Comparative table, same metrics as the E3WS article", "Results")
tabela(s, [["Metric (as in Lara et al., 2023)", "With HHE (3C)", "Without HHE (N+Z)", "Article"],
           ["Test: noise accuracy", "%.2f %%" % M["det_3C"]["acc_ruido"], "%.2f %%" % M["det_NZ"]["acc_ruido"], "100.0 %"],
           ["Test: earthquake accuracy", "%.2f %%" % M["det_3C"]["acc_terremoto"], "%.2f %%" % M["det_NZ"]["acc_terremoto"], "99.9 %"],
           ["Continuous: false detections", "1 in 13 days", "1 in 13 days", "0 in 1 month"],
           ["Continuous: IG-EPN events detected", "%d / %d" % (d3["detectados"], d3["n_cat"]), "%d / %d" % (dn["detectados"], dn["n_cat"]), "14 detected"],
           ["Mean P probability on noise", "%.5f" % d3["p_ruido_media"], "%.5f" % dn["p_ruido_media"], "0.00017"],
           ["Magnitude error, mean ± STD", "%+.2f ± %.2f (n=2)" % (d3["mag_erro_media"], d3["mag_erro_std"]),
            "%+.2f ± %.2f (n=5)" % (dn["mag_erro_media"], dn["mag_erro_std"]), "−0.2 ± 0.2"],
           ["P pick MAE (vs AIC)", "same picker", "%.2f s (was %.2f s)" % (pk1["mae"], pk0["mae"]), "0.10 s"],
           ["Distance MAE, 46 s of P", "—", "%.0f km (n=5)" % ds["mae"], "≈ 9 km"]],
       0.6, 1.9, [4.6, 2.6, 2.9, 2.0], alt_linha=0.52, tam=17, destaque={(2, 2), (4, 2), (7, 2)})
texto(s, "Test = 90/10 split of the training data (optimistic). Continuous = 13 full held-out days. "
         "Article: test set and one month at station SLN1 (Peru).", 0.6, 6.7, 12.1, 0.6, tam=16, cor=CINZA)
notas(s, "Tabela no mesmo formato do artigo do E3WS. No teste os dois detectores ficam no nível do artigo. Em "
         "operação contínua, o N+Z acha mais eventos (5 de 9 contra 2 de 9), tem um único alarme falso e o "
         "erro de magnitude é parecido com o do artigo. O pick, depois da correção, tem erro médio de 0,07 s.")

# ===================== 9. Matriz de confusao =====================
s = slide("Confusion matrices: test set vs real days", "Results")
m = M["det_NZ"]["matriz"]                        # matriz 2x2 do teste (N+Z)
texto(s, "Test set, N+Z detector (article format)", 0.6, 1.9, 6.0, 0.5, tam=20, cor=AZUL, negrito=True)
tabela(s, [["", "True noise", "True earthquake"],
           ["Detected noise", "{:,}".format(m[0][0]), "{:,}".format(m[1][0])],
           ["Detected earthquake", "{:,}".format(m[0][1]), "{:,}".format(m[1][1])],
           ["Accuracy", "%.2f %%" % M["det_NZ"]["acc_ruido"], "%.2f %%" % M["det_NZ"]["acc_terremoto"]]],
       0.6, 2.5, [2.6, 1.7, 2.0], alt_linha=0.65, tam=18, destaque={(1, 1), (2, 2)})
texto(s, "13 full validation days, N+Z (events)", 7.1, 1.9, 5.7, 0.5, tam=20, cor=AZUL, negrito=True)
tabela(s, [["", "IG-EPN event", "No event"],
           ["Detected", "5", "1 (glitch)"],
           ["Not detected", "4 (> 100 km)", "~1.1 M win."],
           ["Recall", "56 %", ""]],
       7.1, 2.5, [1.95, 1.9, 1.8], alt_linha=0.65, tam=18, destaque={(1, 1)})
lista(s, ["The test is optimistic: noise windows overlap and come from the training days",
          "On real days: all 3 catalog events within 100 km detected; the 4 missed are beyond 100 km",
          "4 extra detections are real M < 3.5 earthquakes absent from the catalog"],
      0.6, 5.35, 12.1, 1.8, tam=18, espaco=6)
notas(s, "Esquerda: a matriz no formato da Tabela 2 do artigo, quase perfeita. Direita: o que acontece em dias "
         "reais. Acha 5 dos 9 eventos do catálogo, todos os que estão a menos de 100 km, e só um alarme falso.")

# ===================== 10. Grafico dos eventos detectados =====================
s = slide("Detected events on the 13 validation days", "Results")
dias = pd.read_csv("results/dias_validacao.csv").dia.tolist()   # dias de validacao
cat = pd.read_csv("results/avaliacao_validacao/eventos_catalogo.csv")   # 9 eventos IG-EPN
cat["dia"] = [UTCDateTime(h).julday for h in cat.hora]
contagem = {}                                    # deteccoes por dia, por detector
for tipo in ("3C", "NZ"):
    contagem[tipo] = [len(pd.read_csv("results/validacao_%s/det_2014%03d.csv" % (tipo, d))) for d in dias]
rotulos = [UTCDateTime(year=2014, julday=d).strftime("%d %b") for d in dias]   # "02 Jan"
ordem = sorted(range(len(dias)), key=lambda i: dias[i])   # em ordem de data
dados = CategoryChartData(); dados.categories = [rotulos[i] for i in ordem]
dados.add_series("IG-EPN events (M ≥ 3.5, < 200 km)", [int((cat.dia == dias[i]).sum()) for i in ordem])
dados.add_series("Detections, with HHE (3C)", [contagem["3C"][i] for i in ordem])
dados.add_series("Detections, without HHE (N+Z)", [contagem["NZ"][i] for i in ordem])
g = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.6), Inches(1.85), Inches(12.1), Inches(4.6), dados).chart
g.has_legend = True; g.legend.position = XL_LEGEND_POSITION.TOP; g.legend.include_in_layout = False
g.legend.font.size = Pt(16); g.legend.font.name = FONTE; g.legend.font.color.rgb = TINTA
for serie, cor in zip(g.series, (LARANJA, RGBColor(0x9A, 0xA5, 0xB1), AZUL)):
    serie.format.fill.solid(); serie.format.fill.fore_color.rgb = cor
g.plots[0].gap_width = 70; g.plots[0].overlap = -5
g.plots[0].has_data_labels = True                # numero em cima de cada barra
dl = g.plots[0].data_labels; dl.font.size = Pt(16); dl.font.name = FONTE; dl.font.color.rgb = TINTA
dl.position = XL_LABEL_POSITION.OUTSIDE_END; dl.show_value = True
for eixo in (g.category_axis, g.value_axis):     # eixos discretos, letras de 16 pt
    eixo.tick_labels.font.size = Pt(16); eixo.tick_labels.font.name = FONTE; eixo.tick_labels.font.color.rgb = CINZA
g.value_axis.major_gridlines.format.line.color.rgb = LINHA; g.value_axis.format.line.fill.background()
g.value_axis.major_unit = 1; g.value_axis.has_major_gridlines = True
g.value_axis.tick_labels.number_format = "0"; g.value_axis.tick_labels.number_format_is_linked = False   # inteiros
g.category_axis.format.line.color.rgb = LINHA
texto(s, "13 Jun: M4.6 at 14 km and aftershocks. HHE frozen until 8 Jul: the only 3C detection that day is the HHE glitch.",
      0.6, 6.6, 12.1, 0.7, tam=16, cor=CINZA)
notas(s, "Cada grupo de barras é um dia de validação. Laranja: eventos do catálogo; cinza: detector com o canal "
         "E; azul: sem o canal E. No primeiro semestre o detector com o canal E não vê nada; em 13 de junho, "
         "o N+Z pega o M4,6 e as réplicas.")

# ===================== 11. Junho de 2014 (se houver dados) =====================
arqs = sorted(glob.glob("results/junho2014_NZ/det_2014*.csv"))   # dias de junho ja processados
if any(f.endswith("det_2014164.csv") for f in arqs):   # so mostra se o dia 13/06 (sequencia do M4,6) ja rodou
    det = pd.concat([pd.read_csv(f).assign(dia=int(f[-7:-4])) for f in arqs], ignore_index=True)
    feitos = sorted(int(f[-7:-4]) for f in arqs)  # dias (juliano) processados
    c = pd.read_csv(CAT, comment="#", index_col=False, skipinitialspace=True)   # catalogo IG-EPN
    c["t"] = pd.to_datetime(c.time_value)
    c = c[(c.t >= "2014-06-01") & (c.t < "2014-07-01")].copy()
    c["dist"] = [gps2dist_azimuth(STA_LAT, STA_LON, a, b)[0] / 1000 for a, b in zip(c.latitude_value, c.longitude_value)]
    c = c[c.dist <= 200]; c["dia"] = c.t.dt.dayofyear
    s = slide("June 2014: the 13 June sequence and one event missing from the catalog", "First catalog results")
    d2 = CategoryChartData(); d2.categories = [UTCDateTime(year=2014, julday=d).strftime("%d %b") for d in feitos]
    d2.add_series("IG-EPN events (M ≥ 3.5, < 200 km)", [int((c.dia == d).sum()) for d in feitos])
    d2.add_series("E3WS-ISPT detections (N+Z)", [int((det.dia == d).sum()) for d in feitos])
    g = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.6), Inches(1.85), Inches(8.6), Inches(4.7), d2).chart
    g.has_legend = True; g.legend.position = XL_LEGEND_POSITION.TOP; g.legend.include_in_layout = False
    g.legend.font.size = Pt(16); g.legend.font.name = FONTE
    for serie, cor in zip(g.series, (LARANJA, AZUL)):
        serie.format.fill.solid(); serie.format.fill.fore_color.rgb = cor
    g.plots[0].has_data_labels = True; dl = g.plots[0].data_labels
    dl.font.size = Pt(16); dl.font.name = FONTE; dl.position = XL_LABEL_POSITION.OUTSIDE_END
    for eixo in (g.category_axis, g.value_axis):
        eixo.tick_labels.font.size = Pt(16); eixo.tick_labels.font.name = FONTE; eixo.tick_labels.font.color.rgb = CINZA
    g.value_axis.major_gridlines.format.line.color.rgb = LINHA; g.value_axis.format.line.fill.background()
    g.value_axis.major_unit = 1; g.value_axis.tick_labels.number_format = "0"   # so numeros inteiros
    g.value_axis.tick_labels.number_format_is_linked = False
    n_cat = int(c.dia.isin(feitos).sum())         # eventos do catalogo nos dias processados
    cartao(s, 9.6, 1.85, 3.15, 2.1, nome="det total")
    texto(s, str(len(det)), 9.9, 2.0, 2.6, 0.9, tam=44, cor=AZUL, negrito=True)
    texto(s, "detections in %d days (1 is the HHE glitch)" % len(feitos), 9.9, 2.95, 2.7, 0.9, tam=16, cor=CINZA)
    cartao(s, 9.6, 4.2, 3.15, 2.1, nome="cat total")
    texto(s, str(n_cat), 9.9, 4.35, 2.6, 0.9, tam=44, cor=LARANJA, negrito=True)
    texto(s, "IG-EPN events on the same days", 9.9, 5.3, 2.7, 0.9, tam=16, cor=CINZA)
    texto(s, "14 Jun: the detection (04:59, clear P and S, ~20 km) is not in the catalog; the catalog event that day "
             "(22:38) and on 11 Jun are > 120 km away and were missed.", 0.6, 6.65, 12.1, 0.7, tam=16, cor=CINZA)
    notas(s, "Dias de junho processados com o detector final (N+Z e pick corrigido). Em 13 de junho ele pega o "
             "M4,6 e três réplicas (e o glitch das 15:03). Em 14 de junho achou um terremoto real, a uns 20 km, "
             "que não está no catálogo: conferi no sismograma (P e S nítidas). Os eventos do catálogo que ele "
             "perdeu estão a mais de 120 km.")

# ===================== 12-13. Versao da Figura 4.8 da tese (se a figura existir) =====================
# figuras feitas por scripts/figura_tipo_48.py (rode antes); proporcao ~1,83 : 1
if os.path.exists("results/fig48_ispt_2014.png"):   # ano inteiro
    s = slide("ISPT version of thesis Fig. 4.8, without moment rate", "First catalog results")
    s.shapes.add_picture("results/fig48_ispt_2014.png", Inches(0.45), Inches(1.6), height=Inches(5.05))
    cartao(s, 9.6, 1.85, 3.15, 4.75, nome="how to read")
    texto(s, "How to read", 9.85, 2.0, 2.7, 0.5, tam=20, cor=AZUL, negrito=True)
    texto(s, ["Filled dot: E3WS detection; color = distance estimated by E3WS",
              "Grey ring: IG-EPN catalog event (≤ 200 km)",
              "Blue band: day already processed (20 of 365)",
              "Red strip: place for the GNSS moment rate"], 9.85, 2.6, 2.75, 3.9, tam=16, cor=TINTA)
    texto(s, "Same axes as the thesis: time vs E3WS magnitude, colored by E3WS distance. "
             "Running the whole year will fill the plot.", 0.6, 6.7, 12.1, 0.6, tam=16, cor=CINZA)
    notas(s, "Esta é a versão para a ISPT do gráfico mais importante da tese do Pablo (Figura 4.8, SALI 2013-2021): "
             "tempo no eixo x, magnitude do E3WS no y, cor = distância estimada pelo E3WS. Ainda falta a taxa de "
             "momento do GNSS (faixa vermelha, é o que pedimos ao Nocquet) e só 20 dos 365 dias foram processados "
             "(faixas azuis). Os círculos cinza são o catálogo IG-EPN para comparação. Com o ano todo rodado, o "
             "gráfico fica cheio como o da SALI.")
if os.path.exists("results/fig48_ispt_junho.png"):  # zoom de 13-14 de junho
    s = slide("Zoom: the 13–14 June 2014 sequence", "First catalog results")
    s.shapes.add_picture("results/fig48_ispt_junho.png", Inches(0.45), Inches(1.6), height=Inches(5.05))
    cartao(s, 9.6, 1.85, 3.15, 4.75, nome="what we see")
    texto(s, "What we see", 9.85, 2.0, 2.7, 0.5, tam=20, cor=AZUL, negrito=True)
    texto(s, ["M4.6 and M3.8 found, magnitudes within 0.1–0.3",
              "2 aftershocks the catalog does not list",
              "1 real event on 14 Jun, ~20 km, not in the catalog",
              "1 false alarm: HHE glitch at 15:03",
              "Missed: 14 Jun 22:38 (> 120 km)"], 9.85, 2.6, 2.75, 3.9, tam=16, cor=TINTA)
    texto(s, "All detections are within ~25 km of ISPT (dark colors): the station sees the local sequence well.",
          0.6, 6.7, 12.1, 0.6, tam=16, cor=CINZA)
    notas(s, "Zoom na sequência de 13 de junho. O E3WS acha o M4,6 e o M3,8 do catálogo com magnitude parecida, "
             "mais duas réplicas e um evento em 14 de junho que o catálogo não tem. O x laranja é o glitch do canal E. "
             "Todas as detecções estão perto da estação (cores escuras): é exatamente o tipo de enxame local que "
             "queremos comparar com os slow slips.")

# ===================== Limitacoes =====================
s = slide("Limitations of the experiment", "Limitations")
lista(s, ["**Sensitivity:** the detector responds to M ~3 and above; micro-earthquakes (≤ 2 µm/s) get P ≈ 0, "
          "so it cannot yet measure micro-seismicity rates",
          "**Training data:** no earthquake recorded at ISPT is in the training set; all noise is from ISPT. "
          "The model may have learned \"looks like ISPT background ⇒ noise\"",
          "**Optimistic test:** overlapping noise windows from the training days inflate the 90/10 scores",
          "**Reference catalog:** only M ≥ 3.5, so recall below M 3.5 cannot be measured",
          "**Small validation:** 9 catalog events in 13 days; HHE frozen for half of 2014 (no back-azimuth)",
          "**Computing:** ~1 h per day of data; the full year needs 1.5–2.5 days on this PC"],
     0.6, 1.95, 12.1, 5.2, tam=18, espaco=10)
notas(s, "Seja direto sobre as limitações. A principal: o detector ainda não vê os microssismos, que são "
         "justamente os mais importantes para estudar os slow slips. A causa provável está no conjunto de "
         "treino, e é aí que precisamos de ajuda.")

# ===================== Apoio e proximos passos =====================
s = slide("Support needed and next steps", "Next steps")
cartao(s, 0.6, 1.95, 6.0, 4.9, cor=RGBColor(0xFB, 0xEE, 0xE8), nome="support")
texto(s, "Support needed", 0.9, 2.15, 5.5, 0.5, tam=22, cor=LARANJA, negrito=True)
lista(s, ["**Quentin Bletery:** advice on training E3WS with **small, local earthquakes** "
          "(ISPT events, data augmentation) to reach micro-seismicity",
          "**Jean-Mathieu Nocquet:** the **GNSS moment-rate time series** for La Plata "
          "(2014 and other years) and the **SSE timing**"],
      0.9, 2.8, 5.4, 3.9, tam=18, espaco=14)
cartao(s, 6.9, 1.95, 5.85, 4.9, nome="next")
texto(s, "Next steps", 7.2, 2.15, 5.3, 0.5, tam=22, cor=AZUL, negrito=True)
lista(s, ["Retrain with ISPT earthquakes and a stricter noise mask",
          "Honest test: split noise by day",
          "Run all of 2014 and review detections",
          "Full IG-EPN catalog → completeness (Mc)",
          "Rate vs GNSS moment rate (cross-correlation)"],
      7.2, 2.8, 5.3, 3.9, tam=18)
notas(s, "Feche pedindo apoio, por pessoa: ao Quentin Bletery, orientação para treinar o E3WS com terremotos "
         "pequenos e locais (é a limitação principal); ao Jean-Mathieu Nocquet, a série de taxa de momento do GNSS "
         "e as datas dos slow slips (os dois colaboram na seção 4.3 da tese do Pablo). Depois, os próximos passos.")

pres.save(SAIDA)                                 # grava
print("Apresentacao salva em", SAIDA, "|", len(pres.slides), "slides")
