"""
Rules implemented:

1. Load data from source.csv.
2. Convert the datetime column from UTC to UTC+6.
3. Apply pricing rules to create a new 'total' column:
   - Product A:
       * Treated as an outright.
       * If purity is 'Pure', total = amount * price.
   - Product B:
       * Treated as a diff.
       * For each Product B row, find the matching Product A row
         with the same timestamp.
       * Use (price_B - price_A) * amount as the total.
   - Impure products:
       * If purity is 'Impure', use 3/4 of the given price when
         calculating totals.
4. Save the result to result.csv.
"""

import pandas as pd

df = pd.read_csv("source.csv")                     # Load dataset
print(df.head())                                   # Check columns

# Convert datetime
df["Datetime"] = pd.to_datetime(df["Datetime"], utc=True)
df["Datetime"] = df["Datetime"] + pd.Timedelta(hours=6)

# Normalise helper columns
df["Name_upper"] = df["Name"].str.upper()          # PRODUCTA / PRODUCTB
df["Purity_lower"] = df["Purity"].str.lower()      # pure / impure
df["is_pure"] = df["Purity_lower"] == "pure"       # boolean mask

#PRODUCT A 
mask_A_pure = (df["Name_upper"] == "PRODUCTA") & (df["is_pure"])
df.loc[mask_A_pure, "total"] = (
    df.loc[mask_A_pure, "Amount"] * df.loc[mask_A_pure, "Price"]
)

#PRODUCT B
df_A = df[df["Name_upper"] == "PRODUCTA"][["Datetime", "Price"]].rename(columns={"Price": "price_A"})
df_B = df[df["Name_upper"] == "PRODUCTB"][["Datetime", "Amount", "Price"]].rename(columns={"Price": "price_B"})

merged = pd.merge(df_B, df_A, on="Datetime", how="left")

merged["total"] = (merged["price_B"] - merged["price_A"]) * merged["Amount"]

df.loc[df["Name_upper"] == "PRODUCTB", "total"] = merged["total"].values

#IMPURE PRICE LOGIC
impure_mask = df["Purity_lower"] == "impure"
df.loc[impure_mask, "Price"] = df.loc[impure_mask, "Price"] * 0.75

#Result
df.to_csv("result.csv", index=False)
print("Created result.csv")
