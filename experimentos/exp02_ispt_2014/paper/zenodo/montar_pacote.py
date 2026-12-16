# Monta, no disco local, os arquivos do registro Zenodo do artigo (NAO publica nada).
# Quem envia ao Zenodo e o Henrique, depois do ok dos coautores (ver LEIAME.md desta pasta).
#
# Uso (a partir de experimentos/exp02_ispt_2014/):
#   python paper/zenodo/montar_pacote.py              -> so codigo e resultados (~30 MB)
#   python paper/zenodo/montar_pacote.py --atributos  -> tambem os atributos de ruido da ISPT (~4,3 GB descompactado)
#
# Saida: zenodo_pacote/ (ignorada pelo git, porque os zips sao grandes).

import argparse      # le as opcoes da linha de comando
import hashlib       # calcula o SHA-256 de cada arquivo gerado
import shutil        # copia o README do registro
import subprocess    # chama o git archive
import zipfile       # compacta a pasta de atributos
from pathlib import Path  # caminhos independentes do sistema operacional

# Pasta do experimento (dois niveis acima deste script: paper/zenodo/ -> exp02_ispt_2014/)
EXP = Path(__file__).resolve().parents[2]
# Pasta de saida, fora do controle de versao
SAIDA = EXP / "zenodo_pacote"
# Atributos de ruido usados no treino do detector NZ do artigo (a versao v1, com mascara estrita, foi descartada)
ATR_RUIDO = EXP / "treino_DET" / "atr_noise" / "ISPT"


def sha256(caminho):
    # Le o arquivo em blocos de 1 MB para nao carregar arquivos de varios GB na memoria
    h = hashlib.sha256()
    with open(caminho, "rb") as f:
        for bloco in iter(lambda: f.read(1 << 20), b""):
            h.update(bloco)
    return h.hexdigest()


def zip_codigo(destino):
    # git archive pega so os arquivos versionados do commit atual: nada de arquivos locais, rascunhos ou dados grandes.
    # Ficam de fora as apresentacoes e relatorios de disciplina (.pptx, .docx), que nao sao dados do artigo.
    cmd = ["git", "-C", str(EXP), "archive", "--format=zip",
           "--prefix=E3WS_ISPT2014/", "-o", str(destino), "HEAD", "--",
           ".", ":(exclude)*.pptx", ":(exclude)*.docx"]
    subprocess.run(cmd, check=True)
    # Guarda o commit usado, para o LEIAME e para a descricao do registro
    commit = subprocess.run(["git", "-C", str(EXP), "rev-parse", "HEAD"],
                            check=True, capture_output=True, text=True).stdout.strip()
    return commit


def zip_atributos(destino):
    # Compacta os CSVs de atributos (um por dia de ruido) mantendo o nome da pasta
    arquivos = sorted(ATR_RUIDO.glob("*.csv"))
    with zipfile.ZipFile(destino, "w", compression=zipfile.ZIP_DEFLATED, allowZip64=True) as z:
        for a in arquivos:
            z.write(a, arcname=f"atr_noise_ISPT_2014/{a.name}")
    return len(arquivos)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--atributos", action="store_true", help="inclui o zip dos atributos de ruido da ISPT")
    args = p.parse_args()

    SAIDA.mkdir(exist_ok=True)
    gerados = []

    # 1) Codigo, logs, resultados intermediarios, modelos treinados e fontes do artigo
    z1 = SAIDA / "E3WS_ISPT2014_code_results.zip"
    commit = zip_codigo(z1)
    gerados.append(z1)
    print(f"codigo e resultados: {z1.name} (commit {commit})")

    # 2) Atributos de ruido (opcional, porque sao derivados das formas de onda do IG-EPN e o envio depende de ok)
    z2 = SAIDA / "E3WS_ISPT2014_noise_features.zip"
    if args.atributos:
        n = zip_atributos(z2)
        print(f"atributos de ruido: {z2.name} ({n} arquivos CSV)")
    if z2.exists():
        # Se o zip ja existia de uma rodada anterior, ele continua na lista de somas
        gerados.append(z2)

    # 3) README do registro (em ingles, porque o registro e publico)
    leia = SAIDA / "README.md"
    shutil.copy(Path(__file__).with_name("README_zenodo.md"), leia)
    gerados.append(leia)

    # 4) Somas SHA-256, para quem baixar conferir a integridade
    with open(SAIDA / "SHA256SUMS.txt", "w", encoding="utf-8") as f:
        for g in gerados:
            f.write(f"{sha256(g)}  {g.name}\n")
    with open(SAIDA / "COMMIT.txt", "w", encoding="utf-8") as f:
        f.write(commit + "\n")

    # Resumo dos tamanhos
    for g in gerados:
        print(f"  {g.name}: {g.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
