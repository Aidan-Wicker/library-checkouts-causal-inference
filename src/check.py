import glob
from collections import Counter
import pandas as pd

cols = ["UsageClass", "CheckoutType", "MaterialType",
        "CheckoutYear", "CheckoutMonth", "Checkouts", "Title", "Subjects"]

rows = 0
missing_subjects = 0
usage, material, ctype, years = Counter(), Counter(), Counter(), Counter()

for path in sorted(glob.glob("data/raw/*.csv")):
    print("Reading", path)
    for chunk in pd.read_csv(path, usecols=cols, chunksize=1_000_000):
        rows += len(chunk)
        missing_subjects += chunk["Subjects"].isna().sum()
        usage.update(chunk["UsageClass"].value_counts().to_dict())
        material.update(chunk["MaterialType"].value_counts().to_dict())
        ctype.update(chunk["CheckoutType"].value_counts().to_dict())
        years.update(chunk["CheckoutYear"].value_counts().to_dict())
        print("  rows so far:", rows)

print()
print("TOTAL ROWS:", rows)
print("MISSING SUBJECTS:", missing_subjects)
print("UsageClass:", dict(usage))
print("MaterialType:", dict(material))
print("CheckoutType:", dict(ctype))
print("Rows per year:", dict(sorted(years.items())))