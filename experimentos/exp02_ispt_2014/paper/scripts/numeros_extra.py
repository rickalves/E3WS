# -*- coding: utf-8 -*-
"""Confere numeros do artigo que nao estavam escritos em nenhum arquivo de results/.

So le arquivos ja calculados (nao roda detector nenhum):
  1. dia 13/06/2014: prob. maxima de P do 3C e do NZ em volta do M4,6, do M3,8 e do glitch
     (results/validacao_{3C,NZ}/prob_2014164.csv.gz);
  2. validacao: quantos eventos com HHE congelado cada detector achou (results/avaliacao_validacao/eventos_catalogo.csv);
  3. jul-dez: eventos achados pela regra do gatilho e pelo pico de P >= 0,8 (results/fonte_eventos_jul_dez_3C.csv);
  4. rodada continua jul-dez: soma das janelas boas e das deteccoes (results/jul_dez_3C_log.txt).

Uso (a partir de experimentos/exp02_ispt_2014):
  python paper/scripts/numeros_extra.py
Saida: paper/fontes/numeros_extra.txt (e na tela)
"""
import re                                        # ler numeros do log
import numpy as np                               # contas
import pandas as pd                              # tabelas

linhas = []                                      # o que vai para o arquivo


def mostra(s):
    """Imprime e guarda uma linha."""
    print(s); linhas.append(s)


mostra("=== 1. Dia 164 (13/06/2014, HHE congelado): prob. de P de -5 s a +40 s de cada instante ===")
for tipo in ["3C", "NZ"]:                        # para cada detector...
    p = pd.read_csv("results/validacao_%s/prob_2014164.csv.gz" % tipo)   # prob. de cada janela
    p["t"] = pd.to_datetime(p.fim_janela).dt.tz_localize(None)   # hora do fim da janela
    p["m3"] = np.convolve(p.prob_p.fillna(0), np.ones(3) / 3, "full")[:len(p)]   # media das 3 ultimas (regra do gatilho)
    for t, nome in [("2014-06-13 18:10:42", "M4.6 14 km"), ("2014-06-13 19:16:15", "M3.8 11 km"),
                    ("2014-06-13 15:03:26", "glitch HHE")]:
        t = pd.Timestamp(t)                      # instante de referencia
        w = p[(p.t >= t - pd.Timedelta(seconds=5)) & (p.t <= t + pd.Timedelta(seconds=40))]   # janelas em volta
        mostra("%s %-11s max P %.3f | max media de 3 %.3f" % (tipo, nome, w.prob_p.max(), w.m3.max()))

mostra("\n=== 2. Validacao (13 dias, limiar 0,80): eventos achados por estado do HHE ===")
cat = pd.read_csv("results/avaliacao_validacao/eventos_catalogo.csv")   # 9 eventos IG-EPN
for tipo in ["3C", "NZ"]:
    acha = cat["%s_prob" % tipo] >= 0.80         # achado?
    cong = cat.hhe_congelado.astype(bool)        # HHE congelado?
    mostra("%s: HHE congelado %d/%d | HHE normal %d/%d | prob. maxima nos congelados %.3f" % (
        tipo, acha[cong].sum(), cong.sum(), acha[~cong].sum(), (~cong).sum(), cat["%s_prob" % tipo][cong].max()))

mostra("\n=== 3. Jul-dez 2014, 3C, em volta dos eventos IG-EPN < 200 km ===")
ev = pd.read_csv("results/fonte_eventos_jul_dez_3C.csv")   # 26 eventos
mostra("eventos %d | regra do gatilho %d | pico de P >= 0,8 %d" % (len(ev), ev.detectado.sum(), (ev.max_P >= 0.8).sum()))
perto = ev.dist_km <= 100                        # eventos a ate 100 km
mostra("<= 100 km: %d eventos, gatilho %d | > 100 km: %d eventos, gatilho %d" % (
    perto.sum(), ev.detectado[perto].sum(), (~perto).sum(), ev.detectado[~perto].sum()))

mostra("\n=== 4. Rodada continua jul-dez (3C, 6 dias) ===")
log = open("results/jul_dez_3C_log.txt", encoding="utf-8", errors="ignore").read()   # log da rodada
dias = re.findall(r"dia\s+(\d+): (\d+) janelas boas, (\d+) deteccoes", log)   # (dia, janelas, deteccoes)
mostra("dias %s | janelas boas %d | deteccoes %d" % ([int(d[0]) for d in dias],
       sum(int(d[1]) for d in dias), sum(int(d[2]) for d in dias)))

open("paper/fontes/numeros_extra.txt", "w", encoding="utf-8").write("\n".join(linhas) + "\n")   # salva
