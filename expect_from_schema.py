import yaml
import pandas as pd

def build_expectations(df, schema_path):
    sch = yaml.safe_load(open(schema_path))
    
    # Simple validation checks
    validation_results = {
        'statistics': {
            'total_rows': len(df),
            'total_columns': len(df.columns),
            'null_counts': df.isnull().sum().to_dict(),
            'dtypes': df.dtypes.to_dict()
        },
        'expectations': []
    }
    
    for col, meta in sch["columns"].items():
        if col not in df.columns: continue
        t = meta.get("semantic","")
        
        # Check for null values
        null_count = df[col].isnull().sum()
        null_pct = (null_count / len(df)) * 100
        
        validation_results['expectations'].append({
            'column': col,
            'semantic_type': t,
            'null_count': int(null_count),
            'null_percentage': round(null_pct, 2),
            'unique_count': df[col].nunique(),
            'dtype': str(df[col].dtype)
        })
        
        # Type-specific validations
        if t in ["numerical","ordinal"]:
            if null_pct > 1:  # More than 1% nulls
                validation_results['expectations'][-1]['warnings'] = ['High null percentage']
        elif t in ["categorical","boolean"]:
            if null_pct > 1:
                validation_results['expectations'][-1]['warnings'] = ['High null percentage']
        elif t == "datetime":
            # Check if values can be parsed as dates
            try:
                pd.to_datetime(df[col].dropna().head(10))
                validation_results['expectations'][-1]['date_parsing'] = 'OK'
            except:
                validation_results['expectations'][-1]['date_parsing'] = 'FAILED'
                validation_results['expectations'][-1]['warnings'] = ['Date parsing failed']
    
    return validation_results
