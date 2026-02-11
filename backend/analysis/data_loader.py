import pandas as pd

def load_transaction_data(csv_path):
    df = pd.read_csv(csv_path)
    return df
