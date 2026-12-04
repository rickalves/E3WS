# -*- coding: utf-8 -*-
"""Matriz de confusao (imagem) so das deteccoes do E3WS 3C em 9 jul - 31 dez 2014 (3 canais bons).

Sem a celula "ruido -> ruido": se o E3WS nao detectou nada, aquilo ja e ruido, e contar janelas
de ruido nao diz nada sobre as deteccoes. Ficam as tres celulas que importam:
  - terremoto detectado = eventos do catalogo detectados + terremotos reais fora do catalogo
    (conferidos no sismograma);
  - terremoto perdido   = eventos do catalogo (26 a < 200 km) que o E3WS nao detectou;
  - falso alarme        = deteccoes que nao sao terremoto (6 dias de rodada continua).
Embaixo: precisao (quantas deteccoes sao terremotos) e recall (quantos eventos do catalogo foram achados).

Uso (a partir de experimentos/exp02_ispt_2014):
  python scripts/matriz_confusao_jul_dez.py <n_reais_fora_do_catalogo> [hora_falso1 hora_falso2 ...]
  (horas dos falsos alarmes no formato do P_AI, ex. 2014-10-13T05:12; sem elas = 0 falsos alarmes)
Saida: results/fig_matriz_jul_dez_3C.png
"""
import sys                                       # argumentos
import pandas as pd                              # tabelas
import matplotlib                                # graficos
matplotlib.use("Agg")                            # desenha sem abrir janela
import matplotlib.pyplot as plt                  # graficos

plt.rcParams.update({"font.family": "Arial", "font.size": 20})   # letras grandes (vai num slide)
n_reais = int(sys.argv[1])                       # terremotos reais detectados que o catalogo nao tem
fp = len(sys.argv[2:])                           # falsos alarmes

ev = pd.read_csv("results/fonte_eventos_jul_dez_3C.csv")   # 26 eventos do catalogo e o que o E3WS achou
vp_cat, fn = int(ev.detectado.sum()), int((~ev.detectado).sum())   # do catalogo: achados e perdidos
vp = vp_cat + n_reais                            # todos os terremotos detectados
precisao = 100 * vp / (vp + fp)                  # das deteccoes, quantas sao terremoto
recall = 100 * vp_cat / (vp_cat + fn)            # dos eventos do catalogo, quantos foram achados
print("detectados %d (%d do catalogo + %d novos) | perdidos %d | falsos %d | precisao %.0f%% | recall %.0f%%" % (
    vp, vp_cat, n_reais, fn, fp, precisao, recall))

AZUL, ERRO, CINZA, TINTA = "#1c5c8a", "#f6dccf", "#eeeeee", "#1b2a3a"   # acerto, erro, nao se aplica, texto
celulas = [  # (linha, coluna, numero, explicacao, cor de fundo, cor do texto)
    (0, 0, str(vp), "%d catalog + %d new" % (vp_cat, n_reais), AZUL, "white"),   # terremoto detectado
    (0, 1, str(fn), "catalog events missed", ERRO, TINTA),                          # terremoto perdido
    (1, 0, str(fp), "false alarms", ERRO, TINTA),                                   # falso alarme
    (1, 1, "—", "not counted", CINZA, "#8a8f98"),                                   # ruido -> ruido (fora)
]
fig, ax = plt.subplots(figsize=(10, 7))
for i, j, num, expl, fundo, cor in celulas:      # desenha as 4 celulas
    ax.add_patch(plt.Rectangle((j, 1 - i), 1, 1, color=fundo, ec="white", lw=5))
    ax.text(j + 0.5, 1.58 - i, num, ha="center", va="center", fontsize=44, fontweight="bold", color=cor)
    ax.text(j + 0.5, 1.25 - i, expl, ha="center", va="center", fontsize=19, color=cor)
ax.set_xlim(0, 2); ax.set_ylim(0, 2)
ax.set_xticks([0.5, 1.5]); ax.set_xticklabels(["Detected", "Not detected"])
ax.set_yticks([1.5, 0.5]); ax.set_yticklabels(["Real\nearthquake", "Not an\nearthquake"])
ax.xaxis.tick_top(); ax.xaxis.set_label_position("top")
ax.set_xlabel("E3WS (3C, threshold 0.8)", fontsize=22, labelpad=12)
ax.tick_params(length=0)
for s in ax.spines.values():                     # sem moldura
    s.set_visible(False)
ax.text(1.0, -0.12, "Precision %.0f %%  (%d of %d detections are earthquakes)" % (precisao, vp, vp + fp),
        ha="center", va="top", fontsize=20)
ax.text(1.0, -0.3, "Recall %.0f %%  (%d of %d IG-EPN events within 200 km)" % (recall, vp_cat, vp_cat + fn),
        ha="center", va="top", fontsize=20)
plt.savefig("results/fig_matriz_jul_dez_3C.png", dpi=150, bbox_inches="tight")
print("salvo results/fig_matriz_jul_dez_3C.png")
