# -*- coding: utf-8 -*-
"""Le o catalogo do IG-EPN e separa os eventos de uma regiao (raio em volta da ISPT) num periodo.

Opcionalmente compara com o catalogo internacional do ISC (baixado pela internet, servico FDSN).

O que o arquivo do IG-EPN tem (ver o cabecalho dele, linhas com '#'):
  - so sismos tectonicos com magnitude >= 3,5 no territorio continental -> NAO e o catalogo completo;
    microssismos (M < 3,5) precisam ser pedidos ao IG-EPN;
  - hora de origem em UTC (time_value); latitude/longitude/profundidade; magnitude_value_P = magnitude preferida;
  - colunas de qualidade (numero de estacoes, gap azimutal, distancia minima etc.).

Uso (a partir de experimentos/exp02_ispt_2014):
  python scripts/catalogo_regiao.py <inicio> <fim> <raio_km> [isc]
  ex.: python scripts/catalogo_regiao.py 2014-01-01 2015-01-01 200 isc
Saida: results/catalogo_igepn_<inicio>_<fim>_<raio>km.csv (e ..._isc.csv se pedir o ISC)
"""
import sys                                       # argumentos da linha de comando
import pandas as pd                              # tabelas
from obspy.geodetics import gps2dist_azimuth     # distancia entre dois pontos na Terra

ARQ = r"D:\Downloads\E3WS_Ecuador\E3WS_Ecuador\old\Catalogo\pb_csv\cat_origen_2012_sep2023.txt"   # catalogo IG-EPN
STA_LAT, STA_LON = -1.262263, -81.0748           # posicao da estacao ISPT
ini, fim = pd.Timestamp(sys.argv[1]), pd.Timestamp(sys.argv[2])   # periodo pedido
raio = float(sys.argv[3])                        # raio em km
usar_isc = len(sys.argv) > 4 and sys.argv[4] == "isc"   # comparar com o ISC?

# 1) Ler: '#' = comentario; virgula separa colunas; skipinitialspace tira os espacos depois da virgula;
#    index_col=False porque cada linha termina com uma coluna a mais ("IGEPN") que nao tem nome.
cat = pd.read_csv(ARQ, comment="#", index_col=False, skipinitialspace=True)
cat["t"] = pd.to_datetime(cat.time_value)        # texto -> data/hora (UTC)
cat = cat[(cat.t >= ini) & (cat.t < fim)].copy() # 2) so o periodo
cat["dist_km"] = [gps2dist_azimuth(STA_LAT, STA_LON, la, lo)[0] / 1000   # 3) distancia epicentral ate a ISPT
                  for la, lo in zip(cat.latitude_value, cat.longitude_value)]
cat = cat[cat.dist_km <= raio]                   # 4) so a regiao (circulo em volta da ISPT)
cols = ["event", "t", "latitude_value", "longitude_value", "depth_value", "magnitude_value_P",
        "magnitude_type_P", "dist_km", "quality_usedStationCount", "quality_azimuthalGap"]   # colunas uteis
cat = cat[cols].rename(columns={"latitude_value": "lat", "longitude_value": "lon", "depth_value": "prof_km",
                                "magnitude_value_P": "mag", "magnitude_type_P": "tipo_mag",
                                "quality_usedStationCount": "n_estacoes", "quality_azimuthalGap": "gap"})
tag = "%s_%s_%dkm" % (ini.date(), fim.date(), raio)   # pedaco do nome do arquivo
cat.to_csv("results/catalogo_igepn_%s.csv" % tag, index=False)   # salva
print("IG-EPN: %d eventos a <= %d km entre %s e %s" % (len(cat), raio, ini.date(), fim.date()))
print("  magnitude: min %.1f, mediana %.1f, max %.1f" % (cat.mag.min(), cat.mag.median(), cat.mag.max()))
print("  por faixa de distancia:", cat.groupby(pd.cut(cat.dist_km, [0, 50, 100, 150, 200, 1e4])).size().to_dict())
print("  por mes:", cat.groupby(cat.t.dt.month).size().to_dict())

if usar_isc:                                     # 5) catalogo internacional ISC (inclui origens do IG-EPN, agencia "IGQ")
    from obspy import UTCDateTime                # datas no formato do obspy
    from obspy.clients.fdsn import Client        # cliente dos servicos FDSN
    isc = Client("http://www.isc.ac.uk", timeout=180).get_events(   # pergunta ao ISC
        starttime=UTCDateTime(str(ini)), endtime=UTCDateTime(str(fim)),
        latitude=STA_LAT, longitude=STA_LON, maxradius=raio / 111.19)   # raio em graus (1 grau ~ 111 km)
    linhas = []                                  # uma linha por evento
    for e in isc:
        o, m = e.preferred_origin() or e.origins[0], e.preferred_magnitude()   # origem e magnitude preferidas
        linhas.append(dict(t=pd.Timestamp(str(o.time)[:23]), lat=o.latitude, lon=o.longitude,
                           prof_km=(o.depth or 0) / 1000, mag=m.mag if m else None,
                           agencia=o.creation_info.agency_id if o.creation_info else None))
    isc = pd.DataFrame(linhas).sort_values("t")  # tabela ordenada no tempo
    isc.to_csv("results/catalogo_isc_%s.csv" % tag, index=False)
    print("ISC: %d eventos no mesmo periodo e raio (agencias: %s)" % (len(isc), isc.agencia.value_counts().to_dict()))
