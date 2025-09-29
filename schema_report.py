import yaml, pandas as pd, sys
sch = yaml.safe_load(open(sys.argv[1]))
rows = []
for c,m in sch["columns"].items():
    rows.append({
        "column": c,
        "sdv_dtype": m.get("sdv_dtype"),
        "semantic": m.get("semantic"),
        "pii_tags": ",".join(m.get("pii",[])),
        "role": m.get("role","")
    })
pd.DataFrame(rows).to_csv(sys.argv[2], index=False)
