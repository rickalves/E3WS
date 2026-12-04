# -*- coding: utf-8 -*-
"""Gera o roteiro da apresentacao (Word) para a reuniao com Quentin Bletery e Jean-Mathieu Nocquet.

Para cada slide: tempo sugerido, o que falar (em ingles, a reuniao e em ingles) e um lembrete em
portugues com os numeros. No fim: perguntas para o Quentin e para o Jean-Mathieu (ingles + traducao)
e respostas prontas para perguntas que eles podem fazer.

Uso (a partir de experimentos/exp02_ispt_2014):
  python scripts/gerar_roteiro_docx.py
Saida: ROTEIRO_apresentacao_ISPT2014.docx
"""
from docx import Document                        # cria o Word
from docx.shared import Pt, RGBColor, Cm         # tamanhos e cores
from docx.enum.text import WD_ALIGN_PARAGRAPH    # alinhamento

AZUL, CINZA = RGBColor(0x1C, 0x5C, 0x8A), RGBColor(0x5F, 0x6B, 0x7A)   # cores da apresentacao
doc = Document()                                 # documento vazio
for sec in doc.sections:                         # margens de 2 cm
    sec.left_margin = sec.right_margin = sec.top_margin = sec.bottom_margin = Cm(2)
estilo = doc.styles["Normal"]                    # texto normal em Arial 11
estilo.font.name, estilo.font.size = "Arial", Pt(11)
for nome, tam in (("Title", 22), ("Heading 1", 16), ("Heading 2", 13)):   # titulos em Arial azul
    st = doc.styles[nome]; st.font.name, st.font.size, st.font.color.rgb = "Arial", Pt(tam), AZUL


def par(texto, negrito=False, italico=False, cor=None, tam=None, estilo=None):
    """Paragrafo simples; trechos entre ** saem em negrito."""
    p = doc.add_paragraph(style=estilo)          # novo paragrafo
    for k, parte in enumerate(texto.split("**")):   # alterna normal / negrito
        if not parte:
            continue
        r = p.add_run(parte)                     # trecho de texto
        r.bold = negrito or (k % 2 == 1); r.italic = italico
        if cor: r.font.color.rgb = cor
        if tam: r.font.size = Pt(tam)
    return p


def item(texto):
    """Item de lista com marcador (estilo de lista do Word, sem o caractere digitado)."""
    return par(texto, estilo="List Bullet")


# ===================== Capa do roteiro =====================
doc.add_paragraph("Roteiro da apresentação", style="Title")
par("Reunião com Quentin Bletery e Jean-Mathieu Nocquet (Géoazur) · 4 de dezembro de 2026, 11h", cor=CINZA)
par("Henrique Raulino · PPGEEC-UFC · Orientador: Carlos Alexandre · Coorientador: Pablo Lara", cor=CINZA)
par("**Como usar:** em cada slide, a fala em inglês (em itálico) é o que dizer; o lembrete em português "
    "traz os números para não esquecer. Tempo total previsto: **cerca de 20 minutos**, deixando o resto "
    "da reunião para as perguntas.")
par("**Mensagem principal (diga no começo e no fim):** a ISPT, numa única estação em cima da zona de slow slip, "
    "já detecta terremotos que o catálogo não tem, sem falsos alarmes. O próximo passo é chegar à "
    "**microssismicidade**, e para isso precisamos de orientação no treino e de poder computacional.")

