import glob
import os
import pandas as pd

USECOLS = ["CheckoutYear", "CheckoutMonth", "Checkouts", "Title", "Subjects"]


def has(series, text):
    """True where the text contains the phrase (case-insensitive)."""
    return series.str.contains(text, case=False, regex=False, na=False)


pieces = []
total_rows = 0
dropped_no_subject = 0

for path in sorted(glob.glob("data/raw/*.csv")):
    print("Reading", path)
    for chunk in pd.read_csv(path, usecols=USECOLS, chunksize=1_000_000):
        total_rows += len(chunk)

        # Drop rows with no subject (same step as homework Q5c)
        before = len(chunk)
        chunk = chunk.dropna(subset=["Subjects"])
        dropped_no_subject += before - len(chunk)

        title = chunk["Title"].fillna("")
        subj = chunk["Subjects"]

        out = pd.DataFrame({
            "year": chunk["CheckoutYear"].astype("int16"),
            "month": chunk["CheckoutMonth"].astype("int8"),
            "checkouts": chunk["Checkouts"].astype("int32"),
            # numeric ID for each distinct title text, used for clustering later
            "title_id": pd.util.hash_pandas_object(title, index=False).values,
            # keyword flags in the title
            "title_oprah": has(title, "oprah"),
            "title_prize": has(title, "prize"),
            "title_pulit": has(title, "pulitzer prize"),
            "title_nobel": has(title, "nobel prize in literature"),
            "title_booker": has(title, "booker prize"),
            # flags based on the subject headings
            "subj_oprah": has(subj, "oprah"),
            "subj_mystery": has(subj, "mystery"),
            "subj_suspense": has(subj, "suspense"),
            "subj_thriller": has(subj, "thriller"),
        })
        pieces.append(out)
        print("  rows read so far:", total_rows)

df = pd.concat(pieces, ignore_index=True)

# 2005 starts in April and 2026 is still in progress
df["partial_year"] = df["year"].isin([2005, 2026])

os.makedirs("data/clean", exist_ok=True)
df.to_parquet("data/clean/checkouts_clean.parquet", index=False)

print()
print("Rows read:", total_rows)
print("Dropped (no subject):", dropped_no_subject)
print("Rows kept:", len(df))
print()
print("Flag counts:")
print(df.drop(columns=["year", "month", "checkouts", "title_id"]).sum())
print()
print("Checkouts summary:")
print(df["checkouts"].describe())