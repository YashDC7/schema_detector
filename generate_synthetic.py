import yaml
import pandas as pd
from sdv.metadata import SingleTableMetadata
from sdv.single_table import CTGANSynthesizer

def generate_synthetic_data(original_csv, schema_yaml, output_csv, num_rows=None):
    # Load original data
    df = pd.read_csv(original_csv)
    if num_rows is None:
        num_rows = len(df)
    
    # Load schema
    with open(schema_yaml, 'r') as f:
        schema = yaml.safe_load(f)
    
    # Preprocess data to match expected types
    for col, meta_info in schema['columns'].items():
        if col in df.columns:
            semantic_type = meta_info.get('semantic', 'numerical')
            if semantic_type == 'boolean':
                # Convert to proper boolean
                df[col] = df[col].astype(bool)
            elif semantic_type == 'categorical':
                # Convert to string for categorical
                df[col] = df[col].astype(str)
            elif semantic_type == 'datetime':
                # Convert to datetime
                df[col] = pd.to_datetime(df[col], errors='coerce')
    
    # Create SDV metadata
    meta = SingleTableMetadata()
    
    # Map semantic types to SDV types
    sdv_type_mapping = {
        'numerical': 'numerical',
        'categorical': 'categorical', 
        'boolean': 'boolean',
        'datetime': 'datetime',
        'free_text': 'text',
        'ordinal': 'numerical'
    }
    
    # Add columns to metadata
    for col, meta_info in schema['columns'].items():
        if col in df.columns:
            semantic_type = meta_info.get('semantic', 'numerical')
            sdv_type = sdv_type_mapping.get(semantic_type, 'numerical')
            meta.add_column(col, sdtype=sdv_type)
    
    # Generate synthetic data
    print("Training synthesizer...")
    synthesizer = CTGANSynthesizer(meta)
    synthesizer.fit(df)
    
    print(f"Generating {num_rows} synthetic rows...")
    synthetic_df = synthesizer.sample(num_rows=num_rows)
    
    # Save synthetic data
    synthetic_df.to_csv(output_csv, index=False)
    print(f"Synthetic data saved to {output_csv}")
    
    return synthetic_df

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--original", required=True, help="Original CSV file")
    parser.add_argument("--schema", required=True, help="Schema YAML file")
    parser.add_argument("--output", required=True, help="Output CSV file")
    parser.add_argument("--rows", type=int, help="Number of rows to generate")
    args = parser.parse_args()
    
    generate_synthetic_data(args.original, args.schema, args.output, args.rows)
