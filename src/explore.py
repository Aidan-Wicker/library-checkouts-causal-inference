import glob
import pandas as pd

for path in glob.glob("data/raw/*.csv"):
    print("FILE:", path)
    df = pd.read_csv(path, nrows=5)
    print(df.columns.tolist())
    print(df.dtypes)
    print(df.head())
    print()