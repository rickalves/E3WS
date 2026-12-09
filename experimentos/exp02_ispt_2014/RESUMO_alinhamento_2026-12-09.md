# Resumo do andamento — E3WS na estação ISPT (Equador, 2014)

**Reunião de alinhamento com o orientador, Prof. Carlos Alexandre — 9 de dezembro de 2026**
Henrique Raulino · PPGEEC / UFC

## Objetivo
Aplicar o E3WS, sistema de detecção e caracterização de sismos com machine learning, aos dados de 2014 da estação ISPT, na costa do Equador. Ao mesmo tempo, reproduzir a análise da seção 4.3 da tese do Pablo Lara. O objetivo final é correlacionar os enxames de microssismos com os eventos de deslizamento lento (SSE) medidos por GNSS. Esta parte é em colaboração com Quentin Bletery e Jean-Mathieu Nocquet (Géoazur, França).

## O que foi feito
1. **Fluxo de processamento diário:** o E3WS analisa o sinal contínuo em janelas de 10 s, andando de 1 s em 1 s. Ele detecta a onda P e estima a magnitude e a distância de cada evento.
2. **Problema nos dados:** o canal leste (HHE) ficou travado do dia 1 ao 189 de 2014. Só de 9 de julho a 31 de dezembro os três canais estão bons.
3. **Detector original do artigo:** não serve para a ISPT. Ele dispara em cerca de 45 % das janelas de puro ruído. Com isso ele "pega" todos os eventos, mas só porque dispara o tempo todo.
4. **Detectores próprios para a ISPT:** treinei dois, um com 3 canais (3C) e outro sem o HHE (N+Z), usando ruído da própria estação.
5. **Validação com o catálogo do IG-EPN e rodada contínua** no período com os 3 canais bons.
6. **Reunião com a equipe francesa em 4 de dezembro:** apresentei os resultados. Ficou decidido que **a prioridade é ajustar e treinar o algoritmo direito até ele detectar todos os eventos do catálogo**. A correlação com GNSS/SSE vem depois.

## Resultados (detector 3C, jul–dez 2014)

| Indicador | Resultado |
|---|---|
| Eventos do catálogo detectados (≤ 200 km) | 14 de 26 (**recall de 54 %**) |
| Eventos do catálogo detectados (≤ 100 km) | 9 de 13 (69 %) |
| Falsos alarmes (6 dias contínuos, cerca de 515 mil janelas) | **0** |
| Precisão | **100 %** (16 de 16 detecções são sismos reais) |
| Sismos reais fora do catálogo | 2, conferidos no sismograma |

- **Leitura geral:** o detector é confiável (não inventa eventos), mas ainda **perde quase metade** dos eventos do catálogo.
- **Por que perde:**
  - eventos distantes, com onda P emergente (por exemplo, M4,9 a 124 km);
  - casos em que a probabilidade da P passa de 0,8, mas a regra de disparo não dispara (por exemplo, M3,5 a 42 km);
  - um evento (M4,3 em 28 de dezembro) sem nenhum sinal na ISPT, provavelmente erro do catálogo.
- **Erros de magnitude e distância:** são pequenos, mas calculados com poucos eventos (n = 2 a 5), então servem só como indicação.

## Limitações identificadas
- **Catálogo incompleto:** o arquivo do IG-EPN que temos só traz sismos de **M ≥ 3,5**. São 53 eventos a ≤ 200 km em 2014. Os catálogos internacionais são piores (ISC: 13; USGS: 2). Os microssismos, que são o foco do trabalho, não estão em nenhum catálogo público (`scripts/catalogo_regiao.py`).
- **Poucos sismos da ISPT no treino:** o detector ainda é treinado majoritariamente com eventos de outras regiões.
- **Validação otimista no ruído:** as janelas se sobrepõem 9 s, e o sorteio 80/20 janela a janela coloca janelas quase idênticas no treino e no teste.
- **Custo computacional:** cerca de 45 min por dia de dado no PC. Rodar o ano inteiro, ou vários anos, exige um cluster.

## Próximos passos
1. **Tabela evento a evento** com os 53 eventos de 2014: detectado ou não, motivo da perda, distância e magnitude. É a base para o ajuste.
2. **Retreinar o detector com sismos da própria ISPT**, rotulados com o catálogo e picks conferidos manualmente.
3. **Corrigir a validação:** separar treino e teste **por dia**, e não por janela.
4. **Revisar a regra de disparo**, que hoje é a média das 3 últimas probabilidades ≥ 0,8, para não perder eventos claros.
5. **Pedir ao IG-EPN o catálogo completo** (sem corte de magnitude) e os picks da ISPT, via Pablo ou Jean-Mathieu.
6. **Meta de curto prazo:** detectar todos os eventos do catálogo de 2014. Depois, rodar todos os anos no cluster do Quentin e partir para a correlação com GNSS/SSE.

## Pontos para decidir com o orientador
- Começo a meta por **todos os 53 eventos (≤ 200 km)** ou só pelos 24 a ≤ 100 km?
- Vale insistir no detector N+Z para o primeiro semestre, quando o HHE estava travado, ou focar só no segundo semestre?
- Como formalizar o pedido de dados ao IG-EPN?
