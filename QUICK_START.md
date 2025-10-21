# Quick Start Guide

Guia rápido para consolidar e analisar resultados de benchmark.

## 🚀 Uso Rápido

### Opção 1: Pipeline Completo (Recomendado)
```bash
./run_all.sh
```

### Opção 2: Passo a Passo
```bash
# 1. Consolidar dados
poetry run python consolidate_benchmarks.py

# 2. Analisar resultados
poetry run python analyze_results.py
```

## 📊 Resultado

Após a execução, você terá:
- **benchmark_results_consolidated.csv**: Arquivo pronto para importar no Looker
- Estatísticas detalhadas no terminal
- 1,628 registros consolidados
- 38 colunas de métricas

## 📚 Documentação

- **README.md**: Documentação completa do projeto
- **LOOKER_GUIDE.md**: Guia para criar visualizações no Looker
- **IMPLEMENTATION_SUMMARY.md**: Resumo da implementação

## 💡 Próximos Passos

1. ✅ Execute o pipeline
2. 📥 Importe `benchmark_results_consolidated.csv` no Looker
3. 📊 Crie dashboards conforme `LOOKER_GUIDE.md`
4. 🎯 Analise os resultados

## 🔍 Insights Rápidos

### Melhor Performance
- **QPS**: PGVector (721 qps)
- **Latência**: PGVector (10.8ms)
- **Recall**: OpenSearch (99.97%)
- **Ingestão**: MongoDB (5,843 vps)

### Mais Eficiente
- **Memória**: Qdrant (364 MB)
- **CPU**: PGVector (0.6%)

## 📞 Ajuda

Problemas? Veja a documentação completa em `README.md`

