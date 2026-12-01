# -*- coding: utf-8 -*-
"""O pick do E3WS (maximo da curva do picker) cai na chegada da onda P?

Para cada deteccao de uma pasta de validacao, compara a P do E3WS (coluna P_AI) com um pick
independente: o metodo AIC (Akaike) no componente Z filtrado 1-15 Hz, nos mesmos 8 s que o picker
analisa (os 8 s que terminam no fim da janela que disparou). O AIC marca o ponto em que o sinal
muda de "ruido" para "sinal". Tambem desenha uma figura com as duas marcas.

Uso (a partir de experimentos/exp02_ispt_2014):
  python scripts/conferir_picks.py <pasta_validacao>
Exemplo:
  python scripts/conferir_picks.py results/validacao_NZ
Saidas: <pasta>/conferir_picks.csv e <pasta>/conferir_picks.png
"""
import os                                        # caminhos
import sys                                       # argumentos
import glob                                      # listar arquivos
import numpy as np                               # contas
import pandas as pd                              # tabelas
import obspy                                     # dados sismicos
import matplotlib                                # graficos
matplotlib.use("Agg")                            # desenha sem abrir janela
import matplotlib.pyplot as plt                  # graficos
from obspy import UTCDateTime                    # datas/horas
from obspy.signal.trigger import aic_simple      # funcao AIC do obspy

B = r"D:\Downloads\ISPT_DATA_SEISMO\2014\EC\ISPT\HHZ.D\EC.ISPT..HHZ.D.2014.{d:03d}"   # vertical do dia
pasta = sys.argv[1]                              # pasta com os det_2014DDD.csv
det = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(os.path.join(pasta, "det_*.csv")))], ignore_index=True)

linhas = []                                      # resultados
fig, ax = plt.subplots(len(det), 1, figsize=(10, 1.6 * len(det)))   # um painel por deteccao
ax = np.atleast_1d(ax)                           # garante lista mesmo com 1 deteccao
for i, d in det.iterrows():                      # para cada deteccao...
    fim = UTCDateTime(d.det_fim_janela)          # ...fim da janela que disparou
    p_e3ws = UTCDateTime(d.P_AI)                 # ...P do E3WS
    tr = obspy.read(B.format(d=fim.julday), starttime=fim - 40, endtime=fim + 20)[0]   # 60 s em volta
    tr.detrend("demean"); tr.taper(0.05)         # tira a media e suaviza as bordas
    tr.filter("bandpass", freqmin=1, freqmax=15) # filtra 1-15 Hz
    w = tr.slice(fim - 8, fim)                   # os mesmos 8 s que o picker ve
    aic = aic_simple(w.data)                     # curva AIC
    k = int(np.argmin(aic[10:-10])) + 10         # minimo do AIC (ignora as pontas) = chegada da P
    p_aic = w.stats.starttime + k / w.stats.sampling_rate   # hora do pick AIC
    dif = p_e3ws - p_aic                         # diferenca em segundos (positivo = E3WS atrasado)
    linhas.append({"P_E3WS": str(p_e3ws)[:22], "P_AIC": str(p_aic)[:22], "dif_s": round(dif, 2),
                   "pick_prob_max": d.pick_prob_max, "hhe_congelado": d.hhe_congelado})
    a = ax[i]                                    # painel desta deteccao
    t = np.arange(tr.stats.npts) / tr.stats.sampling_rate - (p_aic - tr.stats.starttime)   # 0 = pick AIC
    a.plot(t, tr.data, "k", lw=0.4)              # sismograma
    a.axvline(0, color="#2a78d6", lw=1.5, label="AIC")   # pick AIC (azul)
    a.axvline(dif, color="#d03b3b", lw=1.5, ls="--", label="E3WS")   # pick E3WS (vermelho tracejado)
    a.set_xlim(-10, 15); a.set_yticks([])        # mostra 10 s antes e 15 s depois
    a.set_ylabel(str(p_e3ws)[5:19].replace("T", "\n"), fontsize=7, rotation=0, labelpad=30)
    a.text(14.8, 0, "dif %.2f s" % dif, ha="right", va="center", fontsize=8)
ax[0].legend(loc="upper left", fontsize=8)       # legenda no primeiro painel
ax[-1].set_xlabel("s (0 = pick AIC); Z filtrado 1-15 Hz")
plt.tight_layout()
plt.savefig(os.path.join(pasta, "conferir_picks.png"), dpi=110)   # salva a figura

tab = pd.DataFrame(linhas)                       # tabela
print(tab.to_string(index=False))                # mostra
print("\n|dif| mediana: %.2f s | |dif| <= 0,5 s: %d de %d" % (tab.dif_s.abs().median(), (tab.dif_s.abs() <= 0.5).sum(), len(tab)))
tab.to_csv(os.path.join(pasta, "conferir_picks.csv"), index=False)   # salva
