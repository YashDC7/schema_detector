#!/usr/bin/env python3
"""
Quick demo of edge case handling
"""

import pandas as pd
import subprocess
import sys

def demo_edge_cases():
    print("Schema Detector - Edge Case Handling Demo")
    print("=" * 50)
    
    # Create a simple edge case dataset
    data = {
        'customer_id': ['001', '002', '003'],  # ID that looks numeric
        'amount': ['$1,234.56', '€2,345.67', '$3,456.78'],  # Currency with formatting
        'is_active': ['Y', 'N', 'Y'],  # Boolean as string
        'created_date': ['01/15/2023', '2023-02-15', '15-03-2023'],  # Mixed date formats
        'merchant_name': ['Merchant_A_LLC', 'Merchant_B_Inc', 'Merchant_C_Corp'],  # High cardinality
        'email': ['user1@example.com', 'user2@example.com', 'user3@example.com'],  # PII
        'is_fraud': [0, 1, 0]  # Target
    }
    
    df = pd.DataFrame(data)
    df.to_csv('data/demo_edge_cases.csv', index=False)
    print("Created demo dataset with edge cases")
    print("\nOriginal data:")
    print(df)
    print(f"\nOriginal dtypes:\n{df.dtypes}")
    
    # Detect schema
    print("\n" + "=" * 50)
    print("DETECTING SCHEMA")
    print("=" * 50)
    
    result = subprocess.run([
        'python', 'src/detect_schema.py',
        '--infile', 'data/demo_edge_cases.csv',
        '--table', 'demo_edge_cases',
        '--target', 'is_fraud',
        '--out', 'schemas/demo_edge_cases.yaml'
    ], capture_output=True, text=True)
    
    if result.returncode == 0:
        print("✓ Schema detection successful!")
    else:
        print("✗ Schema detection failed!")
        print(result.stderr)
        return
    
    # Show detected schema
    print("\nDetected schema:")
    with open('schemas/demo_edge_cases.yaml', 'r') as f:
        print(f.read())
    
    # Test coercion
    print("\n" + "=" * 50)
    print("TESTING COERCION")
    print("=" * 50)
    
    try:
        from src.coerce_by_schema import coerce
        
        print("Coercing with PII hashing...")
        df_hashed = coerce(df, 'schemas/demo_edge_cases.yaml', hash_pii=True)
        print(f"\nHashed data types:\n{df_hashed.dtypes}")
        print(f"\nHashed data:\n{df_hashed}")
        
        print("\nCoercing with PII dropping...")
        df_dropped = coerce(df, 'schemas/demo_edge_cases.yaml', hash_pii=False)
        print(f"\nDropped data types:\n{df_dropped.dtypes}")
        print(f"\nDropped data:\n{df_dropped}")
        
    except Exception as e:
        print(f"Coercion failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    demo_edge_cases()
