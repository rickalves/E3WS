# -*- coding: utf-8 -*-
"""Figura 2 do artigo (ingles): probabilidade de P ao longo de 13/06/2014 (HHE congelado a partir das 15:03), 3C x NZ.

Mostra o "atalho" do detector 3C: com o E congelado ele nunca passa do limiar nos terremotos, enquanto
o NZ dispara no M4,6 (18:10), nas replicas e no M3,8 (19:16). Os dois disparam no glitch das 15:03.
Le so os arquivos de probabilidade ja calculados (results/validacao_{3C,NZ}/prob_2014164.csv.gz).

Uso (a partir de experimentos/exp02_ispt_2014):
  python paper/scripts/fig_prob_dia164_en.py
Saida: paper/figures/fig_prob_day164.png
"""
import pandas as pd                              # tabelas
import matplotlib                                # graficos
matplotlib.use("Agg")                            # desenha sem abrir janela
import matplotlib.pyplot as plt                  # graficos
import matplotlib.dates as mdates                # eixo de horas

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8})   # letra legivel em 1 coluna
INI, FIM = pd.Timestamp("2014-06-13 14:30"), pd.Timestamp("2014-06-13 20:00")   # trecho mostrado
EVENTOS = [("2014-06-13 18:10:42", "M4.6, 14 km"), ("2014-06-13 19:16:15", "M3.8, 11 km")]   # IG-EPN (results/avaliacao_validacao/eventos_catalogo.csv)
GLITCH = "2014-06-13 15:03:26"                   # alarme falso conferido (relatorio 4.3)

fig, ax = plt.subplots(2, 1, figsize=(3.5, 3.3), sharex=True)   # um painel por detector
for a, tipo, nome in zip(ax, ["3C", "NZ"], ["3C (E, N, Z)", "NZ (N, Z only)"]):
    p = pd.read_csv("results/validacao_%s/prob_2014164.csv.gz" % tipo)   # prob. de cada janela (passo 1 s)
    p["t"] = pd.to_datetime(p.fim_janela).dt.tz_localize(None)   # hora do fim da janela
    p = p[(p.t >= INI) & (p.t <= FIM)]           # so o trecho mostrado
    a.plot(p.t, p.prob_p, lw=0.6, color="#1f4e79")   # probabilidade de P
    a.axhline(0.8, color="#c0392b", lw=0.8, ls="--")   # limiar do gatilho
    for t, rot in EVENTOS:                       # eventos do catalogo
        a.axvline(pd.Timestamp(t), color="black", lw=0.8, ls=":")
    a.axvline(pd.Timestamp(GLITCH), color="#e67e22", lw=0.8, ls="-.")   # glitch do HHE
    a.set_ylim(-0.03, 1.05); a.set_ylabel("P probability")
    a.set_title(nome, fontsize=8, loc="left")
    a.spines[["top", "right"]].set_visible(False)
for (t, rot), ha in zip(EVENTOS, ["right", "left"]):   # rotulos dos eventos, um de cada lado da linha (nao se cruzam)
    ax[0].text(pd.Timestamp(t) + pd.Timedelta(minutes=-3 if ha == "right" else 3), 0.55, rot, fontsize=6.5, ha=ha)
ax[0].text(pd.Timestamp(GLITCH) + pd.Timedelta(minutes=4), 0.55, "HHE glitch", fontsize=6.5, ha="left", color="#e67e22")
ax[1].xaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))
ax[1].set_xlabel("13 June 2014 (UTC); HHE frozen after 15:03")
plt.tight_layout()
plt.savefig("paper/figures/fig_prob_day164.png", dpi=300)   # salva em 300 dpi
print("salvo paper/figures/fig_prob_day164.png")
