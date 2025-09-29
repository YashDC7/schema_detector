import argparse, json, yaml, pandas as pd
from sdv.metadata import SingleTableMetadata
from rules import guess_semantic, detect_pii

def detect_schema(csv_path, table_name, target=None, sample_rows=50000):
    df = pd.read_csv(csv_path) if csv_path.endswith(".csv") else pd.read_parquet(csv_path)
    if len(df) > sample_rows:
        df = df.sample(sample_rows, random_state=42)

    # 1) SDV base detection
    meta = SingleTableMetadata()
    meta.detect_from_dataframe(df)
    sdv_meta = meta.to_dict()  # base

    # 2) Enrich with your semantic rules + PII
    columns = {}
    for col in df.columns:
        base = sdv_meta["columns"].get(col, {})
        sem  = guess_semantic(col, df[col]) or {}
        pii  = detect_pii(col, df[col])
        entry = {
            "sdv_dtype": base.get("sdtype", "unknown"),
            "semantic": sem.get("type","unknown"),
            "pii": pii,
        }
        # Label/target marking
        if target and col == target:
            entry["role"] = "target"
            # Force categorical/binary for targets
            entry["semantic"] = "categorical"
        columns[col] = entry

    schema = {
        "table": table_name,
        "columns": columns,
        "meta": {
            "source_path": csv_path,
            "rows_profiled": len(df),
            "target": target,
            "detectors": ["SDV.detect_from_dataframe","custom_rules","regex_pii"]
        }
    }
    return schema

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--infile", required=True, help="Path to CSV/Parquet")
    ap.add_argument("--table", required=True, help="Logical table name")
    ap.add_argument("--target", default=None, help="Target/label column")
    ap.add_argument("--out", required=True, help="Output YAML path")
    args = ap.parse_args()

    schema = detect_schema(args.infile, args.table, args.target)
    with open(args.out, "w") as f:
        yaml.safe_dump(schema, f, sort_keys=False)
    print(f"Wrote schema → {args.out}")

if __name__ == "__main__":
    main()
