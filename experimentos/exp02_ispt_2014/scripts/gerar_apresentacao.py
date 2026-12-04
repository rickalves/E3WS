# -*- coding: utf-8 -*-
"""Gera a apresentacao (PowerPoint, em ingles) para a reuniao com a equipe francesa (versao 2).

Estrutura pedida: pergunta e objetivo; estacao e dados; o que o Pablo pediu; experimentos rodados
(tempo e quantidade de dados); configuracao do PC; metodo; tabela comparativa com as metricas do
artigo (Lara et al., 2023); catalogo de referencia da validacao; matriz de confusao; versao da
Figura 4.8 da tese (ano de 2014 e zoom em 13-14/06); limitacoes e apoio.
Layout limpo, fundo branco, Arial, nenhum texto abaixo de 16 pt. Notas do apresentador em portugues.

Uso (a partir de experimentos/exp02_ispt_2014):
  python scripts/gerar_apresentacao.py
Saida: APRESENTACAO_ISPT2014_EN.pptx
Antes, rode: metricas_artigo.py, avaliar_validacao e figura_tipo_48.py.
"""
import os                                        # conferir se arquivos existem
import json                                      # ler as metricas
import pandas as pd                              # tabelas
from pptx import Presentation                    # cria o PowerPoint
from pptx.util import Inches, Pt                 # medidas
from pptx.dml.color import RGBColor              # cores
from pptx.enum.shapes import MSO_SHAPE           # formas
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR  # alinhamento

import sys                                        # argumentos
SAIDA = sys.argv[1] if len(sys.argv) > 1 else "APRESENTACAO_ISPT2014_EN.pptx"   # arquivo gerado (opcional: outro nome)
FONTE = "Arial"                                  # fonte unica
MIN = 16                                         # menor tamanho de letra permitido

# ---------------- Cores (fundo branco, um azul e um laranja de destaque) ----------------
AZUL = RGBColor(0x1C, 0x5C, 0x8A)                # cor principal (titulos, destaques)
LARANJA = RGBColor(0xD9, 0x5D, 0x27)             # problemas / alertas
TINTA = RGBColor(0x1F, 0x29, 0x33)               # texto
CINZA = RGBColor(0x5F, 0x67, 0x70)               # texto secundario
CLARO = RGBColor(0xF1, 0xF5, 0xF8)               # fundo dos cartoes e linhas de tabela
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
texto(s, ["**Henrique Raulino** · M.Sc. student",
          "Graduate Program in Electrical and Computer Engineering (PPGEEC)",
          "Federal University of Ceará (UFC) · Fortaleza, Brazil",
          "Advisor: Carlos Alexandre · Co-advisor: Pablo Lara"], 0.8, 4.35, 11.5, 1.8, tam=20, cor=TINTA)
texto(s, "Progress report · 4 December 2026", 0.8, 6.45, 11.5, 0.5, tam=18, cor=CINZA)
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

# ===================== 3b. Contexto: sismicidade do catalogo IG-EPN perto da ISPT, 2012-2023 =====================
# figura feita por scripts/contexto_catalogo_igepn.py (raio de 100 km)
if os.path.exists("results/contexto_igepn_2012_2023.png"):
    s = slide("IG-EPN seismicity within 100 km of ISPT, 2012–2023", "Context")
    fig = s.shapes.add_picture("results/contexto_igepn_2012_2023.png", Inches(0), Inches(1.6), height=Inches(5.0))
    fig.left = int((pres.slide_width - fig.width) / 2)   # centraliza
    texto(s, "2014 (grey band) is a quiet year in the catalog: 24 events within 100 km, against 156 in 2016 "
             "(Pedernales aftershocks). Catalog copy with M ≥ 3.5 only.", 0.6, 6.65, 12.1, 0.7, tam=16, cor=CINZA)
    notas(s, "Contexto: catálogo do IG-EPN a até 100 km da ISPT, de 2012 a 2023. Em cima, latitude do epicentro "
             "ao longo do tempo; embaixo, eventos por mês. 2014 (faixa cinza) é um ano calmo no catálogo: só 24 "
             "eventos. Por isso um catálogo mais completo, feito com a própria estação, é importante.")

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
        ["8", "June 2014 with N+Z", "9 full days", "~47 min/day"],
        ["9", "Jul–Dec 2014 (3 channels OK) with 3C", "26 catalog events + 6 full days", "~1 h"]]
tabela(s, exps, 0.6, 1.9, [0.5, 5.3, 4.4, 1.9], alt_linha=0.5, tam=17, centro_desde=3)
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

