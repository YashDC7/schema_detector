# Schema Detector Project - Complete Implementation

## Overview
A comprehensive schema detection and data validation system that combines SDV (Synthetic Data Vault) with custom semantic rules and PII detection.

## Project Structure
```
project/
├── data/                           # Data files
│   ├── sample_credit_data.csv     # Sample dataset
│   ├── sample_credit_data_clean.parquet  # Cleaned data
│   └── synthetic_credit_data.csv  # Generated synthetic data
├── schemas/                        # Detected schemas
│   └── credit_card_tx.yaml        # Generated schema
├── src/                           # Source code
│   ├── detect_schema.py          # Main schema detection
│   ├── rules.py                  # Custom detection rules
│   ├── coerce_by_schema.py       # Data type coercion
│   ├── expect_from_schema.py     # Data validation
│   ├── schema_report.py          # Schema reporting
│   └── generate_synthetic.py     # Synthetic data generation
├── reports/                       # Generated reports
│   └── credit_card_tx_schema.csv # Schema report
├── venv/                         # Virtual environment
├── requirements.txt              # Dependencies
├── README.md                     # Documentation
├── demo.py                       # Demo script
└── schema_detector              # CLI wrapper
```

## Key Features Implemented

### 1. Schema Detection (`src/detect_schema.py`)
- Uses SDV's metadata detection as base
- Enriches with custom semantic rules
- Detects PII using regex patterns
- Supports CSV and Parquet files
- Command-line interface

### 2. Custom Rules (`src/rules.py`)
- Semantic type classification (boolean, datetime, categorical, numerical, ordinal, free-text)
- PII detection (email, phone, credit card)
- Configurable thresholds
- Robust datetime detection

### 3. Data Coercion (`src/coerce_by_schema.py`)
- Automatic type conversion based on detected schemas
- PII handling (drop sensitive columns)
- Preserves data integrity

### 4. Data Validation (`src/expect_from_schema.py`)
- Schema-based validation
- Null value checking
- Type-specific validations
- Comprehensive reporting

### 5. Schema Reporting (`src/schema_report.py`)
- CSV output for easy review
- Includes SDV types, semantic types, PII tags, and roles
- Team-friendly format

### 6. Synthetic Data Generation (`src/generate_synthetic.py`)
- Uses detected schema for SDV metadata
- Generates realistic synthetic data
- Maintains statistical properties

## Usage Examples

### Basic Schema Detection
```bash
cd project
source venv/bin/activate
python src/detect_schema.py --infile data/sample_credit_data.csv --table credit_card_tx --target is_fraud --out schemas/credit_card_tx.yaml
```

### Data Coercion and Validation
```bash
python -c "
import pandas as pd
from src.coerce_by_schema import coerce
df = pd.read_csv('data/sample_credit_data.csv')
df_clean = coerce(df, 'schemas/credit_card_tx.yaml')
df_clean.to_parquet('data/sample_credit_data_clean.parquet')
"
```

### Generate Synthetic Data
```bash
python src/generate_synthetic.py --original data/sample_credit_data.csv --schema schemas/credit_card_tx.yaml --output data/synthetic_credit_data.csv --rows 500
```

### Run Complete Demo
```bash
python demo.py
```

## Generated Schema Example
```yaml
table: credit_card_tx
columns:
  transaction_id:
    sdv_dtype: id
    semantic: free_text
    pii: []
  customer_id:
    sdv_dtype: id
    semantic: numerical
    pii: []
  amount:
    sdv_dtype: numerical
    semantic: numerical
    pii: []
  merchant_category:
    sdv_dtype: categorical
    semantic: categorical
    pii: []
  is_weekend:
    sdv_dtype: categorical
    semantic: boolean
    pii: []
  payment_method:
    sdv_dtype: categorical
    semantic: categorical
    pii: []
  customer_email:
    sdv_dtype: email
    semantic: free_text
    pii: [email]
  phone_number:
    sdv_dtype: phone_number
    semantic: free_text
    pii: [phone]
  transaction_date:
    sdv_dtype: datetime
    semantic: datetime
    pii: [phone, card]
  is_fraud:
    sdv_dtype: categorical
    semantic: categorical
    pii: []
    role: target
  credit_score:
    sdv_dtype: numerical
    semantic: numerical
    pii: []
  account_age_days:
    sdv_dtype: numerical
    semantic: numerical
    pii: []
```

## Dependencies
- pandas>=1.5.0
- pyarrow>=10.0.0
- sdv>=1.0.0
- great-expectations>=0.17.0
- pyyaml>=6.0
- python-dateutil>=2.8.0

## Installation
```bash
cd project
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Testing
The system has been tested with a sample credit card transaction dataset containing:
- 1000 rows of synthetic transaction data
- Mixed data types (numerical, categorical, boolean, datetime, text)
- PII data (emails, phone numbers)
- Target variable for fraud detection

All components work correctly and generate expected outputs.

## Next Steps
1. Add more sophisticated PII detection patterns
2. Implement data quality scoring
3. Add support for multi-table schemas
4. Create web interface for schema review
5. Add data lineage tracking
