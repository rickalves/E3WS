# -*- coding: utf-8 -*-
"""Figura 3 do artigo (ingles): matrizes de confusao do teste 90/10 (janelas) e da validacao (eventos).

Mesmas contas de scripts/figuras_relatorio.py, em ingles e sem titulo geral (vai na legenda do LaTeX).
Le tudo dos arquivos de resultado:
  - results/treino_DET_log.txt e treino_DET_NZ_log.txt -> matriz 3x3 do teste 90/10
  - results/avaliacao_validacao/eventos_catalogo.csv   -> eventos IG-EPN achados (prob >= 0,80)
  - alarme falso conferido no sismograma: 1 (glitch do HHE, 13/06 15:03; relatorio secao 4.3)

Uso (a partir de experimentos/exp02_ispt_2014):
  python paper/scripts/fig_confusao_en.py
Saida: paper/figures/fig_confusion.png
"""
import re                                        # ler numeros do log
import numpy as np                               # contas
import pandas as pd                              # tabelas
import matplotlib                                # graficos
matplotlib.use("Agg")                            # desenha sem abrir janela
import matplotlib.pyplot as plt                  # graficos

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9})   # letra legivel no tamanho final
LIMIAR = 0.80                                    # limiar do gatilho
FP = 1                                           # alarmes falsos conferidos (o glitch, igual nos dois)
LOG = {"3C": "results/treino_DET_log.txt", "NZ": "results/treino_DET_NZ_log.txt"}   # logs do treino
NOME = {"3C": "3C (E, N, Z)", "NZ": "NZ (N, Z only)"}   # nomes em ingles


def matriz_do_log(arq):
    """Le a matriz 3x3 (ruido/P/S) impressa no log do treino (mesma funcao de figuras_relatorio.py)."""
    txt = open(arq, encoding="utf-8", errors="ignore").read()   # texto do log
    bloco = txt.split("Matriz de confusao")[1]   # parte depois do titulo da matriz
    nums = [int(x) for x in re.findall(r"\d+", bloco.split("precision")[0].split("\n", 1)[1])]   # 9 numeros
    return np.array(nums[:9]).reshape(3, 3)      # matriz 3x3


cat = pd.read_csv("results/avaliacao_validacao/eventos_catalogo.csv")   # 9 eventos IG-EPN < 200 km
fig, ax = plt.subplots(2, 2, figsize=(7.2, 6.0), gridspec_kw={"height_ratios": [1.3, 1]})
for j, tipo in enumerate(["3C", "NZ"]):          # uma coluna por detector
    M = matriz_do_log(LOG[tipo])                 # contagens do teste 90/10
    frac = M / M.sum(axis=1, keepdims=True)      # fracao por linha (recall de cada classe)
    a = ax[0, j]
    a.imshow(frac, cmap="Blues", vmin=0, vmax=1) # cor = fracao da linha
    for (i, k), v in np.ndenumerate(M):          # contagem e % em cada celula
        a.text(k, i, "{:,}\n{:.1f}%".format(v, 100 * frac[i, k]), ha="center", va="center",
               color="white" if frac[i, k] > 0.6 else "black", fontsize=8.5)
    a.set_xticks(range(3)); a.set_xticklabels(["Noise", "P", "S"])
    a.set_yticks(range(3)); a.set_yticklabels(["Noise", "P", "S"])
    a.set_xlabel("Predicted"); a.set_ylabel("True")
    a.set_title("(%s) %s: 90/10 window test" % ("ab"[j], NOME[tipo]), fontsize=9, loc="left")
    tp = int((cat["%s_prob" % tipo] >= LIMIAR).sum())   # eventos do catalogo detectados
    fn = len(cat) - tp                           # eventos perdidos
    a = ax[1, j]
    fr = np.array([[tp / len(cat), fn / len(cat)], [0.12, np.nan]])   # cor (TN nao se conta)
    a.imshow(np.ma.masked_invalid(fr), cmap="Blues", vmin=0, vmax=1)
    a.add_patch(plt.Rectangle((0.5, 0.5), 1, 1, color="#eeeeee"))   # celula TN em cinza
    rot = [["%d of %d" % (tp, len(cat)), "%d of %d" % (fn, len(cat))],
           ["%d (HHE glitch)" % FP, "not counted\n(~1.1 M\nwindows)"]]   # textos das celulas
    for (i, k), s in np.ndenumerate(np.array(rot)):
        a.text(k, i, s, ha="center", va="center", fontsize=8.5,
               color="white" if (i == 0 and fr[i, k] > 0.6) else "black")
    a.set_xticks(range(2)); a.set_xticklabels(["Triggered", "Missed"])
    a.set_yticks(range(2)); a.set_yticklabels(["IG-EPN\nevent", "No\nevent"])
    a.set_title("(%s) %s: 13 whole days" % ("cd"[j], NOME[tipo]), fontsize=9, loc="left")
    print(tipo, "teste:", M.tolist(), "| validacao: %d de %d" % (tp, len(cat)))
plt.tight_layout()
plt.savefig("paper/figures/fig_confusion.png", dpi=300)   # salva em 300 dpi
print("salvo paper/figures/fig_confusion.png")
