#!/usr/bin/env python3
"""
Schema Detector Demo Script

This script demonstrates the complete workflow:
1. Schema detection
2. Data coercion and validation
3. Synthetic data generation
4. Schema reporting
"""

import os
import sys
import subprocess
import pandas as pd

def run_command(cmd, description):
    print(f"\n{'='*60}")
    print(f"STEP: {description}")
    print(f"{'='*60}")
    print(f"Running: {cmd}")
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"ERROR: {result.stderr}")
        return False
    else:
        print(result.stdout)
        return True

def main():
    print("Schema Detector Demo")
    print("===================")
    
    # Ensure we're in the project directory
    os.chdir('project')
    
    # Step 1: Detect schema
    if not run_command(
        "source venv/bin/activate && python src/detect_schema.py --infile data/sample_credit_data.csv --table credit_card_tx --target is_fraud --out schemas/credit_card_tx.yaml",
        "Schema Detection"
    ):
        return
    
    # Step 2: Coerce and validate data
    if not run_command(
        "source venv/bin/activate && python -c \"import pandas as pd; from src.coerce_by_schema import coerce; df = pd.read_csv('data/sample_credit_data.csv'); df_clean = coerce(df, 'schemas/credit_card_tx.yaml'); df_clean.to_parquet('data/sample_credit_data_clean.parquet'); print('Data coerced and saved')\"",
        "Data Coercion"
    ):
        return
    
    # Step 3: Validate data
    if not run_command(
        "source venv/bin/activate && python -c \"import pandas as pd; from src.expect_from_schema import build_expectations; df = pd.read_parquet('data/sample_credit_data_clean.parquet'); result = build_expectations(df, 'schemas/credit_card_tx.yaml'); print('Validation completed')\"",
        "Data Validation"
    ):
        return
    
    # Step 4: Generate schema report
    if not run_command(
        "source venv/bin/activate && python src/schema_report.py schemas/credit_card_tx.yaml reports/credit_card_tx_schema.csv",
        "Schema Reporting"
    ):
        return
    
    # Step 5: Generate synthetic data
    if not run_command(
        "source venv/bin/activate && python src/generate_synthetic.py --original data/sample_credit_data.csv --schema schemas/credit_card_tx.yaml --output data/synthetic_credit_data.csv --rows 200",
        "Synthetic Data Generation"
    ):
        return
    
    # Step 6: Show results
    print(f"\n{'='*60}")
    print("DEMO COMPLETED SUCCESSFULLY!")
    print(f"{'='*60}")
    
    print("\nGenerated Files:")
    print("- schemas/credit_card_tx.yaml (detected schema)")
    print("- data/sample_credit_data_clean.parquet (cleaned data)")
    print("- reports/credit_card_tx_schema.csv (schema report)")
    print("- data/synthetic_credit_data.csv (synthetic data)")
    
    print("\nSchema Report Preview:")
    try:
        report_df = pd.read_csv('reports/credit_card_tx_schema.csv')
        print(report_df.to_string(index=False))
    except Exception as e:
        print(f"Could not display report: {e}")

if __name__ == "__main__":
    main()
