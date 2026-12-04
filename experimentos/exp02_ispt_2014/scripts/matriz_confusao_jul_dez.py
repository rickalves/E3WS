# -*- coding: utf-8 -*-
"""Uma matriz de confusao (imagem) das deteccoes do E3WS 3C em 9 jul - 31 dez 2014 (3 canais bons).

Formato padrao: linhas = classe verdadeira, colunas = o que o E3WS previu; cor = % da linha:
  - Terremoto verdadeiro = os 26 eventos do IG-EPN a < 200 km (scripts/fonte_eventos_catalogo.py):
      detectado -> acerto; nao detectado -> perdido.
  - Ruido verdadeiro = as janelas de 10 s dos 6 dias da rodada continua (results/jul_dez_3C):
      deteccoes que nao sao terremoto -> falso alarme; o resto das janelas -> ruido certo.
Deteccoes da rodada continua que sao terremotos reais fora do catalogo (conferidas no sismograma)
nao contam como falso alarme; aparecem numa nota embaixo da matriz.

Uso (a partir de experimentos/exp02_ispt_2014):
  python scripts/matriz_confusao_jul_dez.py <n_reais_fora_do_catalogo> [hora_falso1 hora_falso2 ...]
  (horas dos falsos alarmes no formato do P_AI, ex. 2014-10-13T05:12; sem elas = 0 falsos alarmes)
Saida: results/fig_matriz_jul_dez_3C.png
"""
import sys, glob                                 # argumentos, arquivos
import numpy as np                               # contas
import pandas as pd                              # tabelas
import matplotlib                                # graficos
matplotlib.use("Agg")                            # desenha sem abrir janela
import matplotlib.pyplot as plt                  # graficos

plt.rcParams.update({"font.family": "Arial", "font.size": 20})   # letras grandes (vai num slide)
n_reais = int(sys.argv[1])                       # deteccoes reais que o catalogo nao tem
falsos = sys.argv[2:]                            # horas dos falsos alarmes

ev = pd.read_csv("results/fonte_eventos_jul_dez_3C.csv")   # 26 eventos do catalogo
vp, fn = int(ev.detectado.sum()), int((~ev.detectado).sum())   # acertos e perdidos
probs = glob.glob("results/jul_dez_3C/prob_*.csv.gz")       # probabilidades de todas as janelas
n_jan = sum(int(pd.read_csv(f).prob_p.notna().sum()) for f in probs)   # janelas boas analisadas (aprox.: inclui as poucas de eventos)
fp = len(falsos)                                 # falsos alarmes
vn = n_jan - fp                                  # janelas de ruido classificadas como ruido (contagem por disparo)
print("acertos %d | perdidos %d | falsos %d | janelas %d em %d dias" % (vp, fn, fp, n_jan, len(probs)))

# formato padrao de matriz de confusao: linhas = classe verdadeira, colunas = classe prevista
M = np.array([[vp, fn], [fp, vn]])               # [[terremoto->terremoto, terremoto->ruido], [ruido->terremoto, ruido->ruido]]
P = 100 * M / M.sum(axis=1, keepdims=True)       # porcentagem de cada linha (cada classe verdadeira soma 100%)
fig, ax = plt.subplots(figsize=(10, 7.5))
im = ax.imshow(P, cmap="Blues", vmin=0, vmax=100)   # cor = porcentagem da linha (o numero grande de janelas nao domina)
for i in range(2):                               # texto de cada celula: contagem e porcentagem
    for j in range(2):
        cor = "white" if P[i, j] > 50 else "#1b2a3a"
        ax.text(j, i - 0.08, "{:,}".format(M[i, j]), ha="center", va="center", fontsize=36, fontweight="bold", color=cor)
        ax.text(j, i + 0.2, "%.1f %%" % P[i, j], ha="center", va="center", fontsize=22, color=cor)
ax.set_xticks([0, 1]); ax.set_xticklabels(["Earthquake", "Noise"])
ax.set_yticks([0, 1]); ax.set_yticklabels(["Earthquake\n(%d IG-EPN events)" % (vp + fn),   # rotulos das linhas
                                           "Noise\n(%s windows of 10 s)" % "{:,}".format(fp + vn)])
ax.set_xlabel("Predicted by E3WS (3C)", fontsize=22, labelpad=12)
ax.set_ylabel("True class", fontsize=22, labelpad=12)
ax.xaxis.set_label_position("top"); ax.xaxis.tick_top()
cb = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.03); cb.set_label("% of the true class")
ax.set_title("+ %d real earthquakes found that are not in the catalog (not counted)" % n_reais,
             y=-0.13, fontsize=18, color="#5f6b7a")
plt.savefig("results/fig_matriz_jul_dez_3C.png", dpi=150, bbox_inches="tight")
print("salvo results/fig_matriz_jul_dez_3C.png")
