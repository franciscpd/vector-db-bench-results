# Benchmark Results Consolidation

Este projeto consolida resultados de benchmark de diferentes engines de busca vetorial (MongoDB, OpenSearch, PGVector e Qdrant) em um único arquivo CSV otimizado para visualização no Looker.

## Estrutura dos Dados

Os benchmarks estão organizados em:
- **Memory tiers**: 1gb, 2gb, 3gb, 4gb, unlimited
- **Engines**: mongodb, opensearch, pgvector, qdrant
- **Dimensões de vetores**: 384, 768, 1536
- **Múltiplas execuções** com diferentes quantidades de vetores

Cada execução contém:
- `benchmark_metadata.json`: configuração do teste
- `ingest.json`: métricas de ingestão
- `queries_c{concurrency}_k{topk}_candauto.json`: métricas de queries

## Instalação

1. Certifique-se de ter Poetry instalado
2. Instale as dependências:

```bash
poetry install
```

## Uso

Para consolidar todos os resultados de benchmark em um único CSV:

```bash
poetry run python consolidate_benchmarks.py
```

O script irá:
1. Percorrer todas as pastas de memory tier (1gb até unlimited)
2. Extrair dados de todos os arquivos JSON
3. Consolidar em uma estrutura flat (uma linha por configuração de teste)
4. Gerar o arquivo `benchmark_results_consolidated.csv`

## Estrutura do CSV de Saída

O CSV contém 38 colunas organizadas em grupos:

### Identificação
- `memory_tier`: Limite de memória (1gb, 2gb, 3gb, 4gb, unlimited)
- `engine`: Engine de busca (mongodb, opensearch, pgvector, qdrant)
- `dimension`: Dimensão dos vetores (384, 768, 1536)
- `total_vectors`: Quantidade total de vetores no teste
- `timestamp`: Timestamp da execução
- `execution_datetime`: Data/hora completa da execução
- `concurrency`: Nível de concorrência (1, 8, 32, 64)
- `k`: Número de resultados retornados (10, 50)
- `num_candidates`: Número de candidatos (quando aplicável)

### Métricas de Ingestão
**Performance:**
- `ingest_vectors`: Número de vetores ingeridos
- `ingest_elapsed_seconds`: Tempo total de ingestão
- `ingest_throughput_vps`: Throughput (vetores por segundo)

**Recursos:**
- `ingest_cpu_percent_avg`: CPU média durante ingestão
- `ingest_memory_delta_mb`: Variação de memória
- `ingest_memory_peak_mb`: Pico de memória
- `ingest_network_rx_delta_mb`: Rede recebida (MB)
- `ingest_network_tx_delta_mb`: Rede transmitida (MB)
- `ingest_blkio_read_delta_mb`: I/O leitura (MB)
- `ingest_blkio_write_delta_mb`: I/O escrita (MB)

### Métricas de Query
**Performance:**
- `queries_count`: Número de queries executadas
- `qps`: Queries por segundo
- `recall`: Taxa de recall
- `recall_std`: Desvio padrão do recall

**Latências (em ms):**
- `latency_min_ms`: Latência mínima
- `latency_p50_ms`: Percentil 50 (mediana)
- `latency_p90_ms`: Percentil 90
- `latency_p95_ms`: Percentil 95
- `latency_p99_ms`: Percentil 99
- `latency_max_ms`: Latência máxima
- `latency_mean_ms`: Latência média

**Recursos:**
- `query_cpu_percent_avg`: CPU média durante queries
- `query_memory_delta_mb`: Variação de memória
- `query_memory_peak_mb`: Pico de memória
- `query_network_rx_delta_mb`: Rede recebida (MB)
- `query_network_tx_delta_mb`: Rede transmitida (MB)
- `query_blkio_read_delta_mb`: I/O leitura (MB)
- `query_blkio_write_delta_mb`: I/O escrita (MB)

## Otimizações

O script inclui várias otimizações:
- **Tipos de dados otimizados**: Int32 para inteiros, float32 para floats, categorias para strings
- **Tratamento de erros**: Continua processando mesmo com arquivos faltantes
- **Logging detalhado**: Mostra progresso e estatísticas
- **Ordenação**: Dados ordenados por memory_tier, engine, dimension, total_vectors, etc.

## Visualização no Looker

O CSV está otimizado para Looker com:
- Estrutura flat (desnormalizada) para facilitar queries
- Todas as métricas em uma única linha
- Tipos de dados apropriados
- Nomes de colunas descritivos e consistentes

### Dimensões Sugeridas no Looker
- Memory Tier
- Engine
- Dimension
- Total Vectors
- Concurrency
- K (Top K)

### Métricas Sugeridas no Looker
- Ingest Throughput (VPS)
- Query Latency (P50, P95, P99)
- QPS (Queries per Second)
- Recall
- CPU Usage
- Memory Usage
- Network I/O
- Disk I/O

## Estatísticas de Processamento

Após a execução, o script mostra:
- Total de execuções encontradas
- Registros processados com sucesso
- Erros encontrados
- Arquivos faltantes

## Exemplo de Uso

```bash
# Instalar dependências
poetry install

# Executar consolidação
poetry run python consolidate_benchmarks.py

# Resultado: benchmark_results_consolidated.csv (457KB, 1628 registros)
```

## Estrutura do Projeto

```
results-bench/
├── 1gb/                    # Benchmarks com limite de 1GB
├── 2gb/                    # Benchmarks com limite de 2GB
├── 3gb/                    # Benchmarks com limite de 3GB
├── 4gb/                    # Benchmarks com limite de 4GB
├── unlimited/              # Benchmarks sem limite de memória
├── consolidate_benchmarks.py  # Script principal
├── pyproject.toml          # Configuração Poetry
├── README.md               # Este arquivo
└── benchmark_results_consolidated.csv  # Saída gerada
```

## Contribuindo

Para adicionar novos tipos de métricas ou engines:
1. Adicione a extração no método apropriado da classe `BenchmarkConsolidator`
2. Adicione as colunas na lista de ordenação em `create_dataframe()`
3. Atualize a otimização de tipos de dados em `optimize_dtypes()`

## Autor

Francisross Soares de Oliveira (franciscpd@gmail.com)

