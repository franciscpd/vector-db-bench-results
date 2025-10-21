#!/usr/bin/env python3
"""
Quick analysis script for consolidated benchmark results.

This script provides summary statistics and insights from the consolidated
benchmark data to help validate the data before importing to Looker.
"""

import pandas as pd
from pathlib import Path


def load_data(csv_path: Path) -> pd.DataFrame:
    """Load the consolidated CSV data."""
    return pd.read_csv(csv_path)


def print_section(title: str):
    """Print a formatted section header."""
    print("\n" + "=" * 80)
    print(f"  {title}")
    print("=" * 80)


def analyze_coverage(df: pd.DataFrame):
    """Analyze data coverage across dimensions."""
    print_section("DATA COVERAGE")
    
    print("\n1. Executions by Memory Tier:")
    memory_counts = df.groupby('memory_tier').size()
    print(memory_counts.to_string())
    
    print("\n2. Executions by Engine:")
    engine_counts = df.groupby('engine').size()
    print(engine_counts.to_string())
    
    print("\n3. Executions by Dimension:")
    dim_counts = df.groupby('dimension').size()
    print(dim_counts.to_string())
    
    print("\n4. Coverage Matrix (Memory Tier x Engine):")
    coverage = pd.crosstab(df['memory_tier'], df['engine'])
    print(coverage.to_string())
    
    print("\n5. Vector Counts Distribution:")
    vector_counts = df['total_vectors'].value_counts().sort_index()
    print(vector_counts.to_string())


def analyze_performance(df: pd.DataFrame):
    """Analyze performance metrics."""
    print_section("PERFORMANCE METRICS")
    
    # Filter out rows with missing query data
    query_df = df.dropna(subset=['qps', 'latency_p50_ms'])
    
    if len(query_df) == 0:
        print("No query data available for analysis")
        return
    
    print("\n1. Average QPS by Engine:")
    qps_by_engine = query_df.groupby('engine')['qps'].mean().sort_values(ascending=False)
    print(qps_by_engine.to_string())
    
    print("\n2. Average P50 Latency by Engine (ms):")
    latency_by_engine = query_df.groupby('engine')['latency_p50_ms'].mean().sort_values()
    print(latency_by_engine.to_string())
    
    print("\n3. Average Recall by Engine:")
    recall_by_engine = query_df.groupby('engine')['recall'].mean().sort_values(ascending=False)
    print(recall_by_engine.to_string())
    
    print("\n4. Ingest Throughput by Engine (vectors/sec):")
    ingest_df = df.dropna(subset=['ingest_throughput_vps'])
    if len(ingest_df) > 0:
        throughput_by_engine = ingest_df.groupby('engine')['ingest_throughput_vps'].mean().sort_values(ascending=False)
        print(throughput_by_engine.to_string())


def analyze_resources(df: pd.DataFrame):
    """Analyze resource usage."""
    print_section("RESOURCE USAGE")
    
    ingest_df = df.dropna(subset=['ingest_memory_peak_mb'])
    query_df = df.dropna(subset=['query_memory_peak_mb'])
    
    if len(ingest_df) > 0:
        print("\n1. Average Ingest Memory Peak by Engine (MB):")
        mem_by_engine = ingest_df.groupby('engine')['ingest_memory_peak_mb'].mean().sort_values(ascending=False)
        print(mem_by_engine.to_string())
    
    if len(query_df) > 0:
        print("\n2. Average Query Memory Peak by Engine (MB):")
        query_mem_by_engine = query_df.groupby('engine')['query_memory_peak_mb'].mean().sort_values(ascending=False)
        print(query_mem_by_engine.to_string())
    
    if len(ingest_df) > 0:
        print("\n3. Average CPU Usage During Ingest by Engine (%):")
        cpu_by_engine = ingest_df.groupby('engine')['ingest_cpu_percent_avg'].mean().sort_values(ascending=False)
        print(cpu_by_engine.to_string())


def analyze_concurrency(df: pd.DataFrame):
    """Analyze performance by concurrency level."""
    print_section("CONCURRENCY ANALYSIS")
    
    query_df = df.dropna(subset=['concurrency', 'qps', 'latency_p50_ms'])
    
    if len(query_df) == 0:
        print("No query data available for concurrency analysis")
        return
    
    print("\n1. Average QPS by Concurrency Level:")
    qps_by_concurrency = query_df.groupby('concurrency')['qps'].mean().sort_index()
    print(qps_by_concurrency.to_string())
    
    print("\n2. Average P50 Latency by Concurrency Level (ms):")
    latency_by_concurrency = query_df.groupby('concurrency')['latency_p50_ms'].mean().sort_index()
    print(latency_by_concurrency.to_string())
    
    print("\n3. QPS by Engine and Concurrency (avg):")
    qps_matrix = query_df.pivot_table(
        values='qps',
        index='engine',
        columns='concurrency',
        aggfunc='mean'
    )
    print(qps_matrix.to_string())


def analyze_data_quality(df: pd.DataFrame):
    """Analyze data quality and completeness."""
    print_section("DATA QUALITY")
    
    print("\n1. Missing Values by Column:")
    missing = df.isnull().sum()
    missing_pct = (missing / len(df) * 100).round(2)
    missing_df = pd.DataFrame({
        'Missing Count': missing,
        'Missing %': missing_pct
    })
    # Only show columns with missing values
    missing_df = missing_df[missing_df['Missing Count'] > 0].sort_values('Missing Count', ascending=False)
    print(missing_df.to_string())
    
    print(f"\n2. Total Records: {len(df)}")
    print(f"   Records with query data: {len(df.dropna(subset=['qps']))}")
    print(f"   Records with ingest data: {len(df.dropna(subset=['ingest_throughput_vps']))}")


def generate_summary_stats(df: pd.DataFrame):
    """Generate overall summary statistics."""
    print_section("SUMMARY STATISTICS")
    
    # Key performance metrics
    key_metrics = [
        'ingest_throughput_vps',
        'qps',
        'latency_p50_ms',
        'latency_p95_ms',
        'latency_p99_ms',
        'recall'
    ]
    
    available_metrics = [col for col in key_metrics if col in df.columns]
    
    if available_metrics:
        print("\nKey Performance Metrics:")
        print(df[available_metrics].describe().to_string())


def main():
    """Main execution function."""
    csv_path = Path(__file__).parent / 'benchmark_results_consolidated.csv'
    
    if not csv_path.exists():
        print(f"Error: {csv_path} not found!")
        print("Please run consolidate_benchmarks.py first.")
        return 1
    
    print("=" * 80)
    print("  BENCHMARK RESULTS ANALYSIS")
    print("=" * 80)
    print(f"\nLoading data from: {csv_path}")
    
    df = load_data(csv_path)
    print(f"Loaded {len(df)} records with {len(df.columns)} columns")
    
    # Run all analyses
    analyze_coverage(df)
    analyze_performance(df)
    analyze_resources(df)
    analyze_concurrency(df)
    analyze_data_quality(df)
    generate_summary_stats(df)
    
    print("\n" + "=" * 80)
    print("  Analysis Complete!")
    print("=" * 80)
    print(f"\nThe consolidated data is ready for import to Looker.")
    print(f"CSV file: {csv_path}")
    print(f"Size: {csv_path.stat().st_size / 1024:.1f} KB")
    
    return 0


if __name__ == '__main__':
    exit(main())