# ===================== Roteiro slide a slide =====================
doc.add_paragraph("1. Roteiro slide a slide", style="Heading 1")
SLIDES = [  # (numero, titulo, tempo, fala em ingles, lembrete em portugues)
    (1, "Cover", "0:30",
     "Good morning. I am Henrique Raulino, M.Sc. student at the Federal University of Ceará, advised by Carlos "
     "Alexandre and co-advised by Pablo Lara. Today I show the first results of applying E3WS to a single station, "
     "ISPT, on Isla de la Plata, in 2014.",
     "Apresente-se em uma frase e diga o objetivo do dia."),
    (2, "Research question", "1:00",
     "Our question is whether seismicity near La Plata changed during 2014 and whether seismic swarms follow slow "
     "slip and the GNSS moment rate. The goal of this first step is to build a single-station catalog with E3WS, "
     "replicating the SALI analysis of section 4.3 of Pablo's thesis.",
     "Ligue com o trabalho deles: seção 4.3 da tese do Pablo (Quentin e Jean-Mathieu colaboraram nessa parte)."),
    (3, "Station and data", "1:30",
     "ISPT sits on the island, right above the slow-slip zone, so it can record small local events. We have the "
     "full year 2014: 1,095 daily files, about 16 GB. The main data problem is the east channel, HHE, which was "
     "frozen from January to early July.",
     "HHE travado de 1/jan a 8/jul (dias 1–189). Isso afeta 45 das 140 features."),
    (4, "Context: IG-EPN catalog 2012–2023", "1:00",
     "In the IG-EPN catalog, 2014 is a quiet year near ISPT: 24 events within 100 km, against 156 in 2016 with the "
     "Pedernales aftershocks. The catalog copy we have only goes down to about M 3.5, so a station-based catalog "
     "can add a lot.",
     "24 eventos em 2014 a ≤ 100 km; 156 em 2016. Cópia do catálogo só com M ≥ ~3,5."),
    (5, "Requests from the co-advisor", "1:00",
     "These are the points Pablo asked me to check. All are done except a more complete catalog, which depends on "
     "the IG-EPN request form.",
     "Passe rápido: mostre que os pedidos do Pablo foram atendidos."),
    (6, "Experiments", "1:00",
     "This table lists the experiments, the amount of data and the run time. Training is fast, 11 to 23 minutes. "
     "What is slow is running full days: each day has 86,400 windows and takes about 45 minutes per process.",
     "Gancho para o pedido de supercomputador: ~45 min por dia de dado no PC."),
    (7, "Computing setup", "0:30",
     "Everything ran on one desktop PC with 16 GB of RAM. With more than six processes it runs out of memory, so "
     "the full year takes one and a half to two and a half days.",
     "Ryzen 7 5700X, 16 GB, RTX 3050. Máximo de 6 processos."),
    (8, "Method", "1:30",
     "E3WS cuts the signal into 10-second windows, computes 140 features and an XGBoost detector classifies each "
     "window as noise, P or S. I kept the official E3WS earthquake set and trained with 900,000 noise windows from "
     "ISPT itself, taken from the whole year so that the HHE spikes are learned as noise.",
     "167.525 janelas de terremoto (STEAD, Japão, Chile, Peru) + 900.000 de ruído da ISPT."),
    (9, "Reference catalog for validation", "1:00",
     "For validation I used 13 full days that were not in the training set. They contain 9 IG-EPN events within "
     "200 km. The detector without HHE found 5, including all 3 within 100 km.",
     "13 dias, 9 eventos. 3C: 2/9; N+Z: 5/9. Perdidos: todos a mais de 100 km."),
    (10, "Comparative table (article metrics)", "1:30",
     "With the same metrics as the E3WS article, the test-set scores are at the article level, but this test is "
     "optimistic because noise windows overlap. On real continuous days the picture is more modest, and the pick "
     "error after the frozen-channel fix is 0.07 seconds, close to the article.",
     "Seja honesto: o teste 90/10 é otimista (janelas de ruído sobrepostas)."),
    (11, "Confusion matrix (Jul–Dec, 3C)", "1:30",
     "For the second half of 2014, when all three channels work, the detector found 16 earthquakes: 14 catalog "
     "events and 2 real earthquakes that are not in the catalog. It missed 12 catalog events and produced no false "
     "alarm in six continuous days. So precision is 100 percent and recall against the catalog is 54 percent.",
     "16 detectados (14 + 2 novos), 12 perdidos, 0 falsos alarmes em 515 mil janelas. Precisão 100 %, recall 54 %."),
    (12, "ISPT version of thesis Fig. 4.8", "1:30",
     "This is the ISPT version of Figure 4.8 of the thesis: time, E3WS magnitude, and colour for the E3WS "
     "distance. Grey rings are catalog events; the two orange rings on 23 November are earthquakes found by E3WS "
     "that the catalog does not have. The moment-rate curve is still missing; that is where your GNSS data would go.",
     "Novos: 23/11 01:50 (S−P ≈ 12 s) e 20:17 (S−P ≈ 7 s). O detector original pega tudo, mas chama 45 % do ruído de P."),
    (13, "Waveforms as in Fig. 4.10", "1:00",
     "Here is the M 4.0 of 7 November at 24 km, in the same layout as Figure 4.10: three components, raw, 1–7 Hz "
     "and 10–45 Hz. The orange line is the E3WS P pick, the dotted line the catalog origin time.",
     "Zoom de 1 minuto. Mostra que a detecção é um terremoto real, com P e S claras."),
    (14, "Limitations", "1:30",
     "The main limitation is sensitivity: the detector responds to magnitude 3 and above, and micro-earthquakes "
     "get a P probability close to zero. No earthquake recorded at ISPT is in the training set, the catalog only "
     "goes down to M 3.5, and the computation is slow on one PC.",
     "Limitação principal = não vê microssismos. É a ponte para as perguntas."),
    (15, "Support needed and next steps", "2:00",
     "Our main goal is to improve E3WS and build a model that detects micro-seismicity at ISPT. From Quentin I would "
     "like advice on how to train the detector for small local earthquakes, and access to the supercomputer to run "
     "all years. From Jean-Mathieu, the GNSS moment-rate series and SSE timing, and advice on how to correlate them "
     "with the E3WS detections.",
     "Feche pedindo apoio por pessoa e passe para as perguntas (seção 2)."),
]
for n, titulo, tempo, fala, lembrete in SLIDES:  # um bloco por slide
    doc.add_paragraph("Slide %d · %s  (%s min)" % (n, titulo, tempo), style="Heading 2")
    par(fala, italico=True)                      # fala em ingles
    par("Lembrete: " + lembrete, cor=CINZA, tam=10)   # lembrete em portugues

