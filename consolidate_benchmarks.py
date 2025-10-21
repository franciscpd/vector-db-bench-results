#!/usr/bin/env python3
"""
Benchmark Data Consolidation Script

This script consolidates benchmark results from multiple memory tiers, engines,
dimensions, and executions into a single normalized CSV file optimized for
visualization in Looker.
"""

import json
import logging
from pathlib import Path
from typing import Dict, List, Optional, Any
import pandas as pd
from datetime import datetime


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class BenchmarkConsolidator:
    """Consolidates benchmark data from multiple sources into a single DataFrame."""
    
    MEMORY_TIERS = ['1gb', '2gb', '3gb', '4gb', 'unlimited']
    ENGINES = ['mongodb', 'opensearch', 'pgvector', 'qdrant']
    
    def __init__(self, base_path: Path):
        """
        Initialize the consolidator.
        
        Args:
            base_path: Root directory containing benchmark results
        """
        self.base_path = Path(base_path)
        self.results: List[Dict[str, Any]] = []
        self.stats = {
            'processed': 0,
            'errors': 0,
            'missing_files': 0,
            'total_executions': 0
        }
    
    def read_json_safe(self, file_path: Path) -> Optional[Dict]:
        """
        Safely read a JSON file.
        
        Args:
            file_path: Path to JSON file
            
        Returns:
            Parsed JSON data or None if file doesn't exist or is invalid
        """
        try:
            if not file_path.exists():
                return None
            with open(file_path, 'r') as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError) as e:
            logger.warning(f"Error reading {file_path}: {e}")
            self.stats['errors'] += 1
            return None
    
    def extract_metadata(self, metadata_path: Path) -> Optional[Dict]:
        """
        Extract metadata from benchmark_metadata.json.
        
        Args:
            metadata_path: Path to metadata JSON file
            
        Returns:
            Dictionary with metadata or None if file doesn't exist
        """
        data = self.read_json_safe(metadata_path)
        if not data:
            return None
        
        return {
            'total_vectors': data.get('total_vectors'),
            'total_queries': data.get('total_queries'),
            'timestamp': data.get('timestamp'),
            'execution_datetime': data.get('datetime'),
        }
    
    def extract_ingest_data(self, ingest_path: Path) -> Dict:
        """
        Extract ingestion metrics from ingest.json.
        
        Args:
            ingest_path: Path to ingest JSON file
            
        Returns:
            Dictionary with ingestion metrics
        """
        data = self.read_json_safe(ingest_path)
        if not data:
            return {}
        
        # Extract container delta if available
        container_delta = data.get('container_delta', {})
        
        return {
            'ingest_vectors': data.get('vectors'),
            'ingest_elapsed_seconds': data.get('elapsed_seconds'),
            'ingest_throughput_vps': data.get('throughput_vps'),
            'ingest_cpu_percent_avg': container_delta.get('cpu_percent_avg'),
            'ingest_memory_delta_mb': container_delta.get('memory_delta_mb'),
            'ingest_memory_peak_mb': container_delta.get('memory_peak_mb'),
            'ingest_network_rx_delta_mb': container_delta.get('network_rx_delta_mb'),
            'ingest_network_tx_delta_mb': container_delta.get('network_tx_delta_mb'),
            'ingest_blkio_read_delta_mb': container_delta.get('blkio_read_delta_mb'),
            'ingest_blkio_write_delta_mb': container_delta.get('blkio_write_delta_mb'),
        }
    
    def extract_query_data(self, query_path: Path) -> Dict:
        """
        Extract query metrics from queries_*.json file.
        
        Args:
            query_path: Path to query JSON file
            
        Returns:
            Dictionary with query metrics
        """
        data = self.read_json_safe(query_path)
        if not data:
            return {}
        
        # Extract latency statistics
        latency = data.get('latency_ms', {})
        
        # Extract container delta if available
        container_delta = data.get('container_delta', {})
        
        return {
            'queries_count': data.get('queries'),
            'concurrency': data.get('concurrency'),
            'k': data.get('k'),
            'num_candidates': data.get('num_candidates'),
            'qps': data.get('qps'),
            'recall': data.get('recall'),
            'recall_std': data.get('recall_std'),
            'latency_min_ms': latency.get('min'),
            'latency_p50_ms': latency.get('p50'),
            'latency_p90_ms': latency.get('p90'),
            'latency_p95_ms': latency.get('p95'),
            'latency_p99_ms': latency.get('p99'),
            'latency_max_ms': latency.get('max'),
            'latency_mean_ms': latency.get('mean'),
            'query_cpu_percent_avg': container_delta.get('cpu_percent_avg'),
            'query_memory_delta_mb': container_delta.get('memory_delta_mb'),
            'query_memory_peak_mb': container_delta.get('memory_peak_mb'),
            'query_network_rx_delta_mb': container_delta.get('network_rx_delta_mb'),
            'query_network_tx_delta_mb': container_delta.get('network_tx_delta_mb'),
            'query_blkio_read_delta_mb': container_delta.get('blkio_read_delta_mb'),
            'query_blkio_write_delta_mb': container_delta.get('blkio_write_delta_mb'),
        }
    
    def process_execution(
        self,
        memory_tier: str,
        engine: str,
        dimension: str,
        timestamp: str,
        execution_path: Path
    ) -> None:
        """
        Process a single benchmark execution.
        
        Args:
            memory_tier: Memory tier (1gb, 2gb, etc.)
            engine: Database engine name
            dimension: Vector dimension
            timestamp: Execution timestamp
            execution_path: Path to execution directory
        """
        self.stats['total_executions'] += 1
        
        # Read metadata
        metadata_path = execution_path / 'benchmark_metadata.json'
        metadata = self.extract_metadata(metadata_path)
        
        # Read ingestion data
        ingest_path = execution_path / 'ingest.json'
        ingest_data = self.extract_ingest_data(ingest_path)
        
        if not ingest_data:
            logger.warning(f"Missing ingest data for {execution_path}")
            self.stats['missing_files'] += 1
        
        # Base record with identification fields
        base_record = {
            'memory_tier': memory_tier,
            'engine': engine,
            'dimension': int(dimension.replace('dim', '')),
            'timestamp': timestamp,
        }
        
        # Add metadata if available
        if metadata:
            base_record.update(metadata)
        else:
            # If no metadata file, try to get total_vectors from ingest data
            base_record['total_vectors'] = ingest_data.get('ingest_vectors')
            base_record['execution_datetime'] = None
        
        # Add ingestion data
        base_record.update(ingest_data)
        
        # Find and process all query files
        query_files = list(execution_path.glob('queries_*.json'))
        
        if not query_files:
            logger.warning(f"No query files found for {execution_path}")
            self.stats['missing_files'] += 1
            # Still add the record with just ingestion data
            self.results.append(base_record)
            self.stats['processed'] += 1
            return
        
        # Process each query configuration
        for query_file in query_files:
            query_data = self.extract_query_data(query_file)
            
            if query_data:
                # Create a complete record for this query configuration
                record = base_record.copy()
                record.update(query_data)
                self.results.append(record)
                self.stats['processed'] += 1
            else:
                logger.warning(f"Failed to extract data from {query_file}")
                self.stats['errors'] += 1
    
    def process_all(self) -> None:
        """Process all benchmark executions across all memory tiers."""
        logger.info(f"Starting consolidation from {self.base_path}")
        
        for memory_tier in self.MEMORY_TIERS:
            tier_path = self.base_path / memory_tier
            
            if not tier_path.exists():
                logger.warning(f"Memory tier directory not found: {tier_path}")
                continue
            
            logger.info(f"Processing memory tier: {memory_tier}")
            
            for engine in self.ENGINES:
                engine_path = tier_path / engine
                
                if not engine_path.exists():
                    logger.debug(f"Engine directory not found: {engine_path}")
                    continue
                
                # Find all dimension directories
                dimension_dirs = [d for d in engine_path.iterdir() if d.is_dir() and d.name.startswith('dim')]
                
                for dim_dir in dimension_dirs:
                    dimension = dim_dir.name
                    
                    # Find all timestamp directories
                    timestamp_dirs = [d for d in dim_dir.iterdir() if d.is_dir()]
                    
                    for ts_dir in timestamp_dirs:
                        timestamp = ts_dir.name
                        
                        logger.debug(f"Processing: {memory_tier}/{engine}/{dimension}/{timestamp}")
                        
                        self.process_execution(
                            memory_tier=memory_tier,
                            engine=engine,
                            dimension=dimension,
                            timestamp=timestamp,
                            execution_path=ts_dir
                        )
    
    def create_dataframe(self) -> pd.DataFrame:
        """
        Create a pandas DataFrame from collected results.
        
        Returns:
            DataFrame with all benchmark results
        """
        if not self.results:
            logger.warning("No results to create DataFrame")
            return pd.DataFrame()
        
        df = pd.DataFrame(self.results)
        
        # Define column order for better organization
        id_cols = [
            'memory_tier', 'engine', 'dimension', 'total_vectors',
            'timestamp', 'execution_datetime', 'concurrency', 'k', 'num_candidates'
        ]
        
        ingest_perf_cols = [
            'ingest_vectors', 'ingest_elapsed_seconds', 'ingest_throughput_vps'
        ]
        
        ingest_resource_cols = [
            'ingest_cpu_percent_avg', 'ingest_memory_delta_mb', 'ingest_memory_peak_mb',
            'ingest_network_rx_delta_mb', 'ingest_network_tx_delta_mb',
            'ingest_blkio_read_delta_mb', 'ingest_blkio_write_delta_mb'
        ]
        
        query_perf_cols = [
            'queries_count', 'qps', 'recall', 'recall_std'
        ]
        
        query_latency_cols = [
            'latency_min_ms', 'latency_p50_ms', 'latency_p90_ms',
            'latency_p95_ms', 'latency_p99_ms', 'latency_max_ms', 'latency_mean_ms'
        ]
        
        query_resource_cols = [
            'query_cpu_percent_avg', 'query_memory_delta_mb', 'query_memory_peak_mb',
            'query_network_rx_delta_mb', 'query_network_tx_delta_mb',
            'query_blkio_read_delta_mb', 'query_blkio_write_delta_mb'
        ]
        
        # Combine all columns in order
        ordered_cols = (
            id_cols + ingest_perf_cols + ingest_resource_cols +
            query_perf_cols + query_latency_cols + query_resource_cols
        )
        
        # Reorder columns (only existing ones)
        existing_cols = [col for col in ordered_cols if col in df.columns]
        remaining_cols = [col for col in df.columns if col not in existing_cols]
        df = df[existing_cols + remaining_cols]
        
        # Sort data
        sort_cols = ['memory_tier', 'engine', 'dimension', 'total_vectors', 'timestamp', 'concurrency', 'k']
        sort_cols = [col for col in sort_cols if col in df.columns]
        if sort_cols:
            df = df.sort_values(sort_cols)
        
        # Optimize data types
        df = self.optimize_dtypes(df)
        
        return df
    
    def optimize_dtypes(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Optimize DataFrame data types for memory efficiency.
        
        Args:
            df: Input DataFrame
            
        Returns:
            DataFrame with optimized data types
        """
        # Convert integer columns
        int_cols = ['dimension', 'total_vectors', 'concurrency', 'k', 'queries_count', 'ingest_vectors']
        for col in int_cols:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce').astype('Int32')
        
        # Convert float columns
        float_cols = [
            'ingest_elapsed_seconds', 'ingest_throughput_vps',
            'ingest_cpu_percent_avg', 'ingest_memory_delta_mb', 'ingest_memory_peak_mb',
            'ingest_network_rx_delta_mb', 'ingest_network_tx_delta_mb',
            'ingest_blkio_read_delta_mb', 'ingest_blkio_write_delta_mb',
            'qps', 'recall', 'recall_std',
            'latency_min_ms', 'latency_p50_ms', 'latency_p90_ms',
            'latency_p95_ms', 'latency_p99_ms', 'latency_max_ms', 'latency_mean_ms',
            'query_cpu_percent_avg', 'query_memory_delta_mb', 'query_memory_peak_mb',
            'query_network_rx_delta_mb', 'query_network_tx_delta_mb',
            'query_blkio_read_delta_mb', 'query_blkio_write_delta_mb'
        ]
        for col in float_cols:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce').astype('float32')
        
        # Convert categorical columns
        categorical_cols = ['memory_tier', 'engine', 'timestamp']
        for col in categorical_cols:
            if col in df.columns:
                df[col] = df[col].astype('category')
        
        return df
    
    def save_to_csv(self, df: pd.DataFrame, output_path: Path) -> None:
        """
        Save DataFrame to CSV file.
        
        Args:
            df: DataFrame to save
            output_path: Output CSV file path
        """
        logger.info(f"Saving results to {output_path}")
        df.to_csv(output_path, index=False)
        logger.info(f"Successfully saved {len(df)} rows to CSV")
    
    def print_stats(self) -> None:
        """Print consolidation statistics."""
        logger.info("=" * 60)
        logger.info("Consolidation Statistics:")
        logger.info(f"  Total executions found: {self.stats['total_executions']}")
        logger.info(f"  Records processed: {self.stats['processed']}")
        logger.info(f"  Errors encountered: {self.stats['errors']}")
        logger.info(f"  Missing files: {self.stats['missing_files']}")
        logger.info("=" * 60)


def main():
    """Main execution function."""
    # Get the script directory
    script_dir = Path(__file__).parent
    
    # Output file
    output_file = script_dir / 'benchmark_results_consolidated.csv'
    
    logger.info("Benchmark Data Consolidation Tool")
    logger.info("=" * 60)
    
    # Create consolidator
    consolidator = BenchmarkConsolidator(script_dir)
    
    # Process all benchmark data
    consolidator.process_all()
    
    # Print statistics
    consolidator.print_stats()
    
    # Create DataFrame
    df = consolidator.create_dataframe()
    
    if df.empty:
        logger.error("No data to export. Exiting.")
        return 1
    
    logger.info(f"Created DataFrame with shape: {df.shape}")
    logger.info(f"Columns: {list(df.columns)}")
    
    # Save to CSV
    consolidator.save_to_csv(df, output_file)
    
    # Print sample of data
    logger.info("\nFirst few rows of consolidated data:")
    print(df.head())
    
    logger.info("\nData summary:")
    print(df.describe())
    
    return 0


if __name__ == '__main__':
    exit(main())

