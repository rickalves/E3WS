# Como rodar o E3WS: passo a passo

Há dois jeitos de rodar:
- **A.** o exemplo original do repositório (sismo de Lima, 2022);
- **B.** os modelos (o original do repositório ou os da ISPT) em dias inteiros da ISPT, 2014.

Todos os comandos abaixo são para o **PowerShell** do Windows.

---

## Antes de tudo (vale para A e B)

1. **Ambiente Python:** já existe um ambiente chamado `E3WS` no miniconda. Para conferir se ele funciona:
   ```powershell
   C:\Users\Rick\miniconda3\envs\E3WS\python.exe -c "import obspy, xgboost, joblib; print('ok')"
   ```
   Se aparecer `ok`, está pronto. Se preferir ativar o ambiente, rode `conda activate E3WS`; depois disso basta escrever `python` em vez do caminho completo.

2. **Dados da ISPT (só para o B):** os arquivos diários precisam estar em
   `D:\Downloads\ISPT_DATA_SEISMO\2014\EC\ISPT\HH?.D\EC.ISPT..HH?.D.2014.DDD`
   (`HH?` = HHE, HHN, HHZ; `DDD` = dia do ano com 3 dígitos). Esse caminho está escrito na variável `B` de `scripts/e3ws_dia.py`.

---

## A. Exemplo original do repositório (Lima, M5,6, 7 jan 2022)

**Passo 1. Entrar na pasta `real_time`.** É obrigatório, porque o script procura `data/`, `pz/` e `../models/` a partir dela.
```powershell
cd d:\Development\e3ws\real_time
```

**Passo 2. Rodar:**
```powershell
C:\Users\Rick\miniconda3\envs\E3WS\python.exe E3WS_rt.py
```

**Passo 3. Ver o resultado:**
- `real_time\results\SLRZ_Canta_M5.6_20220107.csv`, com a magnitude e a localização a cada atualização;
- uma janela com o gráfico da detecção, do pick e da primeira magnitude (feche-a para o script continuar).

Esse script não recebe argumentos. Para usar outra estação ou outro sismo, edite as variáveis no topo de `E3WS_rt.py`: `station`, `sta_lat`, `sta_lon`, `eq_name`, `file_E`, `file_N`, `file_Z`, `pzfile` e `thr`.

---

## B. Dias inteiros da ISPT (`scripts/e3ws_dia.py`)

O comando tem esta forma:
```
python scripts/e3ws_dia.py <tabela_de_dias.csv> <pasta_saida> [processos] [limiar] [detector]
```

| Argumento | O que é | Exemplo |
|---|---|---|
| `tabela_de_dias.csv` | CSV com uma coluna `dia` (dia do ano de 2014) | `results\meus_dias.csv` |
| `pasta_saida` | onde salvar os resultados (é criada se não existir) | `results\teste_ART` |
| `processos` | quantos dias rodam ao mesmo tempo (**no máximo 6** neste PC) | `3` |
| `limiar` | probabilidade de P para disparar | `0.80` |
| `detector` | `3C` (ISPT, 3 canais), `NZ` (ISPT, sem o HHE) ou `ART` (original do repositório) | `ART` |

**Passo 1. Entrar na pasta do experimento:**
```powershell
cd d:\Development\e3ws\experimentos\exp02_ispt_2014
```

**Passo 2. Descobrir o dia do ano das datas que você quer.** Exemplo para 7 nov 2014 → dia 311:
```powershell
C:\Users\Rick\miniconda3\envs\E3WS\python.exe -c "import pandas as pd; print(pd.Timestamp('2014-11-07').dayofyear)"
```

**Passo 3. Criar a tabela de dias.** É um arquivo de texto com a palavra `dia` na primeira linha e um dia por linha:
```powershell
"dia`n311`n327" | Out-File -Encoding ascii results\meus_dias.csv
```
Também dá para usar tabelas prontas, por exemplo `results\dias_validacao.csv` (13 dias de validação) ou `results\dias_jul_dez_3C.csv`.

**Passo 4. Rodar.** Por exemplo, o detector original do repositório (`ART`) nos dias da tabela, com 2 processos e limiar 0,8:
```powershell
C:\Users\Rick\miniconda3\envs\E3WS\python.exe scripts\e3ws_dia.py results\meus_dias.csv results\teste_ART 2 0.80 ART
```
Para trocar o detector, mude só o último argumento: `3C` (melhor de 9 jul a 31 dez) ou `NZ` (dias 1–189, quando o HHE estava travado).

*Opcional:* para rodar em prioridade baixa e não travar o PC enquanto você usa outros programas:
```powershell
cmd /c "start /belownormal /wait /b C:\Users\Rick\miniconda3\envs\E3WS\python.exe scripts\e3ws_dia.py results\meus_dias.csv results\teste_ART 2 0.80 ART"
```

**Passo 5. Esperar.** Cada dia leva cerca de **45 min**. Com 2 processos, 2 dias levam uns 45 min; 6 dias, cerca de 2 h 15 min. O script mostra no terminal quando termina cada dia.

**Passo 6. Ver os resultados** em `results\teste_ART\`. Para cada dia são gerados dois arquivos:
- `prob_2014DDD.csv.gz`: a probabilidade de ruído, P e S de **cada janela** (86.400 por dia). Com ele dá para testar outro limiar sem rodar de novo.
- `det_2014DDD.csv`: **uma linha por detecção**, com a hora da P (`P_AI`), a magnitude, a distância, a profundidade e o back-azimuth, estimados com 3 s e com 46 s de onda P (`mag_46s`, `dis_46s`, ...).

Para ver as detecções de um dia no terminal:
```powershell
C:\Users\Rick\miniconda3\envs\E3WS\python.exe -c "import pandas as pd; print(pd.read_csv(r'results\teste_ART\det_2014311.csv')[['P_AI','mag_46s','dis_46s']])"
```

**Passo 7. Se parar no meio:** é só rodar o mesmo comando de novo. Os dias que já têm resultado na pasta de saída são pulados.

---

## Observações

- O detector `ART` foi treinado com o ruído da estação SLRZ (Peru). Na ISPT ele dispara em cerca de 45 % das janelas de ruído, então vai gerar **muitas** detecções falsas. Serve só para comparação.
- Para conferir as detecções no sismograma, use `scripts/figura_410_ispt.py` (ver `GUIA.md`).
- Para comparar com o catálogo, use `scripts/catalogo_regiao.py` (ver `GUIA.md`).