# ===================== Perguntas =====================
doc.add_paragraph("2. Perguntas para a equipe", style="Heading 1")
PERGUNTAS = {  # pessoa -> lista de (pergunta em ingles, traducao / por que perguntar)
    "Quentin Bletery: treino do detector para microssismicidade": [
        ("**Main question:** What is the best method to train the E3WS detector with a focus on micro-seismicity "
         "at a single station like ISPT?",
         "Pergunta principal. Peça que ele indique o caminho: dados, rótulos e validação."),
        ("We have almost no labelled small earthquakes at ISPT. Would you label them with template matching or "
         "STA/LTA plus manual review, or use a semi-supervised approach where the current detector labels new data?",
         "Como conseguir rótulos de microssismos sem um catálogo completo."),
        ("Does data augmentation make sense here, for example adding ISPT noise to small STEAD events, or scaling "
         "down local ISPT events?",
         "Aumentar o número de exemplos pequenos com ruído real da estação."),
        ("Should we restrict the training set to small magnitudes and short distances (for example M < 2.5 and "
         "< 50 km), or keep the full set and change the class balance?",
         "Recortar o conjunto de treino ou só rebalancear as classes."),
        ("The detector features use 1–7 Hz. Micro-earthquakes have more energy at higher frequencies. Would you "
         "add 10–45 Hz features, or is there a reason to keep the original band?",
         "Microssismos têm mais energia em alta frequência; o detector olha 1–7 Hz."),
        ("Short local events can reach P = 0.99 but not trigger the rule 'mean of 3 windows ≥ 0.8'. Would you "
         "change the trigger, for example P or S, or a lower threshold for local events?",
         "Caso do M3,5 a 42 km em 23/11, que chegou a 0,99 sem disparar."),
        ("How would you validate a micro-seismicity detector when the reference catalog stops at M 3.5?",
         "Validação sem catálogo completo (como foi feito na SALI?)."),
        ("Would it be possible to have access to your computing cluster (supercomputer) to run all years of ISPT data? "
         "What would I need to prepare?",
         "Pedido do supercomputador: pergunte como funciona o acesso e o que preparar."),
    ],
    "Jean-Mathieu Nocquet: correlação GNSS/SSE com as detecções do E3WS": [
        ("**Main question:** How should we correlate the GNSS moment rate and the SSE timing with the E3WS "
         "detections, focusing on micro-earthquakes?",
         "Pergunta principal. Peça o método: série, janela de tempo e teste estatístico."),
        ("What time resolution does the moment-rate series have, daily or longer, and what is the best way to "
         "compare it with an hourly or daily seismicity rate?",
         "Casar as escalas de tempo da taxa de momento e da taxa de sismicidade."),
        ("Should we first remove aftershock sequences and teleseismically triggered swarms (declustering) before "
         "the comparison, as in Table 4.1 of the thesis?",
         "Separar enxames ligados a SSE de réplicas e de enxames disparados por telessismos."),
        ("Which statistical test would you use: lagged cross-correlation, comparison of rates inside and outside "
         "SSE windows, or random shuffling of the SSE dates to test significance?",
         "Como mostrar que a correlação não é por acaso."),
        ("What catalog completeness would we need for the correlation to be meaningful, given that SSE-related "
         "swarms are mostly small events?",
         "Qual a magnitude mínima (Mc) que o catálogo da ISPT precisa alcançar."),
        ("Could you share the moment-rate series and the SSE dates near La Plata for 2012–2023, and which GNSS "
         "stations they come from?",
         "Pedido de dados: série de taxa de momento e datas dos SSE."),
    ],
}
for pessoa, lista in PERGUNTAS.items():          # uma secao por pessoa
    doc.add_paragraph(pessoa, style="Heading 2")
    for pergunta, traducao in lista:             # pergunta (ingles) + explicacao (portugues)
        item(pergunta)
        par(traducao, cor=CINZA, tam=10).paragraph_format.left_indent = Cm(1.25)

