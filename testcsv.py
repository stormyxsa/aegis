import pandas as pd

# Load your file
df = pd.read_csv('uci-ml-phishing-dataset.csv') # Put your actual filename here

print("--- DATASET PREVIEW ---")
print(df.head())
print("\n--- COLUMN NAMES ---")
print(df.columns.tolist())
print("\n--- TARGET BALANCE ---")
print(df.iloc[:, -1].value_counts()) # Shows how many phish vs legit