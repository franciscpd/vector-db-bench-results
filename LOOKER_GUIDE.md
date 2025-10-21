# Guia de Visualização no Looker

Este documento fornece recomendações para criar visualizações eficazes dos dados de benchmark no Looker.

## Importação dos Dados

### 1. Upload do CSV
- Arquivo: `benchmark_results_consolidated.csv`
- Tamanho: ~457 KB
- Registros: 1,628 linhas
- Colunas: 38 campos

### 2. Configuração de Tipos de Dados

Ao importar no Looker, configure os tipos:

**Dimensões (String/Category):**
- memory_tier
- engine
- timestamp
- execution_datetime

**Dimensões (Number):**
- dimension
- total_vectors
- concurrency
- k

**Métricas (Number):**
- Todas as outras colunas

## Dashboards Recomendados

### Dashboard 1: Performance Overview

**Objetivo:** Visão geral do desempenho de cada engine

**Visualizações:**

1. **QPS por Engine** (Bar Chart)
   - Dimensão: engine
   - Métrica: AVG(qps)
   - Ordenação: Descendente por QPS

2. **Latência P50 por Engine** (Bar Chart)
   - Dimensão: engine
   - Métrica: AVG(latency_p50_ms)
   - Ordenação: Ascendente por latência

3. **Recall por Engine** (Bar Chart)
   - Dimensão: engine
   - Métrica: AVG(recall)
   - Ordenação: Descendente por recall
   - Formato: Percentual (multiplique por 100)

4. **Ingest Throughput por Engine** (Bar Chart)
   - Dimensão: engine
   - Métrica: AVG(ingest_throughput_vps)
   - Ordenação: Descendente por throughput

**Filtros:**
- Memory Tier (seletor múltiplo)
- Dimension (seletor múltiplo)
- Total Vectors (seletor múltiplo)

### Dashboard 2: Latency Analysis

**Objetivo:** Análise detalhada de latências

**Visualizações:**

1. **Latency Percentiles por Engine** (Line Chart)
   - Dimensão: engine
   - Métricas (múltiplas linhas):
     - AVG(latency_p50_ms)
     - AVG(latency_p95_ms)
     - AVG(latency_p99_ms)

2. **Latency Heatmap** (Table/Heatmap)
   - Linha: engine
   - Coluna: concurrency
   - Valor: AVG(latency_p50_ms)
   - Formatação: Cor condicional (verde = rápido, vermelho = lento)

3. **Latency Distribution** (Box Plot or Violin Plot)
   - Agrupamento: engine
   - Valores: latency_p50_ms
   - Mostrar outliers

4. **Latency by Vector Count** (Line Chart)
   - Eixo X: total_vectors
   - Eixo Y: AVG(latency_p50_ms)
   - Série: engine (múltiplas linhas)

**Filtros:**
- Memory Tier
- Dimension
- Concurrency
- K (Top K)

### Dashboard 3: Scalability Analysis

**Objetivo:** Como cada engine escala com diferentes cargas

**Visualizações:**

1. **QPS vs Concurrency** (Line Chart)
   - Eixo X: concurrency
   - Eixo Y: AVG(qps)
   - Série: engine (múltiplas linhas)

2. **QPS vs Vector Count** (Line Chart)
   - Eixo X: total_vectors
   - Eixo Y: AVG(qps)
   - Série: engine (múltiplas linhas)

3. **Performance Matrix** (Table)
   - Linhas: engine, dimension
   - Colunas: 
     - AVG(qps)
     - AVG(latency_p50_ms)
     - AVG(recall)
     - AVG(ingest_throughput_vps)

4. **Memory Tier Comparison** (Grouped Bar Chart)
   - Eixo X: memory_tier
   - Eixo Y: AVG(qps)
   - Agrupamento: engine

**Filtros:**
- K (Top K)
- Dimension

### Dashboard 4: Resource Utilization

**Objetivo:** Análise de uso de recursos

**Visualizações:**

1. **Memory Usage by Engine** (Stacked Bar Chart)
   - Dimensão: engine
   - Métricas (empilhadas):
     - AVG(ingest_memory_peak_mb)
     - AVG(query_memory_peak_mb)

2. **CPU Usage During Ingest** (Bar Chart)
   - Dimensão: engine
   - Métrica: AVG(ingest_cpu_percent_avg)

3. **I/O Operations** (Grouped Bar Chart)
   - Eixo X: engine
   - Métricas (agrupadas):
     - AVG(ingest_blkio_write_delta_mb)
     - AVG(query_blkio_read_delta_mb)

