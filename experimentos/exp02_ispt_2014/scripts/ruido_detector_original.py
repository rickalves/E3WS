# -*- coding: utf-8 -*-
"""Teste rapido: o detector original do repositorio (sem treino na ISPT) dispara no ruido da ISPT?

Sorteia N janelas de 10 s num dia calmo (sem eventos do catalogo) e mostra a fracao com prob. de P
acima de 0,5 / 0,8 / 0,9, para os detectores pedidos.

Uso (a partir de experimentos/exp02_ispt_2014):
  python scripts/ruido_detector_original.py <dia> <N> <tipo1> [tipo2 ...]     (tipos: 3C, NZ, ART)
"""
import sys, __main__                              # argumentos; __main__ para abrir os modelos
import numpy as np                                # contas
import joblib                                     # carregar detectores
sys.path.insert(0, "scripts")                     # para importar o e3ws_dia
import e3ws_dia as e                              # leitura, janelas e modelos
__main__.pb_SAM = e.pb_SAM                        # necessario para abrir os modelos

dia, N = int(sys.argv[1]), int(sys.argv[2])       # dia calmo e numero de janelas
st = e.ler_dia(dia)                               # le o dia
t0 = st[0].stats.starttime                        # inicio do dia
rng = np.random.default_rng(0)                    # sorteio reprodutivel
M = e.modelos("3C")                               # carrega picker etc. (so para ter o INV)
feats = []                                        # features das janelas sorteadas
for k in rng.integers(0, 86390, N):               # N inicios aleatorios
    w = st.slice(t0 + int(k), t0 + int(k) + 10)   # janela de 10 s
    if e.janela_boa(w):                           # so janelas boas
        feats.append(np.real(e.pb_utils.st_FV(w, True, pzfile=M["INV"], fmin=1.0, fmax=7.0)))
X = np.array(feats)                               # matriz de features
for tipo in sys.argv[3:]:                         # para cada detector
    det = joblib.load(e.DETS[tipo])               # carrega
    cols = e.COLUNAS_NZ if tipo == "NZ" else list(range(140))   # features usadas
    p = det.predict_proba(X[:, cols])[:, 1]       # prob. de P
    print("[%s] dia %d, %d janelas de ruido: P>0.5 %.2f%% | P>0.8 %.2f%% | P>0.9 %.2f%% | media %.4f" % (
        tipo, dia, len(p), 100 * (p > 0.5).mean(), 100 * (p > 0.8).mean(), 100 * (p > 0.9).mean(), p.mean()))
