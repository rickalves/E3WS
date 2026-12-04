# -*- coding: utf-8 -*-
"""Com o HHE congelado, o pick do E3WS fica adiantado. Trocar o E por uma copia do N resolve?

Para cada deteccao de uma pasta de validacao, roda o picker duas vezes nos 8 s que ele analisa:
  - original: E, N, Z como estao no arquivo;
  - E = copia de N: o HHE trocado pelo HHN.
E compara cada pick com o pick AIC salvo pelo conferir_picks.py (rode ele antes).

Uso (a partir de experimentos/exp02_ispt_2014):
  python scripts/testar_pick_copia_N.py results/validacao_NZ
"""
import os                                        # caminhos
import sys                                       # argumentos e caminho de importacao
import glob                                      # listar arquivos
import warnings                                  # avisos
warnings.filterwarnings("ignore")                # esconde avisos do obspy/xgboost
EXP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # pasta do experimento
sys.path.insert(0, EXP)                          # para achar functions/
sys.path.insert(0, os.path.join(EXP, "scripts")) # para achar e3ws_dia.py
import numpy as np                               # contas
import pandas as pd                              # tabelas
import __main__                                  # modulo principal
from functions.utils import pb_SAM               # classe usada dentro dos modelos salvos
__main__.pb_SAM = pb_SAM                         # o joblib procura pb_SAM no __main__
import e3ws_dia as E                             # leitura dos dados e modelos
from obspy import UTCDateTime                    # datas/horas
import functions.pick_func_v16 as pf             # picker (PP_pick)

pasta = sys.argv[1]                              # pasta de validacao
M = E.modelos("NZ")                              # carrega o picker (igual para 3C e NZ)
aic = pd.read_csv(os.path.join(pasta, "conferir_picks.csv"))   # picks AIC (mesma ordem das deteccoes)
det = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(os.path.join(pasta, "det_*.csv")))], ignore_index=True)

dia_lido, st_dia = None, None                    # guarda o dia lido (para nao ler de novo)
linhas = []                                      # resultados (para salvar em CSV)
for i, d in det.iterrows():                      # para cada deteccao...
    fim = UTCDateTime(d.det_fim_janela)          # ...fim da janela que disparou
    if fim.julday != dia_lido:                   # ...le o dia, se ainda nao leu
        dia_lido, st_dia = fim.julday, E.ler_dia(fim.julday)
    st = st_dia.slice(fim - 8, fim).copy()       # ...os 8 s que o picker analisa
    s2 = st.copy()                               # ...versao com E = copia de N
    s2.select(channel="HHE")[0].data = st.select(channel="HHN")[0].data.copy()
    difs = []                                    # diferenca para o AIC em cada versao
    for s in (st, s2):                           # roda o picker nas duas versoes
        curva = pf.PP_pick(s, 0.1, True, M["INV"], M["PICK"], fmin=1.0, fmax=7.0)   # curva do picker
        p = s[0].stats.starttime + np.argmax(curva) * 0.1 + 4 - 0.5   # pick = maximo da curva (regra do E3WS_rt)
        difs.append(p - UTCDateTime(aic.P_AIC[i]))   # diferenca em segundos
    print("%s HHE congelado=%-5s  dif original %+.2f s | dif com E=copia de N %+.2f s"
          % (str(fim)[:19], d.hhe_congelado, difs[0], difs[1]))
    linhas.append({"P_AIC": aic.P_AIC[i], "hhe_congelado": d.hhe_congelado,   # guarda a linha
                   "dif_original_s": round(difs[0], 2), "dif_copia_N_s": round(difs[1], 2)})
pd.DataFrame(linhas).to_csv(os.path.join(pasta, "testar_pick_copia_N.csv"), index=False)   # salva a tabela
