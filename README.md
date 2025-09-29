# Schema Detector

A comprehensive schema detection and data validation system that combines SDV (Synthetic Data Vault) with custom semantic rules and PII detection.

## Features

- **Automatic Schema Detection**: Uses SDV's metadata detection as a base
- **Semantic Type Classification**: Custom rules for boolean, datetime, categorical, numerical, ordinal, and free-text detection
- **PII Detection**: Regex-based detection of emails, phone numbers, and credit card numbers
- **Data Coercion**: Automatic type conversion based on detected schemas
- **Validation**: Great Expectations integration for data quality checks
- **Reporting**: CSV reports for easy review and sharing

## Quick Start

### 1. Setup Environment

```bash
cd project
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Detect Schema

```bash
python src/detect_schema.py --infile data/your_data.csv --table your_table_name --target target_column --out schemas/your_table.yaml
```

### 3. Coerce and Validate Data

```bash
# Coerce data types
python -c "
import pandas as pd
from src.coerce_by_schema import coerce
df = pd.read_csv('data/your_data.csv')
df = coerce(df, 'schemas/your_table.yaml')
df.to_parquet('data/your_data_clean.parquet')
"

# Validate with Great Expectations
python -c "
import pandas as pd
from src.expect_from_schema import build_expectations
df = pd.read_parquet('data/your_data_clean.parquet')
result = build_expectations(df, 'schemas/your_table.yaml')
print('Validation Statistics:', result['statistics'])
"
```

### 4. Generate Schema Report

```bash
python src/schema_report.py schemas/your_table.yaml reports/your_table_schema.csv
```

## Project Structure

```
project/
├── data/                # Input CSV/Parquet files
├── schemas/             # Detected YAML/JSON schemas
├── src/
│   ├── detect_schema.py    # Main schema detection script
│   ├── rules.py            # Custom detection rules
│   ├── coerce_by_schema.py # Data type coercion
│   ├── expect_from_schema.py # Great Expectations validation
│   └── schema_report.py    # Schema reporting
├── reports/             # Profiling CSVs and logs
├── venv/                # Virtual environment
├── requirements.txt     # Python dependencies
└── README.md           # This file
```

## Configuration

Edit `src/rules.py` to customize:

- `CAT_UNIQUE_RATIO`: Threshold for categorical detection (default: 0.05)
- `BOOL_CANDIDATES`: Values considered boolean
- `PII_PATTERNS`: Regex patterns for PII detection

## Example Usage

### Detect Schema for Credit Card Dataset

```bash
python src/detect_schema.py \
  --infile data/uci_credit.csv \
  --table credit_card_tx \
  --target default_payment_next_month \
  --out schemas/credit_card_tx.yaml
```

### Generate Synthetic Data

```python
from sdv.metadata import SingleTableMetadata
from sdv.single_table import CTGANSynthesizer
import yaml
import pandas as pd

# Load schema and data
df = pd.read_csv("data/uci_credit.csv")
sch = yaml.safe_load(open("schemas/credit_card_tx.yaml"))

# Rebuild SDV metadata
meta = SingleTableMetadata()
meta.update_columns({
    c: {"sdtype": m.get("sdv_dtype", "numerical")} 
    for c, m in sch["columns"].items() 
    if c in df.columns
})

# Generate synthetic data
synth = CTGANSynthesizer(meta)
synth.fit(df)
synthetic = synth.sample(num_rows=len(df))
synthetic.to_csv("data/uci_credit_synth.csv", index=False)
```

## Schema Output Format

The generated YAML schema includes:

```yaml
table: your_table_name
columns:
  column_name:
    sdv_dtype: "numerical"  # SDV detected type
    semantic: "categorical"  # Custom semantic type
    pii: ["email"]          # Detected PII types
    role: "target"          # Column role (if target)
meta:
  source_path: "data/your_data.csv"
  rows_profiled: 1000
  target: "target_column"
  detectors: ["SDV.detect_from_dataframe", "custom_rules", "regex_pii"]
```

## Dependencies

- pandas: Data manipulation
- pyarrow: Parquet file support
- sdv: Synthetic data generation and schema detection
- great-expectations: Data validation
- pyyaml: YAML file handling
- python-dateutil: Date parsing

## License

MIT License

## Edge Case Handling

The system handles common real-world data issues:

### 1. IDs that Look Numeric
- Detects columns like `customer_id=12345` as identifiers
- Preserves formatting by keeping as strings
- Tags as PII for security

### 2. Formatted Currency
- Cleans `"$1,234.56"` → `1234.56`
- Removes commas and currency symbols
- Converts to proper numeric types

### 3. String Booleans
- Handles `"Y/N"`, `"True/False"`, `"yes/no"`, `"1/0"`
- Converts to proper boolean types
- Supports international formats

### 4. Mixed Date Formats
- Parses `"01/15/2023"`, `"2023-01-15"`, `"15-01-2023"`
- Uses dateutil for robust parsing
- Handles invalid dates gracefully

### 5. High Cardinality Categoricals
- Detects columns with thousands of unique values
- Treats as free text for modeling
- Option to hash bucket later

### 6. PII Detection
- Enhanced regex patterns for emails, phones, SSNs
- Automatic ID column detection
- Options to hash, drop, or tag sensitive data

### 7. Mixed Data Types
- Handles `"123"` and `"123.5"` in same column
- Cleans and converts to numeric
- Preserves data integrity

## Testing Edge Cases

```bash
python test_edge_cases.py
```

This creates a comprehensive test dataset and validates all edge case handling.

## Configuration

Customize detection rules in `src/rules.py`:

```python
CAT_UNIQUE_RATIO = 0.05              # Categorical threshold
BOOL_CANDIDATES = {"0","1","true","false","y","n","yes","no"}
PII_PATTERNS = {
    "email": re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
    "phone": re.compile(r"\+?\d[\d\-\s\(\)]{7,}\d"),
    "card":  re.compile(r"\b(?:\d[ -]*?){13,19}\b"),
    "ssn":   re.compile(r"\b\d{3}-\d{2}-\d{4}\b"),
}
```

See `EDGE_CASES.md` for detailed documentation.
