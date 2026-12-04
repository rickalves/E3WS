# -*- coding: utf-8 -*-
"""Figura em ingles para a apresentacao: pick do E3WS antes e depois da correcao, contra o pick AIC.

Quatro exemplos (2 com o HHE congelado, 2 com o HHE normal). Em cada painel: componente Z filtrado
1-15 Hz, com tres marcas:
  - pick AIC (referencia independente);
  - pick do E3WS antes da correcao (E congelado entra no picker);
  - pick do E3WS depois da correcao (E trocado por uma copia do N quando congelado).
Le os resultados de conferir_picks.py e testar_pick_copia_N.py (rode os dois antes).

Uso (a partir de experimentos/exp02_ispt_2014):
  python scripts/figura_picks_apresentacao.py
Saida: results/apresentacao_picks_en.png
"""
import numpy as np                               # contas
import pandas as pd                              # tabelas
import obspy                                     # dados sismicos
import matplotlib                                # graficos
matplotlib.use("Agg")                            # desenha sem abrir janela
import matplotlib.pyplot as plt                  # graficos
from obspy import UTCDateTime                    # datas/horas

B = r"D:\Downloads\ISPT_DATA_SEISMO\2014\EC\ISPT\HHZ.D\EC.ISPT..HHZ.D.2014.{d:03d}"   # vertical do dia
tab = pd.read_csv("results/validacao_NZ/testar_pick_copia_N.csv")   # picks AIC e diferencas
EXEMPLOS = [("2014-06-13T18:10", "M4.6, 14 km"), ("2014-06-13T19:16", "M3.8, 11 km"),   # (inicio da hora AIC, rotulo)
            ("2014-09-05T20:50", "M3.9, 64 km"), ("2014-07-14T23:46", "M~3, ~19 km")]
TINTA, CINZA, VERMELHO, VERDE = "#1b2a3a", "#8a8f98", "#e4572e", "#1c7293"   # cores da apresentacao

plt.rcParams.update({"font.size": 12})           # letras maiores (a figura vai num slide)
fig, ax = plt.subplots(2, 2, figsize=(10, 6), sharex=True)   # 2 x 2 paineis
for a, (inicio, rotulo) in zip(ax.ravel(), EXEMPLOS):   # para cada exemplo...
    lin = tab[tab.P_AIC.str.startswith(inicio)].iloc[0]   # ...linha da tabela
    t_aic = UTCDateTime(lin.P_AIC)               # ...pick AIC
    tr = obspy.read(B.format(d=t_aic.julday), starttime=t_aic - 30, endtime=t_aic + 30)[0]   # 60 s em volta
    tr.detrend("demean"); tr.taper(0.05); tr.filter("bandpass", freqmin=1, freqmax=15)   # prepara e filtra
    t = np.arange(tr.stats.npts) / tr.stats.sampling_rate - (t_aic - tr.stats.starttime)   # 0 = pick AIC
    a.plot(t, tr.data / np.abs(tr.data).max(), color=TINTA, lw=0.5)   # sismograma normalizado
    a.axvline(0, color=CINZA, lw=2, label="AIC pick (reference)")   # referencia
    a.axvline(lin.dif_original_s, color=VERMELHO, lw=1.8, ls="--", label="E3WS pick, before fix")   # antes
    a.axvline(lin.dif_copia_N_s, color=VERDE, lw=1.8, label="E3WS pick, after fix")   # depois
    estado = "HHE frozen" if lin.hhe_congelado else "HHE normal"   # titulo do painel
    titulo = "%s UTC  ·  %s  ·  %s\nbefore %+.2f s  →  after %+.2f s" % (
        inicio.replace("T", " "), rotulo, estado, lin.dif_original_s, lin.dif_copia_N_s)
    a.set_title(titulo.replace("-0.00", "0.00"), fontsize=11.5, loc="left")   # evita "-0.00"
    a.set_xlim(-3, 6); a.set_yticks([])          # 3 s antes e 6 s depois
    a.spines[["top", "right", "left"]].set_visible(False)   # moldura limpa
for a in ax[1]:
    a.set_xlabel("Time relative to AIC pick (s) · Z, 1–15 Hz")
h, l = ax[0, 0].get_legend_handles_labels()      # itens da legenda
fig.legend(h, l, loc="lower center", ncol=3, fontsize=12, frameon=False)   # uma legenda para a figura, embaixo
plt.tight_layout(rect=(0, 0.06, 1, 1))           # deixa espaco para a legenda embaixo
plt.savefig("results/apresentacao_picks_en.png", dpi=170)   # salva
print("Figura salva em results/apresentacao_picks_en.png")
