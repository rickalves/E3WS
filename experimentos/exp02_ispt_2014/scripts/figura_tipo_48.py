# -*- coding: utf-8 -*-
"""Versao da Figura 4.8 da tese do Pablo (SALI, 2013-2021) para a ISPT em 2014, sem a taxa de momento.

Na tese: cada ponto e uma deteccao do E3WS, eixo y = magnitude estimada pelo E3WS, cor = distancia
epicentral estimada pelo E3WS; a taxa de momento do GNSS fica em vermelho em cima. Aqui:
  - pontos cheios = deteccoes do E3WS (detector N+Z, modelos de fonte de 46 s, como no modo
    "nao tempo real" da tese), cor = distancia estimada;
  - circulos vazios cinza = catalogo IG-EPN (copia M >= ~3,5) a ate 200 km, para comparar;
  - 'x' = falso alarme (glitch do HHE no dia 164, DIARIO item 15);
  - faixa azul clara = dias ja processados (o resto do ano ainda nao foi rodado);
  - faixa de cima = espaco reservado para a taxa de momento do GNSS (ainda nao temos os dados).
Gera duas figuras (rotulos em ingles, vao para a apresentacao):
  results/fig48_ispt_2014.png      - o ano de 2014 inteiro
  results/fig48_ispt_junho.png     - zoom de 13/06 12h a 15/06 0h (a sequencia de 13 de junho)

Uso (a partir de experimentos/exp02_ispt_2014):
  python scripts/figura_tipo_48.py <cat_origen>
"""
import sys                                       # argumentos
import glob                                      # lista arquivos
import numpy as np                               # contas
import pandas as pd                              # tabelas
import matplotlib                                # graficos
matplotlib.use("Agg")                            # desenha sem abrir janela
import matplotlib.pyplot as plt                  # graficos
import matplotlib.dates as mdates                # eixo de datas
from matplotlib.patches import Patch             # amostra de cor na legenda
from obspy.geodetics import gps2dist_azimuth     # distancia entre dois pontos na Terra

STA_LAT, STA_LON = -1.262263, -81.0748           # posicao da ISPT
R = 200                                          # raio do catalogo (km), como a barra de cor da tese
GLITCH = "2014-06-13T15:03"                      # falso alarme conhecido (HHE re-congelando, DIARIO 15)
NOVO = "2014-06-14T04:59"                        # evento real fora do catalogo (DIARIO 16)
plt.rcParams.update({"font.family": "Arial", "font.size": 18})   # mesma fonte dos slides; grande porque a figura encolhe no slide

# ---------- deteccoes do E3WS ----------
arqs = glob.glob("results/validacao_NZ/det_*.csv") + glob.glob("results/junho2014_NZ/det_*.csv")   # todas as rodadas N+Z
det = pd.concat([pd.read_csv(a) for a in arqs])  # junta numa tabela
det["t"] = pd.to_datetime(det.P_AI).dt.tz_localize(None)   # hora da P (sem fuso, tudo UTC)
det["min"] = det.t.dt.floor("min")               # minuto da P (para tirar repetidos)
det = det.drop_duplicates("min", keep="last")    # dias rodados duas vezes: fica a rodada de junho (pick corrigido)
det["falso"] = det.P_AI.str.startswith(GLITCH)   # marca o glitch
print("%d deteccoes (%d falso alarme)" % (len(det), det.falso.sum()))

# ---------- dias processados ----------
dias = sorted({int(a[-7:-4]) for a in arqs})     # dia do ano tirado do nome det_2014DDD.csv
print("%d dias processados:" % len(dias), dias)
dia0 = pd.Timestamp("2014-01-01")                # dia 1
def faixa(ax):                                   # pinta os dias processados
    for d in dias:
        ax.axvspan(dia0 + pd.Timedelta(days=d - 1), dia0 + pd.Timedelta(days=d), color="#dbe9f6", lw=0, zorder=0)

# ---------- catalogo IG-EPN ----------
cat = pd.read_csv(sys.argv[1], comment="#", index_col=False, skipinitialspace=True)   # le o catalogo
cat["t"] = pd.to_datetime(cat.time_value)        # hora de origem
cat = cat[cat.t.dt.year == 2014].copy()          # so 2014
cat["dist"] = [gps2dist_azimuth(STA_LAT, STA_LON, la, lo)[0] / 1000   # distancia ate a ISPT (km)
               for la, lo in zip(cat.latitude_value, cat.longitude_value)]
