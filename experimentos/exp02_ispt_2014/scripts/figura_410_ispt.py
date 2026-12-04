# -*- coding: utf-8 -*-
"""Sismogramas de um dia inteiro da ISPT no modelo da Figura 4.10 da tese (so a ISPT; nao temos a SALN).

Grade 3 x 3: linhas = HHE, HHN, HHZ; colunas = sem filtro, filtro 1-7 Hz, filtro 10-45 Hz.
Linhas verticais: deteccoes do E3WS (se houver o det_2014DDD.csv) e eventos do catalogo IG-EPN (< 200 km).
Escala vertical: 30% do pico do painel (o maior evento sai cortado, como na tese, e os menores aparecem).
Para desenhar rapido 10,8 milhoes de amostras por canal, cada segundo vira uma barra de minimo a maximo
(a "envoltoria"), que tem a mesma aparencia do sinal completo nessa escala de 24 h.

Uso (a partir de experimentos/exp02_ispt_2014):
  python scripts/figura_410_ispt.py <dia> <cat_origen> [pasta_det] [hora_ini hora_fim]
  (hora_ini/hora_fim em horas, ex.: 13 14.5 -> zoom de 13:00 a 14:30; sem elas, o dia inteiro)
Saida: results/fig410_ispt_dia<DDD>.png (ou ..._<ini>h-<fim>h.png no zoom)
"""
import sys, os                                   # argumentos e arquivos
import numpy as np                               # contas
import pandas as pd                              # tabelas
import obspy                                     # dados sismicos
import matplotlib                                # graficos
matplotlib.use("Agg")                            # desenha sem abrir janela
import matplotlib.pyplot as plt                  # graficos
import matplotlib.dates as mdates                # eixo de horas
from obspy.geodetics import gps2dist_azimuth     # distancia

plt.rcParams.update({"font.family": "Arial", "font.size": 16})   # letras grandes (vai num slide)
B = r"D:\Downloads\ISPT_DATA_SEISMO\2014\EC\ISPT\{c}.D\EC.ISPT..{c}.D.2014.{d:03d}"   # arquivos diarios
STA_LAT, STA_LON = -1.262263, -81.0748           # posicao da ISPT
dia = int(sys.argv[1])                           # dia do ano
pasta = sys.argv[3] if len(sys.argv) > 3 else "results/jul_dez_3C"   # onde estao as deteccoes
h0, h1 = (float(sys.argv[4]), float(sys.argv[5])) if len(sys.argv) > 5 else (0, 24)   # intervalo (horas)

cat = pd.read_csv(sys.argv[2], comment="#", index_col=False, skipinitialspace=True)   # catalogo IG-EPN
cat["t"] = pd.to_datetime(cat.time_value)        # hora de origem
cat = cat[(cat.t.dt.year == 2014) & (cat.t.dt.dayofyear == dia)].copy()   # so o dia
cat["dist"] = [gps2dist_azimuth(STA_LAT, STA_LON, a, b)[0] / 1000 for a, b in zip(cat.latitude_value, cat.longitude_value)]
cat = cat[cat.dist <= 200]                       # ate 200 km
arq_det = os.path.join(pasta, "det_2014%03d.csv" % dia)   # deteccoes do E3WS no dia
det = pd.read_csv(arq_det) if os.path.exists(arq_det) else pd.DataFrame(columns=["P_AI"])
t_det = pd.to_datetime(det.P_AI).dt.tz_localize(None)   # horas das deteccoes
print("dia %d: %d eventos do catalogo, %d deteccoes do E3WS" % (dia, len(cat), len(det)))