# ===================== 8. Catalogo de referencia da validacao =====================
ev = pd.read_csv("results/avaliacao_validacao/eventos_catalogo.csv")   # 9 eventos IG-EPN (avaliar_validacao)
linhas = [["Origin time (UTC)", "M", "Dist. (km)", "Depth (km)", "HHE", "3C", "N+Z: M / km"]]
dest = set()                                     # celulas em destaque (detectados)
for i, e in ev.iterrows():                       # uma linha por evento
    nz = "%.1f / %.0f" % (e.NZ_mag46, e.NZ_dis46) if e.NZ_prob >= 0.8 else "missed"   # N+Z achou?
    linhas.append([e.hora[:16], "%.1f" % e.mag, "%.0f" % e.dist_km, "%.0f" % e.prof_km,
                   "frozen" if e.hhe_congelado else "ok", "yes" if e["3C_prob"] >= 0.8 else "no", nz])
    if e.NZ_prob >= 0.8:
        dest.add((i + 1, 6))
s = slide("Reference catalog used for validation", "Validation data")
tabela(s, linhas, 0.6, 1.85, [2.8, 0.9, 1.5, 1.6, 1.4, 1.2, 2.7], alt_linha=0.44, tam=16, destaque=dest)
texto(s, "IG-EPN catalog (copy from P. Lara, M ≥ 3.5): the %d events within 200 km of ISPT on the 13 validation "
         "days (7 days with events + 6 quiet days). Detection = mean P probability ≥ 0.8. "
         "N+Z column: magnitude and distance estimated by E3WS." % len(ev), 0.6, 6.35, 12.1, 0.9, tam=16, cor=CINZA)
notas(s, "Este é o catálogo de referência da validação: os 9 eventos do IG-EPN a até 200 km da ISPT nos 13 dias "
         "que não entraram no treino. O detector com o canal E (3C) acha 2; o sem o canal E (N+Z) acha 5, "
         "incluindo os 3 a menos de 100 km. Os perdidos estão todos a mais de 100 km.")

# ===================== 9. Tabela comparativa (metricas do artigo) =====================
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

# ===================== 10. Matriz de confusao (uma so, imagem do python) =====================
# figura feita por scripts/matriz_confusao_jul_dez.py
if os.path.exists("results/fig_matriz_jul_dez_3C.png"):
    s = slide("Confusion matrix: E3WS detections, Jul–Dec 2014 (3C)", "Results")
    fig = s.shapes.add_picture("results/fig_matriz_jul_dez_3C.png", Inches(0), Inches(1.6), height=Inches(5.1))
    fig.left = int((pres.slide_width - fig.width) / 2)   # centraliza
    notas(s, "Matriz só das detecções (a célula ruído-ruído não entra: o que não foi detectado já é ruído). "
             "O E3WS detectou 16 terremotos: 14 do catálogo e 2 reais que o catálogo não tem, conferidos no "
             "sismograma. Perdeu 12 eventos do catálogo e não teve nenhum falso alarme nos 6 dias rodados em "
             "contínuo. Precisão de 100%: tudo o que ele detecta é terremoto. Recall de 54% contra o catálogo.")

# ===================== 11. Versao da Figura 4.8 da tese: jul-dez, 3 canais bons, detector 3C =====================
# figura feita por scripts/figura_48_jul_dez.py (rode antes fonte_eventos_catalogo.py e e3ws_dia.py)
if os.path.exists("results/fig48_ispt_jul_dez_3C.png"):
    ev = pd.read_csv("results/fonte_eventos_jul_dez_3C.csv")   # 26 eventos do catalogo e o que o E3WS achou
    perto = ev[ev.dist_km <= 100]                # eventos a ate 100 km
    s = slide("ISPT version of thesis Fig. 4.8: Jul–Dec 2014, 3 channels", "First catalog results")
    fig = s.shapes.add_picture("results/fig48_ispt_jul_dez_3C.png", Inches(0), Inches(1.6), height=Inches(4.95))
    fig.left = int((pres.slide_width - fig.width) / 2)   # centraliza
    texto(s, "3C detector, threshold 0.8. Catalog events: %d of %d detected (%d of %d within 100 km). "
             "One M4.3 (28 Dec) shows no signal at ISPT; one M3.5 at 42 km peaks at P = 0.99 but does not trigger."
          % (ev.detectado.sum(), len(ev), perto.detectado.sum(), len(perto)), 0.6, 6.6, 12.1, 0.8, tam=16, cor=CINZA)
    notas(s, "Gráfico no modelo da Figura 4.8 da tese, só para o período com os 3 canais bons (9 de julho a 31 de "
             "dezembro), com o detector de 3 componentes. Em volta dos 26 eventos do catálogo, o E3WS detecta %d. "
             "O detector original do repositório, sem treino na ISPT, pega todos, mas chama de onda P 45%% do ruído "
             "da ISPT: por isso foi preciso treinar com ruído da estação. Os pontos coloridos dos dias de rodada "
             "contínua incluem eventos que o catálogo não tem. A taxa de momento do GNSS está pendente." % ev.detectado.sum())

