# -*- coding: utf-8 -*-
"""Figura 1 do artigo (ingles): o alarme falso de 13/06/2014 15:03 (glitch do HHE) x o M4,6 das 18:10.

Mesmo conteudo de scripts/plot_glitch_hhe.py, mas em ingles, em 2 colunas (glitch | terremoto) x 3 linhas
(HHE, HHN, HHZ) e em 300 dpi. HHE em contagens brutas (para ver o congelamento); N e Z filtrados 1-20 Hz.
So le 2 trechos de 120 s dos arquivos diarios (nao e processamento continuo).

Uso (a partir de experimentos/exp02_ispt_2014):
  python paper/scripts/fig_glitch_en.py
Saida: paper/figures/fig_glitch.png
"""
import numpy as np                               # contas
import obspy                                     # dados sismicos
import matplotlib                                # graficos
matplotlib.use("Agg")                            # desenha sem abrir janela
import matplotlib.pyplot as plt                  # graficos
from obspy import UTCDateTime                    # datas/horas

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9})   # letra legivel no tamanho final
B = r"D:\Downloads\ISPT_DATA_SEISMO\2014\EC\ISPT\{c}.D\EC.ISPT..{c}.D.2014.164"   # arquivos do dia 164
TRECHOS = [(UTCDateTime("2014-06-13T15:02:50"), "(a) 15:03 UTC, false trigger (HHE glitch)"),   # (inicio, titulo)
           (UTCDateTime("2014-06-13T18:10:20"), "(b) 18:10 UTC, M4.6 at 14 km (IG-EPN)")]

fig, ax = plt.subplots(3, 2, figsize=(7.2, 4.6), sharex=True)   # 3 componentes x 2 trechos
for j, (t0, titulo) in enumerate(TRECHOS):       # para cada trecho (coluna)...
    for i, c in enumerate(["HHE", "HHN", "HHZ"]):   # ...e cada componente (linha)
        tr = obspy.read(B.format(c=c), starttime=t0, endtime=t0 + 120)[0]   # le 120 s
        d = tr.data.astype(float)                # HHE: contagens brutas
        if c != "HHE":                           # N e Z: tira a media, suaviza as bordas e filtra
            tr2 = tr.copy(); tr2.detrend("demean"); tr2.taper(0.05)
            tr2.filter("bandpass", freqmin=1, freqmax=20); d = tr2.data
        a = ax[i, j]                             # painel
        a.plot(np.arange(len(d)) / tr.stats.sampling_rate, d, lw=0.5, color="#1f4e79")   # tempo em segundos
        a.ticklabel_format(axis="y", style="sci", scilimits=(-3, 3))   # numeros grandes em notacao cientifica
        a.spines[["top", "right"]].set_visible(False)   # sem moldura de cima e da direita
        if j == 0:                               # rotulo do eixo y so na primeira coluna
            a.set_ylabel(c + (" (raw)" if c == "HHE" else " (1-20 Hz)"))
    ax[0, j].set_title(titulo, fontsize=9, loc="left", pad=14)   # titulo da coluna (pad: nao bate no "1e6" do eixo)
    ax[2, j].set_xlabel("Time since window start (s)")   # eixo x so embaixo
plt.tight_layout()
plt.savefig("paper/figures/fig_glitch.png", dpi=300)   # salva em 300 dpi
print("salvo paper/figures/fig_glitch.png")