4. **Network Traffic** (Stacked Area Chart)
   - Eixo X: total_vectors
   - Eixo Y (empilhado):
     - AVG(ingest_network_rx_delta_mb)
     - AVG(ingest_network_tx_delta_mb)
   - Série: engine

**Filtros:**
- Memory Tier
- Dimension

### Dashboard 5: Cost-Performance Trade-off

**Objetivo:** Comparar eficiência considerando recursos vs performance

**Visualizações:**

1. **QPS per MB of Memory** (Scatter Plot)
   - Eixo X: AVG(query_memory_peak_mb)
   - Eixo Y: AVG(qps)
   - Ponto: engine (tamanho = total_vectors)

2. **Throughput vs Memory** (Scatter Plot)
   - Eixo X: AVG(ingest_memory_peak_mb)
   - Eixo Y: AVG(ingest_throughput_vps)
   - Ponto: engine

3. **Efficiency Score** (Calculated Metric)
   - Fórmula: `(QPS * Recall) / (Memory_MB / 1000)`
   - Visualização: Bar Chart por engine

4. **Performance Summary Table**
   - Linhas: engine
   - Colunas:
     - AVG(qps)
     - AVG(latency_p50_ms)
     - AVG(recall)
     - AVG(query_memory_peak_mb)
     - Efficiency Score (calculado)

## Métricas Calculadas Recomendadas

### 1. Efficiency Score
```
(AVG(qps) * AVG(recall)) / (AVG(query_memory_peak_mb) / 1000)
```

### 2. Recall Percentage
```
AVG(recall) * 100
```

### 3. Latency Spread (P99 - P50)
```
AVG(latency_p99_ms) - AVG(latency_p50_ms)
```

### 4. Memory Efficiency (QPS per GB)
```
AVG(qps) / (AVG(query_memory_peak_mb) / 1024)
```

### 5. Total Throughput (Ingest + Query)
```
AVG(ingest_throughput_vps) + AVG(qps)
```

## Filtros Globais Recomendados

Adicione estes filtros a todos os dashboards:

1. **Memory Tier** (Multiple Select)
   - Valores: 1gb, 2gb, 3gb, 4gb, unlimited
   - Default: Todos selecionados

2. **Engine** (Multiple Select)
   - Valores: mongodb, opensearch, pgvector, qdrant
   - Default: Todos selecionados

3. **Dimension** (Multiple Select)
   - Valores: 384, 768, 1536
   - Default: Todos selecionados

4. **Total Vectors** (Range or Multiple Select)
   - Valores: 10000, 25000, 50000, 100000
   - Default: Todos selecionados

5. **Concurrency** (Multiple Select)
   - Valores: 1, 8, 32, 64
   - Default: Todos selecionados

6. **K (Top K)** (Multiple Select)
   - Valores: 10, 50
   - Default: Todos selecionados

## Alertas e Metas

Configure alertas para monitorar:

1. **Latência alta**: latency_p99_ms > 500ms
2. **Recall baixo**: recall < 0.95
3. **QPS baixo**: qps < 100
4. **Memória alta**: query_memory_peak_mb > 5000

## Insights Principais dos Dados

Com base na análise dos dados consolidados:

### Performance
- **Melhor QPS**: PGVector (721 qps médio)
- **Menor Latência**: PGVector (10.8ms P50)
- **Melhor Recall**: OpenSearch (99.97%)
- **Melhor Ingest**: MongoDB (5,843 vps)

### Escalabilidade
- QPS geralmente aumenta de concurrency 1→8
- Após concurrency 8, o ganho é marginal
- Latência aumenta proporcionalmente com concurrency

### Recursos
- MongoDB usa mais memória (~4.8GB médio)
- Qdrant é mais eficiente em memória (~364MB médio)
- MongoDB usa mais CPU durante ingest (131%)

### Recomendações
1. **Para baixa latência**: PGVector
2. **Para alto recall**: OpenSearch ou Qdrant
3. **Para ingestão rápida**: MongoDB
4. **Para eficiência de memória**: Qdrant

## Próximos Passos

1. Importar o CSV no Looker
2. Configurar os tipos de dados
3. Criar as métricas calculadas
4. Construir os dashboards
5. Configurar filtros globais
6. Compartilhar com a equipe
7. Configurar alertas conforme necessário

## Suporte

Para questões sobre os dados ou o processo de consolidação:
- Revisar: `README.md`
- Executar análise: `poetry run python analyze_results.py`
- Contato: Francisross Soares de Oliveira (franciscpd@gmail.com)

