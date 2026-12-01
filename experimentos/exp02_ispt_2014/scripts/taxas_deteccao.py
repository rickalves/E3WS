# -*- coding: utf-8 -*-
"""Responde as perguntas do Pablo: quantos falsos positivos e com quantos % dispara quando ha terremoto.

Usa as probabilidades salvas pelo e3ws_dia.py (prob_2014DDD.csv.gz) nos 13 dias de validacao e os
9 eventos IG-EPN a < 200 km ja cruzados pelo avaliar_validacao.py
(results/avaliacao_validacao/eventos_catalogo.csv). Para cada detector (3C e NZ) calcula:

  A) POR JANELA, fora dos eventos do catalogo (cada evento ocupa da origem - 5 s ate a chegada
     estimada da S + 60 s):
     - % de janelas classificadas como ruido (classe mais provavel = ruido);
     - % e numero de janelas com prob. de P >= limiar (falso positivo por janela);
  B) POR DISPARO: numero de disparos fora do catalogo por dia;
  C) POR EVENTO: % dos eventos do catalogo em que o gatilho disparou, separado por distancia.

Uso (a partir de experimentos/exp02_ispt_2014):
  python scripts/taxas_deteccao.py <dias_validacao.csv> [limiar]
Exemplo:
  python scripts/taxas_deteccao.py results/dias_validacao.csv 0.80
"""
import os                                        # caminhos
import sys                                       # argumentos
import numpy as np                               # contas
import pandas as pd                              # tabelas
from obspy import UTCDateTime                    # datas/horas

arq_dias = sys.argv[1]                           # tabela dos dias de validacao
LIM = float(sys.argv[2]) if len(sys.argv) > 2 else 0.80   # limiar do gatilho
dias = pd.read_csv(arq_dias)                     # os 13 dias
cat = pd.read_csv("results/avaliacao_validacao/eventos_catalogo.csv")   # 9 eventos IG-EPN (< 200 km), ja com prob.
cat["t"] = [UTCDateTime(h).timestamp for h in cat.hora]   # hora de origem em segundos
cat["fim_evento"] = cat.t + cat.dist_km / 3.3 + 60   # chegada estimada da S (3,3 km/s) + 60 s de coda

linhas = []                                      # resultados por detector
for tipo in ("3C", "NZ"):                        # para cada detector...
    n_jan = n_ruido = n_p = 0                    # contadores de janelas fora de eventos
    for d in dias.dia:                           # ...para cada dia
        p = pd.read_csv(os.path.join("results/validacao_%s" % tipo, "prob_2014%03d.csv.gz" % d))   # probabilidades
        p = p.dropna(subset=["prob_p"])          # tira janelas ruins (falha de dados)
        fim = np.array([UTCDateTime(x).timestamp for x in p.fim_janela])   # fim de cada janela (s)
        dentro = np.zeros(len(p), bool)          # janela encosta em algum evento do catalogo?
        for e in cat.itertuples():               # para cada evento...
            dentro |= (fim >= e.t - 5) & (fim - 10 <= e.fim_evento)   # ...janela [fim-10, fim] cruza o evento
        fora = p[~dentro]                        # janelas sem evento do catalogo
        classe = fora[["prob_n", "prob_p", "prob_s"]].values.argmax(axis=1)   # classe mais provavel (0 = ruido)
        n_jan += len(fora)                       # total de janelas fora de eventos
        n_ruido += int((classe == 0).sum())      # quantas o detector chamou de ruido
        n_p += int((fora.prob_p >= LIM).sum())   # quantas tem P >= limiar
    det = pd.concat([pd.read_csv(os.path.join("results/validacao_%s" % tipo, "det_2014%03d.csv" % d)) for d in dias.dia])
    t_det = np.array([UTCDateTime(x).timestamp for x in det.P_AI])   # hora da P de cada disparo
    no_cat = np.array([any(e.t - 5 <= t <= e.t + e.dist_km / 5.5 + 15 for e in cat.itertuples()) for t in t_det])
    achou = cat["%s_prob" % tipo] >= LIM         # eventos do catalogo em que disparou
    perto = cat.dist_km < 100                    # eventos a menos de 100 km
    linhas.append({
        "detector": tipo,
        "janelas_fora_de_eventos": n_jan,
        "ruido_como_ruido_%": round(100 * n_ruido / n_jan, 4),
        "janelas_P>=lim": n_p,
        "falso_positivo_janela_%": round(100 * n_p / n_jan, 5),
        "disparos_fora_do_catalogo": int((~no_cat).sum()),
        "disparos_fora_por_dia": round((~no_cat).sum() / len(dias), 2),
        "eventos_achados": "%d/%d (%d%%)" % (achou.sum(), len(cat), round(100 * achou.mean())),
        "eventos_<100km": "%d/%d" % (achou[perto].sum(), perto.sum()),
        "eventos_>=100km": "%d/%d" % (achou[~perto].sum(), (~perto).sum()),
    })

tab = pd.DataFrame(linhas).set_index("detector").T   # uma coluna por detector
print("Limiar %.2f | 13 dias de validacao | %d eventos IG-EPN a < 200 km" % (LIM, len(cat)))
print(tab.to_string())                           # mostra
tab.to_csv("results/taxas_deteccao.csv")         # salva
