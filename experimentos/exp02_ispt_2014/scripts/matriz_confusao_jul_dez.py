# -*- coding: utf-8 -*-
"""Uma matriz de confusao (imagem) das deteccoes do E3WS 3C em 9 jul - 31 dez 2014 (3 canais bons).

Colunas = verdade; linhas = o que o E3WS disse (como a Tabela 2 do artigo):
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

M = np.array([[vp, fp], [fn, vn]])               # linhas: detectou terremoto / ruido; colunas: terremoto / ruido
acc_terr = 100 * vp / (vp + fn)                  # acerto nos terremotos (recall)
acc_ruido = 100 * vn / (vn + fp)                 # acerto no ruido
cores = np.array([[1, 0], [0, 1]])               # diagonal = acerto (azul), fora = erro (laranja claro)
fig, ax = plt.subplots(figsize=(9, 6.2))
for i in range(2):                               # desenha as 4 celulas
    for j in range(2):
        ax.add_patch(plt.Rectangle((j, 1 - i), 1, 1, color="#1c5c8a" if cores[i, j] else "#f6dccf", ec="white", lw=4))
        txt = "{:,}".format(M[i, j])
        ax.text(j + 0.5, 1.5 - i, txt, ha="center", va="center", fontsize=34, fontweight="bold",
                color="white" if cores[i, j] else "#1b2a3a")
ax.set_xlim(0, 2); ax.set_ylim(0, 2)
ax.set_xticks([0.5, 1.5]); ax.set_xticklabels(["True earthquake\n(IG-EPN, %d events)" % (vp + fn), "True noise\n(10 s windows)"])
ax.set_yticks([1.5, 0.5]); ax.set_yticklabels(["Detected\nearthquake", "Detected\nnoise"])
ax.xaxis.tick_top(); ax.tick_params(length=0)
for s in ax.spines.values():
    s.set_visible(False)
ax.text(0.5, -0.12, "Accuracy %.0f %%" % acc_terr, ha="center", va="top", fontsize=22, transform=ax.transData)
ax.text(1.5, -0.12, "Accuracy %.4f %%" % acc_ruido, ha="center", va="top", fontsize=22, transform=ax.transData)
ax.text(1.0, -0.45, "+ %d real earthquakes detected that are not in the catalog" % n_reais,
        ha="center", va="top", fontsize=18, color="#5f6b7a", transform=ax.transData)
plt.savefig("results/fig_matriz_jul_dez_3C.png", dpi=150, bbox_inches="tight")
print("salvo results/fig_matriz_jul_dez_3C.png")
