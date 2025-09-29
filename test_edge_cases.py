#!/usr/bin/env python3
"""
Test script for edge case handling in schema detection
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

def create_edge_case_data():
    """Create a dataset with various edge cases"""
    
    # Set random seed for reproducibility
    np.random.seed(42)
    random.seed(42)
    
    n_rows = 1000
    
    data = {
        # ID that looks numeric but should be treated as ID
        'customer_id': [f"{i:06d}" for i in range(1000, 2000)],
        
        # Amounts with commas and currency symbols
        'amount': [f"${i:,.2f}" for i in np.random.lognormal(4, 1, n_rows)],
        'balance': [f"€{i:,.2f}" for i in np.random.lognormal(5, 1, n_rows)],
        
        # Booleans in various string formats
        'is_active': np.random.choice(['Y', 'N'], n_rows),
        'is_premium': np.random.choice(['True', 'False'], n_rows),
        'has_insurance': np.random.choice(['yes', 'no'], n_rows),
        'is_verified': np.random.choice(['1', '0'], n_rows),
        
        # Dates in mixed formats
        'created_date': [(datetime.now() - timedelta(days=np.random.randint(0, 365))).strftime('%m/%d/%Y') for _ in range(n_rows)],
        'last_login': [(datetime.now() - timedelta(days=np.random.randint(0, 30))).strftime('%Y-%m-%d %H:%M:%S') for _ in range(n_rows)],
        'birth_date': [(datetime(1950, 1, 1) + timedelta(days=np.random.randint(0, 20000))).strftime('%d-%m-%Y') for _ in range(n_rows)],
        
        # High cardinality categorical (should be treated as free text)
        'merchant_name': [f"Merchant_{i}_{random.choice(['LLC', 'Inc', 'Corp', 'Ltd'])}" for i in range(n_rows)],
        
        # Regular categorical
        'category': np.random.choice(['grocery', 'gas', 'restaurant', 'online', 'pharmacy'], n_rows),
        
        # PII data
        'email': [f"user{i}@example.com" for i in range(n_rows)],
        'phone': [f"+1-{np.random.randint(200, 999)}-{np.random.randint(100, 999)}-{np.random.randint(1000, 9999)}" for _ in range(n_rows)],
        'ssn': [f"{np.random.randint(100, 999)}-{np.random.randint(10, 99)}-{np.random.randint(1000, 9999)}" for _ in range(n_rows)],
        
        # Mixed numeric/string data
        'score': [f"{i}" if i % 2 == 0 else f"{i}.5" for i in np.random.randint(0, 100, n_rows)],
        
        # Target variable
        'is_fraud': np.random.choice([0, 1], n_rows, p=[0.95, 0.05])
    }
    
    return pd.DataFrame(data)

def test_edge_cases():
    """Test the edge case handling"""
    print("Creating edge case dataset...")
    df = create_edge_case_data()
    df.to_csv('data/edge_case_data.csv', index=False)
    print(f"Created dataset with {len(df)} rows and {len(df.columns)} columns")
    
    print("\nOriginal data types:")
    print(df.dtypes)
    
    print("\nSample data:")
    print(df.head())
    
    # Test schema detection
    print("\n" + "="*60)
    print("TESTING SCHEMA DETECTION")
    print("="*60)
    
    import subprocess
    result = subprocess.run([
        'python', 'src/detect_schema.py', 
        '--infile', 'data/edge_case_data.csv',
        '--table', 'edge_case_test',
        '--target', 'is_fraud',
        '--out', 'schemas/edge_case_test.yaml'
    ], capture_output=True, text=True)
    
    if result.returncode == 0:
        print("Schema detection successful!")
        print(result.stdout)
    else:
        print("Schema detection failed!")
        print(result.stderr)
    
    # Test data coercion
    print("\n" + "="*60)
    print("TESTING DATA COERCION")
    print("="*60)
    
    try:
        from src.coerce_by_schema import coerce, validate_coercion
        
        print("Coercing data with PII hashing...")
        df_hashed = coerce(df, 'schemas/edge_case_test.yaml', hash_pii=True)
        
        print("Coercing data with PII dropping...")
        df_dropped = coerce(df, 'schemas/edge_case_test.yaml', hash_pii=False)
        
        print(f"\nOriginal shape: {df.shape}")
        print(f"Hashed shape: {df_hashed.shape}")
        print(f"Dropped shape: {df_dropped.shape}")
        
        print("\nHashed data types:")
        print(df_hashed.dtypes)
        
        print("\nDropped data types:")
        print(df_dropped.dtypes)
        
        # Validate coercion
        print("\nValidation report (hashed):")
        validation = validate_coercion(df, df_hashed, 'schemas/edge_case_test.yaml')
        print(f"Shape changed: {validation['shape_changed']}")
        print(f"Columns dropped: {validation['columns_dropped']}")
        print(f"Type changes: {len(validation['type_changes'])}")
        print(f"Warnings: {validation['warnings']}")
        
    except Exception as e:
        print(f"Coercion test failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_edge_cases()
