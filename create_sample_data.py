import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

# Set random seed for reproducibility
np.random.seed(42)
random.seed(42)

# Create sample credit card transaction data
n_rows = 1000

data = {
    'transaction_id': [f'TXN_{i:06d}' for i in range(n_rows)],
    'customer_id': np.random.randint(1000, 9999, n_rows),
    'amount': np.round(np.random.lognormal(4, 1, n_rows), 2),
    'merchant_category': np.random.choice(['grocery', 'gas', 'restaurant', 'online', 'pharmacy'], n_rows),
    'is_weekend': np.random.choice([0, 1], n_rows),
    'payment_method': np.random.choice(['credit', 'debit', 'cash'], n_rows),
    'customer_email': [f'customer{i}@example.com' for i in range(n_rows)],
    'phone_number': [f'+1-{np.random.randint(200, 999)}-{np.random.randint(100, 999)}-{np.random.randint(1000, 9999)}' for _ in range(n_rows)],
    'transaction_date': [(datetime.now() - timedelta(days=np.random.randint(0, 365))).strftime('%Y-%m-%d') for _ in range(n_rows)],
    'is_fraud': np.random.choice([0, 1], n_rows, p=[0.95, 0.05]),
    'credit_score': np.random.randint(300, 850, n_rows),
    'account_age_days': np.random.randint(30, 3650, n_rows)
}

df = pd.DataFrame(data)
df.to_csv('data/sample_credit_data.csv', index=False)
print(f"Created sample dataset with {len(df)} rows and {len(df.columns)} columns")
print("Columns:", list(df.columns))
