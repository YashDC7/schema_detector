from dateutil.parser import parse as dtparse
import re
import pandas as pd

CAT_UNIQUE_RATIO = 0.05              # tweak per dataset
BOOL_CANDIDATES = {"0","1","true","false","y","n","yes","no","t","f","on","off"}
PII_PATTERNS = {
    "email": re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
    "phone": re.compile(r"\+?\d[\d\-\s\(\)]{7,}\d"),
    "card":  re.compile(r"\b(?:\d[ -]*?){13,19}\b"),
    "ssn":   re.compile(r"\b\d{3}-\d{2}-\d{4}\b"),
}

# ID patterns - numeric IDs that should be treated as identifiers
ID_PATTERNS = [
    re.compile(r"^\d{4,}$"),  # 4+ digit numbers
    re.compile(r"^[A-Z]{2,}\d{4,}$"),  # Letters followed by digits
    re.compile(r"^\d{4,}[A-Z]{2,}$"),  # Digits followed by letters
]

def is_boolish(series):
    """Enhanced boolean detection for various string formats"""
    # Convert to string and normalize
    str_vals = series.dropna().astype(str).str.strip().str.lower()
    unique_vals = set(str_vals.unique()[:1000])
    
    # Check against boolean candidates
    if unique_vals.issubset(BOOL_CANDIDATES):
        return True
    
    # Check for Y/N patterns
    if unique_vals.issubset({"y", "n", "yes", "no"}):
        return True
        
    # Check for True/False patterns
    if unique_vals.issubset({"true", "false", "t", "f"}):
        return True
        
    return False

def is_id_column(name, series):
    """Detect if column contains ID-like values"""
    # Check column name patterns
    id_name_patterns = [
        r".*id$", r".*_id$", r"^id$", r".*key$", r".*_key$",
        r".*code$", r".*_code$", r".*num$", r".*_num$"
    ]
    
    name_lower = name.lower()
    if any(re.search(pattern, name_lower) for pattern in id_name_patterns):
        return True
    
    # Check if values look like IDs (numeric with high cardinality)
    if series.dtype in ['int64', 'float64']:
        nunique = series.nunique(dropna=True)
        if nunique > len(series) * 0.8:  # High cardinality
            return True
    
    # Check string patterns
    if series.dtype == 'object':
        sample = series.dropna().astype(str).head(100)
        if all(any(pattern.match(str(val)) for pattern in ID_PATTERNS) for val in sample):
            return True
    
    return False

def is_datetime_series(series):
    """Enhanced datetime detection with better error handling"""
    # Only check string columns for datetime patterns
    if series.dtype not in ['object', 'string']:
        return False
    
    try:
        sample = series.dropna().astype(str).head(50)
        # Try parsing with dateutil
        parsed_dates = [dtparse(x, fuzzy=False) for x in sample]
        # Check if we got reasonable dates (not too far in past/future)
        current_year = pd.Timestamp.now().year
        valid_dates = [d for d in parsed_dates if 1900 <= d.year <= current_year + 10]
        return len(valid_dates) >= len(sample) * 0.8  # 80% success rate
    except Exception:
        return False

def is_high_cardinality_categorical(series, threshold=1000):
    """Detect high cardinality categoricals that should be treated as free text"""
    if series.dtype == 'object':
        nunique = series.nunique(dropna=True)
        return nunique > threshold
    return False

def guess_semantic(name, series):
    """Enhanced semantic type detection with edge case handling"""
    s = series.dropna()
    dtype = str(series.dtype)
    nunique = s.nunique(dropna=True)
    ratio = nunique / max(1, len(s))

    # Check for ID columns first
    if is_id_column(name, series):
        return {"type": "id", "pii_risk": "high"}
    
    # Check for high cardinality categoricals
    if is_high_cardinality_categorical(series):
        return {"type": "free_text", "note": "high_cardinality_categorical"}
    
    # Explicit rules
    if is_boolish(series): 
        return {"type": "boolean"}
    
    if is_datetime_series(series): 
        return {"type": "datetime"}

    # Numeric vs string
    if "int" in dtype or "float" in dtype:
        # ordinal-like if small unique count
        if nunique <= 20: 
            return {"type": "ordinal"}
        return {"type": "numerical"}
    else:
        # object/string
        if ratio <= CAT_UNIQUE_RATIO: 
            return {"type": "categorical"}
        return {"type": "free_text"}

def detect_pii(name, series):
    """Enhanced PII detection with ID handling"""
    # Check for ID columns
    if is_id_column(name, series):
        return ["id"]
    
    # Only check for PII in text columns
    if series.dtype not in ['object', 'string']:
        return []
    
    text = " ".join(series.dropna().astype(str).head(200).tolist())
    hits = [k for k, pat in PII_PATTERNS.items() if pat.search(text)]
    return hits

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
