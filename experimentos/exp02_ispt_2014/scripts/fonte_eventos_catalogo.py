# -*- coding: utf-8 -*-
"""E3WS nos eventos do catalogo IG-EPN: detecta (mesma regra do gatilho) e estima magnitude e distancia.

Para cada evento do IG-EPN a < R km nos dias pedidos:
  1. calcula a prob. de P das janelas de 10 s de 60 s antes a 120 s depois da origem (passo de 1 s);
  2. aplica a regra do gatilho: media das 3 ultimas prob. de P >= limiar;
  3. se disparou, roda o picker e os modelos de fonte (3 s e 46 s de onda P), como no e3ws_dia.py.
E um teste "em volta dos eventos" (nao e a rodada continua): mede quantos eventos do catalogo o
detector pega e quao boas sao as estimativas de fonte.

Uso (a partir de experimentos/exp02_ispt_2014):
  python scripts/fonte_eventos_catalogo.py <cat_origen> <3C|NZ> <saida.csv> <dia1> [dia2 ...]
"""
import sys, __main__                              # argumentos; __main__ para abrir os modelos
import numpy as np                                # contas
import pandas as pd                               # tabelas
from obspy import UTCDateTime                     # datas/horas
from obspy.geodetics import gps2dist_azimuth      # distancia
sys.path.insert(0, "scripts")                     # para importar o e3ws_dia
import e3ws_dia as e                              # leitura, janelas, modelos e caracterizar()
__main__.pb_SAM = e.pb_SAM                        # necessario para abrir os modelos de fonte

R, LIMIAR = 200, 0.80                             # raio (km) e limiar do gatilho (como na rodada continua)
cat = pd.read_csv(sys.argv[1], comment="#", skipinitialspace=True, index_col=False)   # catalogo IG-EPN
cat["t"] = pd.to_datetime(cat["time_value"].str.strip())   # texto -> data/hora
cat = cat[cat.t.dt.year == 2014].copy()           # 2014
cat["dist_km"] = [gps2dist_azimuth(e.STA_LAT, e.STA_LON, a, b)[0] / 1000 for a, b in zip(cat.latitude_value, cat.longitude_value)]
TIPO, SAIDA = sys.argv[2].upper(), sys.argv[3]    # detector e arquivo de saida
M = e.modelos(TIPO)                               # modelos

linhas = []                                       # uma linha por evento
for dia in [int(d) for d in sys.argv[4:]]:        # para cada dia pedido...
    st = e.ler_dia(dia)                           # ...le o dia
    evs = cat[(cat.t.dt.dayofyear == dia) & (cat.dist_km < R)]   # ...eventos do dia a < R km
    for _, ev in evs.iterrows():                  # ...para cada evento
        t0 = UTCDateTime(str(ev.t))               # hora de origem
        ks, feats = [], []                        # inicio (s) e features das janelas boas
        for k in range(-60, 120):                 # de 60 s antes a 120 s depois
            w = st.slice(t0 + k, t0 + k + 10)     # janela de 10 s
            if e.janela_boa(w):                   # so janelas completas
                ks.append(k); feats.append(np.real(e.pb_utils.st_FV(w, True, pzfile=M["INV"], fmin=1.0, fmax=7.0)))
        p = M["DET"].predict_proba(np.array(feats)[:, M["COLS"]])[:, 1]   # prob. de P de cada janela
        media3 = np.convolve(p, np.ones(3) / 3, mode="full")[:len(p)]      # media das 3 ultimas (regra do gatilho)
        lin = {"hora": str(ev.t)[:19], "mag": ev.magnitude_value_M, "dist_km": round(ev.dist_km, 1),
               "prof_km": ev.depth_value, "dia": dia, "max_P": round(float(p.max()), 3), "detectado": False}
        disparo = np.where(media3 >= LIMIAR)[0]   # janelas onde o gatilho dispara
        if len(disparo):                          # disparou: picker + fonte
            fim = t0 + ks[disparo[0]] + 10        # fim da primeira janela que disparou
            lin.update(detectado=True, **e.caracterizar(st, fim, M))
        print(lin, flush=True)                    # mostra o andamento
        linhas.append(lin)
pd.DataFrame(linhas).to_csv(SAIDA, index=False)   # grava
d = pd.DataFrame(linhas)
print("[%s] detectados %d de %d" % (TIPO, d.detectado.sum(), len(d)))