FILTROS = [("raw, demeaned", None), ("1-7 Hz", (1, 7)), ("10-45 Hz", (10, 45))]   # colunas
fig, ax = plt.subplots(3, 3, figsize=(18, 8.2), sharex=True)   # 3 x 3 paineis
for i, ch in enumerate(["HHE", "HHN", "HHZ"]):   # linhas
    st0 = obspy.read(B.format(c=ch, d=dia)).merge(fill_value=0)   # le o dia (buracos = 0)
    ini = obspy.UTCDateTime(2014, julday=dia) + h0 * 3600   # inicio do intervalo
    st0.trim(ini - 60, ini + (h1 - h0) * 3600 + 60)   # corta (1 min a mais de cada lado para o filtro)
    for j, (nome, banda) in enumerate(FILTROS):  # colunas
        tr = st0[0].copy()                       # copia do canal
        tr.detrend("demean")                     # tira a media (o "raw" fica centrado em zero)
        if banda:                                # filtra
            tr.taper(0.001)
            tr.filter("bandpass", freqmin=banda[0], freqmax=banda[1])
        bloco = 125 if h1 - h0 >= 1 else 1       # amostras por barra: 1 s (dia/horas) ou cada amostra (zoom de minutos)
        n = tr.stats.npts // bloco * bloco       # amostras em blocos inteiros
        x = tr.data[:n].reshape(-1, bloco)       # uma linha por bloco
        t = pd.Timestamp(str(tr.stats.starttime)[:19]) + pd.to_timedelta(np.arange(len(x)) * bloco / 125, unit="s")   # hora de cada bloco
        dentro = (t >= pd.Timestamp(str(ini)[:19])) & (t < pd.Timestamp(str(ini)[:19]) + pd.Timedelta(hours=h1 - h0))
        t, x = t[dentro], x[dentro]              # tira o minuto extra das pontas
        a = ax[i, j]
        a.plot(t, x.max(axis=1), color="#1f77b4", lw=0.5)   # envoltoria: maximo de cada segundo...
        a.plot(t, x.min(axis=1), color="#1f77b4", lw=0.5)   # ...e minimo
        lim = (0.3 if h1 - h0 >= 1 else 1.05) * np.abs(x).max()   # escala: 30% do pico em horas/dia; pico inteiro no zoom
        a.set_ylim(-lim, lim)
        a.set_xlim(t[0], t[-1])                  # so o intervalo pedido
        for td in t_det:                         # deteccoes do E3WS
            a.axvline(td, color="#e4572e", lw=1, alpha=0.8)
        for tc in cat.t:                         # eventos do catalogo
            a.axvline(tc, color="black", lw=1, ls=":")
        a.set_title("EC.ISPT..%s (%s)" % (ch, nome), fontsize=15, loc="right")   # a direita (a esquerda fica o x10^n)
        a.ticklabel_format(axis="y", style="sci", scilimits=(-3, 4))
        a.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))
        if h1 - h0 >= 12:                        # dia inteiro: marca a cada 6 h
            a.xaxis.set_major_locator(mdates.HourLocator(byhour=[0, 6, 12, 18]))
        else:                                    # zoom: deixa o matplotlib escolher (minutos)
            a.xaxis.set_major_locator(mdates.SecondLocator(bysecond=[0, 20, 40]))   # marca a cada 20 s
            a.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M:%S"))
    ax[i, 0].set_ylabel("Counts")
for a in ax[2]:
    a.set_xlabel("Time (UTC), %s" % t[0].strftime("%d %b %Y"))
leg = [plt.Line2D([], [], color="#e4572e", lw=2, label="E3WS P pick (3C detection)"),
       plt.Line2D([], [], color="black", lw=1.5, ls=":", label="IG-EPN catalog (≤ 200 km)")]
fig.legend(handles=leg, loc="lower center", ncol=2, frameon=False, bbox_to_anchor=(0.5, -0.04))
plt.tight_layout()
saida = "results/fig410_ispt_dia%03d.png" % dia if (h0, h1) == (0, 24) else     "results/fig410_ispt_dia%03d_%gh-%gh.png" % (dia, h0, h1)   # nome do arquivo
plt.savefig(saida, dpi=130, bbox_inches="tight")
print("salvo", saida)
