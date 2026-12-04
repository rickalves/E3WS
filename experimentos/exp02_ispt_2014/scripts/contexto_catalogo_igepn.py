# -*- coding: utf-8 -*-
"""Contexto para a apresentacao: sismicidade do catalogo IG-EPN perto da ISPT, 2012-2023.

Seleciona os eventos do catalogo IG-EPN (copia da pasta do Pablo, so M >= ~3,5) a menos de R km da
ISPT e desenha:
  - em cima: latitude do epicentro x tempo (tamanho = magnitude), com 2014 destacado;
  - embaixo: numero de eventos por mes.
Rotulos em ingles (a figura vai para a apresentacao com os franceses).

Uso (a partir de experimentos/exp02_ispt_2014):
  python scripts/contexto_catalogo_igepn.py <cat_origen> [R_km=100]
Saida: results/contexto_igepn_2012_2023.png
"""
import sys                                       # argumentos
import numpy as np                               # contas
import pandas as pd                              # tabelas
import matplotlib                                # graficos
matplotlib.use("Agg")                            # desenha sem abrir janela
import matplotlib.pyplot as plt                  # graficos
plt.rcParams.update({"font.family": "Arial", "font.size": 17})   # letras grandes (a figura vai num slide)
from obspy.geodetics import gps2dist_azimuth     # distancia entre dois pontos na Terra

STA_LAT, STA_LON = -1.262263, -81.0748           # posicao da ISPT
arq = sys.argv[1]                                # arquivo do catalogo
R = float(sys.argv[2]) if len(sys.argv) > 2 else 100   # raio em km

cat = pd.read_csv(arq, comment="#", index_col=False, skipinitialspace=True)   # le (ha uma coluna a mais nos dados)
cat["t"] = pd.to_datetime(cat.time_value)        # hora de origem
cat["dist"] = [gps2dist_azimuth(STA_LAT, STA_LON, la, lo)[0] / 1000   # distancia ate a ISPT (km)
               for la, lo in zip(cat.latitude_value, cat.longitude_value)]
sel = cat[cat.dist <= R].sort_values("t")        # so os eventos a menos de R km
print("%d eventos a <= %.0f km da ISPT (%s a %s); M min %.1f" % (
    len(sel), R, sel.t.min().date(), sel.t.max().date(), sel.magnitude_value_M.min()))
print("por ano:", sel.t.dt.year.value_counts().sort_index().to_dict())

AZUL, TINTA2, CINZA = "#2a78d6", "#52514e", "#e8e7e2"   # cores (azul para os dados, cinza para o destaque)
fig, ax = plt.subplots(2, 1, figsize=(11, 6.2), sharex=True, gridspec_kw={"height_ratios": [2, 1]})
for a in ax:                                     # faixa cinza no ano de 2014
    a.axvspan(pd.Timestamp("2014-01-01"), pd.Timestamp("2015-01-01"), color=CINZA, zorder=0)
    a.spines[["top", "right"]].set_visible(False)   # sem bordas de cima e da direita
tam = 6 * 2.2 ** (sel.magnitude_value_M - 3.5)   # tamanho do ponto cresce com a magnitude
ax[0].scatter(sel.t, sel.latitude_value, s=tam, color=AZUL, alpha=0.6, edgecolor="white", lw=0.4)
ax[0].axhline(STA_LAT, color=TINTA2, lw=0.8, ls="--")   # latitude da ISPT
ax[0].text(sel.t.min(), STA_LAT + 0.03, "ISPT latitude", fontsize=15, color=TINTA2)
ax[0].text(pd.Timestamp("2014-07-01"), ax[0].get_ylim()[1], "2014", ha="center", va="top", fontsize=16, color=TINTA2)
ax[0].set_ylabel("Epicenter latitude (°)")
ax[0].set_title("IG-EPN catalog, events within %d km of ISPT (M ≥ 3.5 copy), %d events" % (R, len(sel)),
                fontsize=18, loc="left")
mes = sel.set_index("t").resample("MS").size()   # numero de eventos por mes
ax[1].bar(mes.index, mes.values, width=25, color=AZUL)   # barras mensais
ax[1].set_ylabel("Events / month")
plt.tight_layout()
plt.savefig("results/contexto_igepn_2012_2023.png", dpi=150)   # salva