# ===================== 11b. Sismogramas de um dia, no modelo da Figura 4.10 da tese =====================
# figura feita por scripts/figura_410_ispt.py <dia> (DIA_410 = dia escolhido)
DIA_410, ZOOM_410 = 311, "_13.4208h-13.4375h"     # dia e zoom mostrados (13:25:15-13:26:15, M4.0 a 24 km)
if os.path.exists("results/fig410_ispt_dia%03d%s.png" % (DIA_410, ZOOM_410)):
    s = slide("Waveforms as in thesis Fig. 4.10: M4.0 at 24 km, 7 Nov 2014", "First catalog results")
    fig = s.shapes.add_picture("results/fig410_ispt_dia%03d%s.png" % (DIA_410, ZOOM_410), Inches(0), Inches(1.5), width=Inches(12.6))
    fig.left = int((pres.slide_width - fig.width) / 2)   # centraliza
    # sem rodape: a figura ocupa a largura do slide e a legenda dela explica as linhas
    notas(s, "Mesmo formato da Figura 4.10 da tese (que mostra ISPT e SALN em 6 de fevereiro de 2013), aqui só "
             "com a ISPT: um dia inteiro, três componentes, sem filtro, 1-7 Hz e 10-45 Hz. As linhas laranja são "
             "as detecções do E3WS e as pontilhadas são os eventos do catálogo. Serve para conferir a olho que as "
             "detecções são terremotos reais.")

# ===================== Limitacoes =====================
s = slide("Limitations of the experiment", "Limitations")
lista(s, ["**Sensitivity:** the detector responds to M ~3 and above; micro-earthquakes (≤ 2 µm/s) get P ≈ 0, "
          "so it cannot yet measure micro-seismicity rates",
          "**Training data:** no earthquake recorded at ISPT is in the training set; all noise is from ISPT. "
          "The model may have learned \"looks like ISPT background ⇒ noise\"",
          "**Optimistic test:** overlapping noise windows from the training days inflate the 90/10 scores",
          "**Reference catalog:** only M ≥ 3.5, so recall below M 3.5 cannot be measured",
          "**Recall (Jul–Dec, 3C):** 14 of 26 catalog events; the original detector catches all 26 but calls "
          "45 % of ISPT noise P, so ISPT-specific training is required",
          "**Computing:** ~1 h per day of data; the full year needs 1.5–2.5 days on this PC"],
     0.6, 1.95, 12.1, 5.2, tam=18, espaco=10)
notas(s, "Seja direto sobre as limitações. A principal: o detector ainda não vê os microssismos, que são "
         "justamente os mais importantes para estudar os slow slips. A causa provável está no conjunto de "
         "treino, e é aí que precisamos de ajuda.")

# ===================== Apoio e proximos passos =====================
s = slide("Support needed and next steps", "Next steps")
texto(s, "**Main goal:** improve E3WS and build an E3WS model that detects **micro-seismicity** at ISPT",
      0.6, 1.75, 12.1, 0.5, tam=20, cor=TINTA)
cartao(s, 0.6, 2.45, 7.6, 4.6, cor=RGBColor(0xFB, 0xEE, 0xE8), nome="support")
texto(s, "Support needed", 0.9, 2.6, 7.0, 0.5, tam=22, cor=LARANJA, negrito=True)
lista(s, ["**Quentin Bletery:** advice on training E3WS with **small, local earthquakes** "
          "(ISPT events, data augmentation)",
          "**Quentin Bletery:** access to the **supercomputer** to run the tests on **all years** of ISPT data",
          "**Jean-Mathieu Nocquet:** the **GNSS moment-rate series** and **SSE timing** for La Plata",
          "**Jean-Mathieu Nocquet:** advice on how to **correlate GNSS / SSE with the E3WS detections**"],
      0.9, 3.2, 7.0, 3.8, tam=17, espaco=10)
cartao(s, 8.45, 2.45, 4.3, 4.6, nome="next")
texto(s, "Next steps", 8.7, 2.6, 3.9, 0.5, tam=22, cor=AZUL, negrito=True)
lista(s, ["Retrain with ISPT earthquakes",
          "Honest test: split noise by day",
          "Run all years on the cluster",
          "Full IG-EPN catalog → Mc",
          "Rate vs GNSS moment rate"],
      8.7, 3.2, 3.9, 3.8, tam=17, espaco=10)
notas(s, "Feche com o objetivo principal: melhorar o E3WS e criar um modelo que detecte microssismicidade na ISPT. "
         "Apoio, por pessoa: ao Quentin Bletery, orientação para treinar o E3WS com terremotos pequenos e locais e "
         "acesso ao supercomputador para rodar todos os anos (no PC leva ~45 min por dia de dado); ao Jean-Mathieu "
         "Nocquet, a série de taxa de momento do GNSS, as datas dos slow slips e orientação sobre como correlacionar "
         "GNSS/SSE com as detecções do E3WS (os dois colaboram na seção 4.3 da tese do Pablo). Depois, os próximos passos.")

pres.save(SAIDA)                                 # grava
print("Apresentacao salva em", SAIDA, "|", len(pres.slides), "slides")