cat = cat[cat.dist <= R]                         # so ate 200 km
print("%d eventos do IG-EPN a <= %d km em 2014" % (len(cat), R))


def figura(ini, fim, saida, titulo, formato, rotulos=False):    # desenha uma figura entre as datas ini e fim
    fig, (am, ax) = plt.subplots(2, 1, figsize=(12, 7), sharex=True,
                                 gridspec_kw={"height_ratios": [1, 4], "hspace": 0.05})
    # faixa de cima: lugar da taxa de momento (vazio por enquanto)
    am.set_facecolor("#fbf3f0")                  # fundo levemente vermelho (a curva da tese e vermelha)
    am.text(0.5, 0.5, "GNSS moment rate (Nocquet, 2023): to be added", transform=am.transAxes,
            ha="center", va="center", color="#c0392b", fontsize=17, style="italic")
    am.set_yticks([]); am.set_ylabel("Moment\nrate", color="#c0392b", fontsize=16)
    # painel principal
    faixa(ax)                                    # dias processados
    c = cat[(cat.t >= ini) & (cat.t < fim)]      # catalogo no intervalo
    ax.scatter(c.t, c.magnitude_value_M, s=130, facecolor="none", edgecolor="#8a8f98", lw=1.2,
               label="IG-EPN catalog (≤ %d km)" % R, zorder=2)
    d = det[(det.t >= ini) & (det.t < fim)]      # deteccoes no intervalo
    v, f = d[~d.falso], d[d.falso]               # verdadeiras e falso alarme
    sc = ax.scatter(v.t, v.mag_46s, c=v.dis_46s.clip(0, R), cmap="viridis", vmin=0, vmax=R, s=150,
                    edgecolor="black", lw=0.6, label="E3WS detection (N+Z)", zorder=3)
    ax.scatter(f.t, f.mag_46s, marker="x", s=150, color="#e4572e", lw=2,
               label="False alarm (HHE glitch)", zorder=3)
    cb = fig.colorbar(sc, ax=[am, ax], pad=0.01, fraction=0.03)   # barra de cor
    cb.set_label("E3WS epicentral distance (km)")
    for _, e in v.iterrows():                    # rotulos (so no zoom, onde ha espaco)
        if rotulos and e.P_AI.startswith(NOVO):  # evento que nao esta no catalogo
            ax.annotate("not in catalog\n(S-P ≈ 3 s, ~20 km)", (e.t, e.mag_46s), xytext=(20, -70),   # texto + seta
                        textcoords="offset points", fontsize=16, arrowprops=dict(arrowstyle="-", color="0.3"))
    ax.set_ylabel("Magnitude")
    ax.set_ylim(2.5, 5.5)
    ax.set_xlim(ini, fim)
    ax.xaxis.set_major_formatter(mdates.DateFormatter(formato))
    if rotulos:                                  # no zoom: uma marca a cada 6 h (a cada 4 h fica apertado)
        ax.xaxis.set_major_locator(mdates.HourLocator(byhour=[0, 6, 12, 18]))
    ax.set_xlabel("Time (UTC, 2014)")
    h, l = ax.get_legend_handles_labels()       # entradas da legenda...
    if not rotulos:                              # no zoom tudo foi processado: sem essa entrada
        h.append(Patch(color="#dbe9f6")); l.append("Days processed")   # ...mais a faixa azul
    ax.legend(h, l, loc="upper left", fontsize=15, ncol=2, frameon=False)
    am.set_title(titulo, loc="left", fontsize=18)
    for a in (am, ax):
        a.spines[["top", "right"]].set_visible(False)
    plt.savefig(saida, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("salvo", saida)


figura(pd.Timestamp("2014-01-01"), pd.Timestamp("2015-01-01"), "results/fig48_ispt_2014.png",
       "E3WS detections at ISPT, 2014 (%d of 365 days processed)" % len(dias), "%b")
figura(pd.Timestamp("2014-06-13T12:00"), pd.Timestamp("2014-06-15T00:00"), "results/fig48_ispt_junho.png",
       "Zoom: the 13-14 June 2014 sequence", "%d %b\n%H:%M", rotulos=True)
