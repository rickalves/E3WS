# -*- coding: utf-8 -*-
"""Grafico unico no modelo da Figura 4.8 da tese para a ISPT, 9 jul - 31 dez 2014 (3 canais bons), detector 3C.

Junta duas fontes de deteccoes do E3WS (detector 3C, limiar 0,8, mesma regra do gatilho):
  - teste em volta dos 26 eventos do catalogo IG-EPN (< 200 km) -> scripts/fonte_eventos_catalogo.py;
  - rodada continua em 6 dias -> scripts/e3ws_dia.py (results/jul_dez_3C), que tambem acha eventos
    fora do catalogo.
Deteccoes a menos de 2 min uma da outra contam uma vez so (fica a da rodada continua).
Eixos como na tese: tempo x magnitude do E3WS (46 s de onda P), cor = distancia do E3WS.
Circulos cinza: catalogo IG-EPN. Anel laranja: deteccao sem evento do catalogo. Legenda embaixo; a taxa de momento do GNSS aparece so na legenda.

Uso (a partir de experimentos/exp02_ispt_2014):
  python scripts/figura_48_jul_dez.py
Saida: results/fig48_ispt_jul_dez_3C.png
"""
import glob                                      # lista arquivos
import pandas as pd                              # tabelas
import matplotlib                                # graficos
matplotlib.use("Agg")                            # desenha sem abrir janela
import matplotlib.pyplot as plt                  # graficos
import matplotlib.dates as mdates                # eixo de datas
from matplotlib.lines import Line2D              # linha na legenda (taxa de momento pendente)

R = 200                                          # raio (km)
plt.rcParams.update({"font.family": "Arial", "font.size": 18})   # letras grandes (a figura encolhe no slide)

ev = pd.read_csv("results/fonte_eventos_jul_dez_3C.csv")   # 26 eventos do catalogo e o que o E3WS achou
ev["t"] = pd.to_datetime(ev.hora)                # hora de origem
arqs = glob.glob("results/jul_dez_3C/det_*.csv")  # rodada continua
cont = pd.concat([pd.read_csv(a) for a in arqs]) if arqs else pd.DataFrame(columns=["P_AI", "mag_46s", "dis_46s"])
cont["t"] = pd.to_datetime(cont.P_AI).dt.tz_localize(None)   # hora da P
alvo = ev[ev.detectado].copy()                   # deteccoes do teste em volta dos eventos
alvo["t"] = pd.to_datetime(alvo.P_AI).dt.tz_localize(None)
repetida = [any(abs((t - cont.t).dt.total_seconds()) < 120) for t in alvo.t]   # ja esta na rodada continua?
det = pd.concat([cont[["t", "mag_46s", "dis_46s"]], alvo[~pd.Series(repetida, index=alvo.index)][["t", "mag_46s", "dis_46s"]]])
n_det, n_cat = int(ev.detectado.sum()), len(ev)  # eventos do catalogo detectados / total
print("%d deteccoes no grafico (%d da rodada continua em %d dias); catalogo: %d de %d" % (
    len(det), len(cont), len(arqs), n_det, n_cat))

fig, ax = plt.subplots(figsize=(13, 6.3))        # um painel
ax.scatter(ev.t, ev.mag, s=130, facecolor="none", edgecolor="#8a8f98", lw=1.4,
           label="IG-EPN catalog (≤ %d km)" % R, zorder=2)   # catalogo
sc = ax.scatter(det.t, det.mag_46s, c=det.dis_46s.clip(0, R), cmap="viridis", vmin=0, vmax=R, s=150,
                edgecolor="black", lw=0.6, label="E3WS detection (3C)", zorder=3)   # deteccoes
novos = det[[not any(abs((t - ev.t).dt.total_seconds()) < 180) for t in det.t]]   # deteccoes sem evento do catalogo (+-3 min)
ax.scatter(novos.t, novos.mag_46s, s=520, marker="o", facecolor="none", edgecolor="#e4572e", lw=3,
           label="Not in catalog (checked on waveform)", zorder=4)   # anel laranja em volta
for _, e in novos.iterrows():                    # rotulo com a data e a hora
    ax.annotate(e.t.strftime("%d %b %H:%M"), (e.t, e.mag_46s), xytext=(-150, -45), textcoords="offset points",
                fontsize=15, color="#e4572e", arrowprops=dict(arrowstyle="-", color="#e4572e"))
print("%d deteccoes fora do catalogo:" % len(novos), novos.t.dt.strftime("%Y-%m-%d %H:%M").tolist())
cb = fig.colorbar(sc, ax=ax, pad=0.01, fraction=0.03)   # barra de cor
cb.set_label("E3WS distance (km)")
ax.set_ylabel("Magnitude")
ax.set_ylim(2.5, 5.3)
ax.set_xlim(pd.Timestamp("2014-07-09"), pd.Timestamp("2015-01-01"))
ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
ax.set_xlabel("2014 (9 Jul – 31 Dec, all 3 channels OK)")
ax.set_title("ISPT: %d of %d catalog events detected by E3WS (3C)" % (n_det, n_cat), loc="left", fontsize=19)
ax.spines[["top", "right"]].set_visible(False)
h, l = ax.get_legend_handles_labels()            # legenda + a taxa de momento pendente
h.append(Line2D([], [], color="#c0392b", lw=2.5, ls="--")); l.append("GNSS moment rate: pending")
ax.legend(h, l, loc="upper center", bbox_to_anchor=(0.5, -0.17), ncol=2, fontsize=16, frameon=False)
plt.savefig("results/fig48_ispt_jul_dez_3C.png", dpi=150, bbox_inches="tight")
print("salvo results/fig48_ispt_jul_dez_3C.png")
