# Edge Case Handling Guide

This document describes how the schema detector handles common edge cases in real-world datasets.

## 1. IDs that Look Numeric

**Problem**: Columns like `customer_id=12345` are often stored as integers but should be treated as identifiers.

**Detection**: 
- Column name patterns: `*_id`, `*_key`, `*_code`, `*_num`
- High cardinality numeric columns (>80% unique values)
- String patterns matching ID formats

**Handling**:
- Tagged as `semantic: id` with `pii: [id]`
- Kept as strings to preserve formatting
- Option to hash or drop during coercion

**Example**:
```yaml
customer_id:
  sdv_dtype: id
  semantic: id
  pii: [id]
```

## 2. Amounts with Formatting

**Problem**: Currency values like `"$1,234.56"` or `"€1,234.56"` need cleaning before numeric conversion.

**Detection**: 
- String columns with currency symbols and commas
- Detected as `semantic: free_text` initially

**Handling**:
- `clean_numeric_string()` removes commas and currency symbols
- Converted to numeric during coercion
- Preserves decimal precision

**Example**:
```python
# Before: "$1,234.56"
# After: 1234.56
```

## 3. Booleans in String Format

**Problem**: Boolean values stored as `"Y/N"`, `"True/False"`, `"yes/no"`, `"1/0"`.

**Detection**:
- `is_boolish()` function checks against expanded boolean candidates
- Supports: `Y/N`, `True/False`, `yes/no`, `1/0`, `T/F`, `on/off`

**Handling**:
- Detected as `semantic: boolean`
- Converted to proper boolean during coercion
- `True` for: `1`, `true`, `y`, `yes`, `t`, `on`
- `False` for: `0`, `false`, `n`, `no`, `f`, `off`

**Example**:
```yaml
is_active:
  sdv_dtype: categorical
  semantic: boolean
  pii: []
```

## 4. Mixed Date Formats

**Problem**: Dates in various formats: `"01/15/2023"`, `"2023-01-15"`, `"15-01-2023"`.

**Detection**:
- `is_datetime_series()` uses `dateutil.parser` with fuzzy=False
- Only checks string columns
- Requires 80% success rate for detection

**Handling**:
- Detected as `semantic: datetime`
- `pd.to_datetime()` with `errors="coerce"` during coercion
- Invalid dates become `NaT` (option to drop rows)

**Example**:
```yaml
created_date:
  sdv_dtype: datetime
  semantic: datetime
  pii: []
```

## 5. High Cardinality Categoricals

**Problem**: Columns like `merchant_name` with thousands of unique values.

**Detection**:
- `is_high_cardinality_categorical()` checks unique count > threshold (default: 1000)
- Detected as `semantic: free_text` with note

**Handling**:
- Treated as free text for modeling
- Option to hash bucket later in pipeline
- Preserves all unique values

**Example**:
```yaml
merchant_name:
  sdv_dtype: categorical
  semantic: free_text
  pii: []
```

## 6. PII Detection and Handling

**Problem**: Sensitive data like emails, phones, SSNs, credit cards.

**Detection**:
- Regex patterns for common PII types
- Enhanced patterns for international formats
- ID columns automatically flagged as PII

**Handling Options**:
1. **Hash**: Replace with SHA256 hash (first 16 chars)
2. **Drop**: Remove column entirely
3. **Tag**: Keep but mark for review

**Example**:
```yaml
email:
  sdv_dtype: email
  semantic: free_text
  pii: [email]
```

## 7. Mixed Data Types

**Problem**: Columns with mixed numeric/string data like `"123"` and `"123.5"`.

**Detection**:
- Attempts numeric conversion with `errors="coerce"`
- Falls back to string if conversion fails

**Handling**:
- Cleaned with `clean_numeric_string()`
- Converted to numeric during coercion
- Invalid values become `NaN`

## Configuration Options

### Coercion Parameters

```python
coerce(df, schema_path, 
       drop_invalid_dates=True,  # Drop rows with invalid dates
       hash_pii=True)            # Hash PII instead of dropping
```

### Customization

Edit `src/rules.py` to customize:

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

## Testing Edge Cases

Run the edge case test:

```bash
python test_edge_cases.py
```

This creates a dataset with all edge cases and tests the complete pipeline.

## Best Practices

1. **Review PII Detection**: Always review detected PII before processing
2. **Validate Date Parsing**: Check for invalid dates after coercion
3. **Handle High Cardinality**: Consider hashing or bucketing for large categoricals
4. **Preserve IDs**: Keep ID columns as strings to maintain formatting
5. **Test Edge Cases**: Use the test script to validate your data

## Common Issues and Solutions

| Issue | Solution |
|-------|----------|
| Dates not detected | Check format, may need custom parsing |
| Booleans as strings | Add patterns to `BOOL_CANDIDATES` |
| Currency not converted | Check `clean_numeric_string()` function |
| High cardinality missed | Adjust threshold in `is_high_cardinality_categorical()` |
| PII not detected | Add patterns to `PII_PATTERNS` |
