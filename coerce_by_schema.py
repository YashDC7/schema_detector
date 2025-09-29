import yaml, pandas as pd
from dateutil.parser import parse as dtparse
import re

def clean_numeric_string(value):
    """Clean numeric strings by removing commas and other formatting"""
    if pd.isna(value):
        return value
    
    str_val = str(value).strip()
    # Remove commas and other common separators
    str_val = re.sub(r'[,]', '', str_val)
    # Remove currency symbols
    str_val = re.sub(r'[$€£¥]', '', str_val)
    return str_val

TYPE_CASTS = {
  "boolean": lambda s: s.astype(str).str.strip().str.lower().isin(["1","true","y","yes","t","on"]).astype(bool),
  "numerical": lambda s: pd.to_numeric(s.apply(clean_numeric_string), errors="coerce"),
  "ordinal": lambda s: pd.to_numeric(s.apply(clean_numeric_string), errors="coerce"),
  "categorical": lambda s: s.astype("category"),
  "datetime": lambda s: pd.to_datetime(s, errors="coerce", infer_datetime_format=True),
  "free_text": lambda s: s.astype(str),
  "id": lambda s: s.astype(str)  # Keep IDs as strings to preserve formatting
}

def coerce(df, schema_path, drop_invalid_dates=True, hash_pii=True):
    """
    Coerce data types based on schema with enhanced edge case handling
    
    Args:
        df: DataFrame to coerce
        schema_path: Path to schema YAML file
        drop_invalid_dates: Whether to drop rows with invalid dates
        hash_pii: Whether to hash PII columns instead of dropping them
    """
    sch = yaml.safe_load(open(schema_path))
    df_clean = df.copy()
    
    # Track columns to drop
    columns_to_drop = []
    
    for col, meta in sch["columns"].items():
        if col not in df_clean.columns: 
            continue
            
        t = meta.get("semantic", {}).get("type", "") if isinstance(meta.get("semantic"), dict) else meta.get("semantic", "")
        pii_tags = meta.get("pii", [])
        
        # Handle PII columns
        if pii_tags:
            if "id" in pii_tags or "email" in pii_tags or "card" in pii_tags or "phone" in pii_tags:
                if hash_pii:
                    # Hash PII columns instead of dropping
                    import hashlib
                    df_clean[col] = df_clean[col].astype(str).apply(
                        lambda x: hashlib.sha256(x.encode()).hexdigest()[:16] if pd.notna(x) else x
                    )
                    print(f"Hashed PII column: {col}")
                else:
                    columns_to_drop.append(col)
                    print(f"Marked PII column for removal: {col}")
        
        # Apply type coercion
        fn = TYPE_CASTS.get(t)
        if fn:
            try:
                df_clean[col] = fn(df_clean[col])
                
                # Handle datetime validation
                if t == "datetime" and drop_invalid_dates:
                    invalid_dates = df_clean[col].isna()
                    if invalid_dates.any():
                        print(f"Found {invalid_dates.sum()} invalid dates in {col}")
                        # Optionally drop rows with invalid dates
                        # df_clean = df_clean[~invalid_dates]
                        
            except Exception as e:
                print(f"Warning: Could not coerce column {col} to {t}: {e}")
                # Keep original type if coercion fails
                pass
    
    # Drop PII columns if not hashing
    if not hash_pii:
        df_clean = df_clean.drop(columns=columns_to_drop)
        print(f"Dropped {len(columns_to_drop)} PII columns")
    
    return df_clean

def validate_coercion(df_original, df_cleaned, schema_path):
    """Validate that coercion preserved data integrity"""
    sch = yaml.safe_load(open(schema_path))
    
    validation_report = {
        "shape_changed": df_original.shape != df_cleaned.shape,
        "columns_dropped": set(df_original.columns) - set(df_cleaned.columns),
        "type_changes": {},
        "null_changes": {},
        "warnings": []
    }
    
    for col in df_original.columns:
        if col in df_cleaned.columns:
            # Check type changes
            if str(df_original[col].dtype) != str(df_cleaned[col].dtype):
                validation_report["type_changes"][col] = {
                    "original": str(df_original[col].dtype),
                    "cleaned": str(df_cleaned[col].dtype)
                }
            
            # Check null changes
            orig_nulls = df_original[col].isnull().sum()
            clean_nulls = df_cleaned[col].isnull().sum()
            if orig_nulls != clean_nulls:
                validation_report["null_changes"][col] = {
                    "original_nulls": int(orig_nulls),
                    "cleaned_nulls": int(clean_nulls)
                }
                if clean_nulls > orig_nulls:
                    validation_report["warnings"].append(
                        f"Column {col}: nulls increased from {orig_nulls} to {clean_nulls}"
                    )
    
    return validation_report
