# ...existing code...
import pandas as pd
from pathlib import Path

metadata_csv = Path(__file__).resolve().parent / "metadata.csv"

try:
    df = pd.read_csv(metadata_csv)
except FileNotFoundError:
    # fallback: try current working directory
    df = pd.read_csv("metadata.csv")

print(f"Loaded DataFrame: {df.shape[0]} rows x {df.shape[1]} columns")
print(df.head())
# ...existing code...