# -*- coding: utf-8 -*-
"""Calcula as metricas no MESMO formato do artigo do E3WS (Lara et al., 2023, JGR Solid Earth).

  1. Deteccao (Tabela 2 do artigo): matriz de confusao ruido x terremoto (P e S juntos) do teste
     90/10, com acuracia por classe e geral. Lida dos logs do treino.
  2. Operacao continua (secao 4.4 do artigo): nos 13 dias de validacao, falsas deteccoes, eventos
     detectados, prob. media de P nas janelas de ruido e erro de magnitude (media e desvio) contra o
     catalogo IG-EPN.
  3. Pick da onda P (secao 4.1.2): erro medio, desvio (STD) e MAE em segundos, contra o pick AIC,
     antes e depois da correcao do HHE congelado.
  4. Fonte (Tabela 3): media, desvio e MAE do erro de magnitude e de distancia (46 s de P).

Uso (a partir de experimentos/exp02_ispt_2014):
  python scripts/metricas_artigo.py
Saidas: results/metricas_artigo.txt (impresso) e results/metricas_artigo.json
"""
import json                                      # salvar os numeros
import os                                        # caminhos
import re                                        # ler os logs
import numpy as np                               # contas
import pandas as pd                              # tabelas
from obspy import UTCDateTime                    # datas/horas

R = {}                                           # todos os resultados


def matriz_log(arq):
    """Le a matriz 3x3 (ruido/P/S) do log do treino e junta P e S em 'terremoto' (2x2)."""
    txt = open(arq, encoding="utf-8", errors="ignore").read()   # texto do log
    bloco = txt.split("Matriz de confusao")[1].split("precision")[0].split("\n", 1)[1]   # so a matriz
    m = np.array([int(x) for x in re.findall(r"\d+", bloco)][:9]).reshape(3, 3)   # 3x3: linhas = verdade
    m2 = np.array([[m[0, 0], m[0, 1:].sum()],    # verdade ruido: previsto ruido / previsto terremoto
                   [m[1:, 0].sum(), m[1:, 1:].sum()]])   # verdade terremoto: previsto ruido / terremoto
    return m2


print("=== 1. Deteccao, teste 90/10 (formato da Tabela 2 do artigo) ===")
for tipo, arq in (("3C", "results/treino_DET_log.txt"), ("NZ", "results/treino_DET_NZ_log.txt")):
    m = matriz_log(arq)                          # matriz 2x2 (linhas = verdade)
    acc_r = 100 * m[0, 0] / m[0].sum()           # acuracia na classe ruido
    acc_t = 100 * m[1, 1] / m[1].sum()           # acuracia na classe terremoto
    geral = 100 * np.trace(m) / m.sum()          # acuracia geral
    R["det_" + tipo] = {"matriz": m.tolist(), "acc_ruido": acc_r, "acc_terremoto": acc_t, "acc_geral": geral}
    print("%s: verdade ruido -> %d ruido / %d terremoto | verdade terremoto -> %d ruido / %d terremoto"
          % (tipo, m[0, 0], m[0, 1], m[1, 0], m[1, 1]))
    print("    acuracia ruido %.3f %% | terremoto %.3f %% | geral %.3f %%" % (acc_r, acc_t, geral))

print("\n=== 2. Operacao continua, 13 dias (formato da secao 4.4 do artigo) ===")
cat = pd.read_csv("results/avaliacao_validacao/eventos_catalogo.csv")   # 9 eventos IG-EPN < 200 km
t_ev = np.array([UTCDateTime(h).timestamp for h in cat.hora])   # hora de origem (s)
fim_ev = t_ev + cat.dist_km.values / 3.3 + 60    # chegada estimada da S + 60 s
dias = pd.read_csv("results/dias_validacao.csv").dia   # os 13 dias
for tipo in ("3C", "NZ"):
    p_ruido = []                                 # prob. de P das janelas de ruido
    for d in dias:                               # para cada dia...
        p = pd.read_csv("results/validacao_%s/prob_2014%03d.csv.gz" % (tipo, d)).dropna(subset=["prob_p"])
        fim = np.array([UTCDateTime(x).timestamp for x in p.fim_janela])   # fim de cada janela
        dentro = np.zeros(len(p), bool)          # janela cruza algum evento do catalogo?
        for a, b in zip(t_ev, fim_ev):
            dentro |= (fim >= a - 5) & (fim - 10 <= b)
        p_ruido.append(p.prob_p.values[~dentro]) # guarda so as janelas de ruido
    p_ruido = np.concatenate(p_ruido)            # todas juntas
    achou = cat["%s_prob" % tipo] >= 0.80        # eventos do catalogo detectados
    erro_m = (cat["%s_mag46" % tipo] - cat.mag)[achou]   # erro de magnitude nos detectados
    R["cont_" + tipo] = {"falsas": 1, "detectados": int(achou.sum()), "n_cat": len(cat),
                         "p_ruido_media": float(p_ruido.mean()), "p_ruido_std": float(p_ruido.std()),
                         "n_janelas_ruido": int(len(p_ruido)),
                         "mag_erro_media": float(erro_m.mean()), "mag_erro_std": float(erro_m.std(ddof=0))}
    print("%s: falsas deteccoes 1 (glitch do HHE, conferido) | eventos IG-EPN detectados %d/%d"
          % (tipo, achou.sum(), len(cat)))
    print("    prob. de P no ruido: media %.5f, STD %.4f (%d janelas)" % (p_ruido.mean(), p_ruido.std(), len(p_ruido)))
    print("    erro de magnitude (46 s) vs IG-EPN: media %+.2f, STD %.2f (n=%d)" % (erro_m.mean(), erro_m.std(ddof=0), len(erro_m)))

print("\n=== 3. Pick da onda P vs pick AIC (formato da secao 4.1.2) ===")
pk = pd.read_csv("results/validacao_NZ/testar_pick_copia_N.csv")   # diferencas E3WS - AIC
for col, nome in (("dif_original_s", "antes da correcao"), ("dif_copia_N_s", "depois da correcao")):
    e = pk[col].values                           # erros em segundos
    R["pick_" + col] = {"media": float(e.mean()), "std": float(e.std(ddof=0)), "mae": float(np.abs(e).mean()), "n": len(e)}
    print("%s: media %+.2f s, STD %.2f s, MAE %.2f s (n=%d)" % (nome, e.mean(), e.std(ddof=0), np.abs(e).mean(), len(e)))

print("\n=== 4. Fonte, 46 s de P, eventos detectados pelo NZ (formato da Tabela 3) ===")
ach = cat[cat.NZ_prob >= 0.80]                   # eventos detectados pelo NZ
for nome, est, ver in (("MAG", ach.NZ_mag46, ach.mag), ("DIS (km)", ach.NZ_dis46, ach.dist_km)):
    e = (est - ver).values                       # erro de cada evento
    R["fonte_" + nome.split()[0]] = {"media": float(e.mean()), "std": float(e.std(ddof=0)), "mae": float(np.abs(e).mean()), "n": len(e)}
    print("%-9s media %+.2f, STD %.2f, MAE %.2f (n=%d)" % (nome, e.mean(), e.std(ddof=0), np.abs(e).mean(), len(e)))

json.dump(R, open("results/metricas_artigo.json", "w"), indent=1)   # salva