# ===================== Perguntas que eles podem fazer =====================
doc.add_paragraph("3. Perguntas que eles podem fazer (respostas prontas)", style="Heading 1")
RESPOSTAS = [  # (pergunta provavel, resposta curta em ingles)
    ("Why does recall drop beyond 100 km?",
     "Beyond 100 km the P wave arrives weak and emergent at ISPT; within 100 km the detector found 9 of 13 events, "
     "beyond 100 km only 5 of 13."),
    ("Why did you not use the original E3WS detector?",
     "It reaches P above 0.99 on all 26 events, but on a quiet day it calls 45 percent of ISPT noise windows P, so "
     "it triggers all the time. Training with ISPT noise was necessary."),
    ("How do you know the two new events are real?",
     "I checked both on the waveforms: clear P and S on all three components, with S minus P of about 12 and 7 "
     "seconds, so roughly 100 and 55 km."),
    ("What about the catalog events you missed?",
     "Most are distant or have an emergent P. One M 4.3 on 28 December at 58 km shows no signal at ISPT at all, so "
     "its time or location in the catalog may be wrong."),
    ("Why two detectors, 3C and N+Z?",
     "Because HHE was frozen in the first half of 2014. With three channels the 3C detector is better; when HHE "
     "is frozen, the N+Z detector avoids the shortcut 'frozen channel means noise'."),
    ("Is the 99 percent test accuracy realistic?",
     "No, it is optimistic: noise windows overlap and come from the training days. The real-day numbers are the "
     "ones to trust; the next step is a test split by day."),
]
for pergunta, resposta in RESPOSTAS:             # pergunta em negrito + resposta em italico
    par("**" + pergunta + "**")
    par(resposta, italico=True)

# ===================== Fechamento =====================
doc.add_paragraph("4. Fechamento (30 s)", style="Heading 1")
par("Thank you. To summarise: ISPT already finds earthquakes that are not in the catalog, with no false alarms. "
    "To reach micro-seismicity we need a better training strategy and more computing power, and to answer the "
    "scientific question we need the GNSS moment rate and a sound method to compare it with the detections.",
    italico=True)
par("Depois da reunião: anote quem vai mandar o quê (dados do GNSS, acesso ao cluster) e o prazo.", cor=CINZA, tam=10)

doc.save("ROTEIRO_apresentacao_ISPT2014.docx")    # grava
print("salvo ROTEIRO_apresentacao_ISPT2014.docx")
